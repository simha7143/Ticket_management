from datetime import datetime
from typing import Literal

from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    SecretStr,
    field_serializer,
)

from sla import serialize_due_at


# ---------- User schemas ----------

class UserCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr


class UserRegistrationCreate(BaseModel):
    # The current User model calls this field "name". Accept "username" as an
    # input alias for clients that use that registration terminology.
    name: str = Field(
        min_length=2,
        max_length=100,
        validation_alias=AliasChoices("name", "username"),
    )
    email: EmailStr
    password: SecretStr = Field(min_length=8, max_length=1024)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    role: Literal["employee", "agent"]


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------- Summarization schemas ----------

class SummaryRequest(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    text: str = Field(min_length=1)


class SummaryResponse(BaseModel):
    summary: str


# ---------- Ticket schemas ----------

class TicketCreate(BaseModel):
    title: str = Field(min_length=3, max_length=200)
    description: str | None = None
    status: Literal["open", "in_progress", "closed"] = "open"
    priority: Literal["low", "medium", "high", "urgent"] = "medium"


class TicketUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    description: str | None = None
    status: Literal["open", "in_progress", "closed"] | None = None
    priority: Literal["low", "medium", "high", "urgent"] | None = None


class TicketRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: str
    priority: str
    user_id: int
    created_at: datetime
    due_at: datetime | None

    @field_serializer("due_at")
    def serialize_due_at_field(self, due_at: datetime | None) -> str | None:
        return serialize_due_at(due_at)


class SLASummaryRead(BaseModel):
    total_tickets: int
    open_tickets: int
    closed_tickets: int
    overdue_tickets: int
    within_sla_tickets: int


# ---------- Comment schemas ----------

class CommentCreate(BaseModel):
    content: str = Field(min_length=1)


class CommentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    content: str
    ticket_id: int
    user_id: int
    created_at: datetime
