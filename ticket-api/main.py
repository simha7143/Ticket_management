from http import HTTPStatus
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Query as SQLAlchemyQuery, Session

from auth import (
    authenticate_user,
    create_access_token,
    get_current_user,
    require_role,
)
from database import get_db
from models import User, Ticket, Comment
from schemas import (
    UserCreate,
    UserRegistrationCreate,
    UserRead,
    TokenResponse,
    TicketCreate,
    TicketUpdate,
    TicketRead,
    CommentCreate,
    CommentRead,
    SLASummaryRead,
    SummaryRequest,
    SummaryResponse,
)
from security import hash_password
from sla import calculate_due_at, classify_sla_state, utc_now
from summarization import (
    SummarizationConfigurationError,
    SummarizationServiceError,
    generate_summary,
)

app = FastAPI(
    title="Ticket Management API",
    description="API for managing users, tickets, and comments",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:5174",
    ],
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    try:
        title = HTTPStatus(exc.status_code).phrase
    except ValueError:
        title = "Error"
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "type": "about:blank",
            "title": title,
            "status": exc.status_code,
            "detail": exc.detail,
        },
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    # Pydantic includes rejected input values by default; never echo secrets
    # such as a submitted password in a validation response.
    errors = exc.errors()
    for error in errors:
        error.pop("input", None)

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={
            "type": "about:blank",
            "title": "Unprocessable Entity",
            "status": status.HTTP_422_UNPROCESSABLE_CONTENT,
            "detail": errors,
        },
    )


# ---------- USER ENDPOINTS ----------

@app.post("/token", response_model=TokenResponse)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = authenticate_user(form_data.username, form_data.password, db)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return {
        "access_token": create_access_token(user.id),
        # OAuth token type is protocol metadata, not credential material.
        "token_type": "bearer",  # nosec B105
    }


def _commit_and_refresh_user(db: Session, user: User) -> None:
    db.commit()
    db.refresh(user)


@app.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register_user(
    user_data: UserRegistrationCreate,
    db: Session = Depends(get_db),
):
    try:
        existing_user = (
            db.query(User)
            .filter(
                (User.name == user_data.name) | (User.email == user_data.email)
            )
            .first()
        )
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="A user with this name or email already exists",
            )

        user = User(
            name=user_data.name,
            email=user_data.email,
            hashed_password=hash_password(user_data.password.get_secret_value()),
            role="employee",
        )
        db.add(user)
        _commit_and_refresh_user(db, user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this name or email already exists",
        ) from None
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to register user",
        ) from None

    return user


@app.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("agent")),
):
    user = User(**user_data.model_dump())
    db.add(user)

    try:
        _commit_and_refresh_user(db, user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="A user with this email already exists",
        )

    return user


@app.get("/users", response_model=list[UserRead])
def get_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("agent")),
):
    return db.query(User).all()


@app.get("/users/me", response_model=UserRead)
def get_current_user_profile(current_user: User = Depends(get_current_user)):
    return current_user


@app.get("/admin/users", response_model=list[UserRead])
def get_admin_users(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role("agent")),
):
    return db.query(User).all()


# ---------- SUMMARIZATION ENDPOINT ----------

@app.post("/summarize", response_model=SummaryResponse)
def summarize_text(request: SummaryRequest):
    try:
        return SummaryResponse(summary=generate_summary(request.text))
    except SummarizationConfigurationError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from None
    except SummarizationServiceError:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="The summarization provider failed to process the request",
        ) from None


# ---------- TICKET ENDPOINTS ----------

def _scope_ticket_query(
    query: SQLAlchemyQuery, current_user: User
) -> SQLAlchemyQuery:
    if current_user.role != "agent":
        return query.filter(Ticket.user_id == current_user.id)
    return query


@app.get("/dashboard/sla-summary", response_model=SLASummaryRead)
def get_sla_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    evaluation_time = utc_now()
    query = db.query(Ticket.status, Ticket.due_at, Ticket.priority)
    query = _scope_ticket_query(query, current_user)

    tickets = query.all()
    closed_tickets = 0
    overdue_tickets = 0
    within_sla_tickets = 0

    for ticket_status, due_at, priority in tickets:
        if ticket_status == "closed":
            closed_tickets += 1
            continue

        state = classify_sla_state(
            ticket_status,
            due_at,
            evaluation_time,
            priority=priority,
        )
        if state == "overdue":
            overdue_tickets += 1
        elif state == "within_sla":
            within_sla_tickets += 1

    total_tickets = len(tickets)
    return SLASummaryRead(
        total_tickets=total_tickets,
        open_tickets=total_tickets - closed_tickets,
        closed_tickets=closed_tickets,
        overdue_tickets=overdue_tickets,
        within_sla_tickets=within_sla_tickets,
    )


def _get_accessible_ticket(ticket_id: int, current_user: User, db: Session) -> Ticket:
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()

    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if ticket.user_id != current_user.id and current_user.role != "agent":
        raise HTTPException(status_code=403, detail="You cannot access this ticket")
    return ticket


@app.post("/tickets", response_model=TicketRead, status_code=status.HTTP_201_CREATED)
def create_ticket(
    ticket_data: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = Ticket(**ticket_data.model_dump(), user_id=current_user.id)
    db.add(ticket)
    db.flush()
    ticket.due_at = calculate_due_at(ticket.priority, ticket.created_at)
    db.commit()
    db.refresh(ticket)

    return ticket


@app.get("/tickets", response_model=list[TicketRead])
def get_tickets(
    status: Literal["open", "in_progress", "closed"] | None = None,
    priority: Literal["low", "medium", "high", "urgent"] | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Ticket)
    query = _scope_ticket_query(query, current_user)

    # Filter by status
    if status is not None:
        query = query.filter(Ticket.status == status)

    # Filter by priority
    if priority is not None:
        query = query.filter(Ticket.priority == priority)

    # Apply pagination
    tickets = query.offset(skip).limit(limit).all()

    return tickets

@app.get("/tickets/{ticket_id}", response_model=TicketRead)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return _get_accessible_ticket(ticket_id, current_user, db)


@app.patch("/tickets/{ticket_id}", response_model=TicketRead)
def update_ticket(
    ticket_id: int,
    ticket_data: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = _get_accessible_ticket(ticket_id, current_user, db)

    update_data = ticket_data.model_dump(exclude_unset=True)

    for field in ("title", "status", "priority"):
        if field in update_data and update_data[field] is None:
            raise HTTPException(
                status_code=422,
                detail=f"{field} cannot be null",
            )

    priority_changed = (
        "priority" in update_data and update_data["priority"] != ticket.priority
    )
    for key, value in update_data.items():
        setattr(ticket, key, value)

    if priority_changed:
        ticket.due_at = calculate_due_at(update_data["priority"], utc_now())

    db.commit()
    db.refresh(ticket)

    return ticket


@app.delete("/tickets/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    ticket = _get_accessible_ticket(ticket_id, current_user, db)

    db.delete(ticket)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)


# ---------- COMMENT ENDPOINTS ----------

@app.post(
    "/tickets/{ticket_id}/comments",
    response_model=CommentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_comment(
    ticket_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_accessible_ticket(ticket_id, current_user, db)

    comment = Comment(
        content=comment_data.content,
        ticket_id=ticket_id,
        user_id=current_user.id,
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment


@app.get("/tickets/{ticket_id}/comments", response_model=list[CommentRead])
def get_comments(
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    _get_accessible_ticket(ticket_id, current_user, db)

    return db.query(Comment).filter(Comment.ticket_id == ticket_id).all()
