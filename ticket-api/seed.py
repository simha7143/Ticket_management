from sqlalchemy.orm import Session

from database import SessionLocal
from models import Comment, Ticket, User

SYNTHETIC_USERS = [
    {"name": "Alex Kumar", "email": "alex.kumar@example.com"},
    {"name": "Maya Chen", "email": "maya.chen@example.com"},
    {"name": "Liam Patel", "email": "liam.patel@example.com"},
    {"name": "Sofia Garcia", "email": "sofia.garcia@example.com"},
    {"name": "Noah Kim", "email": "noah.kim@example.com"},
]

SYNTHETIC_TICKETS = [
    {
        "title": "Login page timeout on slow networks",
        "description": "Users on 3G connections experience request timeouts during sign-in.",
        "status": "open",
        "priority": "high",
        "user_email": "alex.kumar@example.com",
    },
    {
        "title": "Password reset email delayed",
        "description": "Reset links take more than 10 minutes to arrive.",
        "status": "in_progress",
        "priority": "urgent",
        "user_email": "maya.chen@example.com",
    },
    {
        "title": "Update user profile avatar cropping",
        "description": "Square avatars are slightly off-center in the header.",
        "status": "open",
        "priority": "low",
        "user_email": "liam.patel@example.com",
    },
    {
        "title": "Export CSV report missing headers",
        "description": "Downloaded ticket reports omit column headers.",
        "status": "closed",
        "priority": "medium",
        "user_email": "sofia.garcia@example.com",
    },
    {
        "title": "API rate limit headers not returned",
        "description": "Clients cannot inspect remaining quota from response headers.",
        "status": "open",
        "priority": "medium",
        "user_email": "noah.kim@example.com",
    },
    {
        "title": "Dark mode contrast on status badges",
        "description": "In-progress badge text is hard to read on dark backgrounds.",
        "status": "in_progress",
        "priority": "low",
        "user_email": "alex.kumar@example.com",
    },
    {
        "title": "Database connection pool exhaustion",
        "description": "High concurrency spikes trigger connection timeout errors.",
        "status": "open",
        "priority": "urgent",
        "user_email": "maya.chen@example.com",
    },
    {
        "title": "Add keyboard shortcut for ticket search",
        "description": "Support Ctrl+K to focus the search bar.",
        "status": "closed",
        "priority": "low",
        "user_email": "liam.patel@example.com",
    },
    {
        "title": "Webhook retry backoff configuration",
        "description": "Failed webhook deliveries should use exponential backoff.",
        "status": "in_progress",
        "priority": "high",
        "user_email": "sofia.garcia@example.com",
    },
    {
        "title": "Fix pagination offset on filtered list",
        "description": "Ensure skip and limit combine accurately with status filters.",
        "status": "closed",
        "priority": "high",
        "user_email": "noah.kim@example.com",
    },
    {
        "title": "Two-factor authentication backup codes",
        "description": "Allow users to regenerate single-use recovery codes.",
        "status": "open",
        "priority": "high",
        "user_email": "alex.kumar@example.com",
    },
    {
        "title": "Audit log timestamp formatting",
        "description": "Standardize all audit timestamps to ISO-8601 UTC.",
        "status": "closed",
        "priority": "medium",
        "user_email": "maya.chen@example.com",
    },
]

SYNTHETIC_COMMENTS = [
    {
        "ticket_title": "Login page timeout on slow networks",
        "user_email": "maya.chen@example.com",
        "content": "Reproduced on throttled network profile; investigating auth middleware.",
    },
    {
        "ticket_title": "Login page timeout on slow networks",
        "user_email": "alex.kumar@example.com",
        "content": "Thanks, attached HAR trace from the staging environment.",
    },
    {
        "ticket_title": "Password reset email delayed",
        "user_email": "liam.patel@example.com",
        "content": "Queue worker latency spiked around 09:00 UTC.",
    },
    {
        "ticket_title": "Update user profile avatar cropping",
        "user_email": "sofia.garcia@example.com",
        "content": "CSS object-position center should resolve the alignment issue.",
    },
    {
        "ticket_title": "Export CSV report missing headers",
        "user_email": "noah.kim@example.com",
        "content": "Fixed in serializer and verified with sample export.",
    },
    {
        "ticket_title": "API rate limit headers not returned",
        "user_email": "alex.kumar@example.com",
        "content": "Adding X-RateLimit-Remaining to gateway responses.",
    },
    {
        "ticket_title": "Dark mode contrast on status badges",
        "user_email": "maya.chen@example.com",
        "content": "Updated palette tokens to meet WCAG AA contrast.",
    },
    {
        "ticket_title": "Database connection pool exhaustion",
        "user_email": "noah.kim@example.com",
        "content": "Increased pool_size and added connection recycling.",
    },
    {
        "ticket_title": "Webhook retry backoff configuration",
        "user_email": "liam.patel@example.com",
        "content": "Configured 3 retries with 2s, 4s, and 8s delays.",
    },
    {
        "ticket_title": "Fix pagination offset on filtered list",
        "user_email": "sofia.garcia@example.com",
        "content": "Added integration tests for combined filters and pagination.",
    },
    {
        "ticket_title": "Two-factor authentication backup codes",
        "user_email": "noah.kim@example.com",
        "content": "Hashing backup codes before storing in database.",
    },
    {
        "ticket_title": "Audit log timestamp formatting",
        "user_email": "alex.kumar@example.com",
        "content": "All timestamps now serialize with explicit UTC offset.",
    },
]


def seed_data(db: Session) -> tuple[int, int, int]:
    """Insert synthetic users, tickets, and comments idempotently."""
    users_added = 0
    tickets_added = 0
    comments_added = 0

    user_by_email: dict[str, User] = {}
    for user_info in SYNTHETIC_USERS:
        user = db.query(User).filter(User.email == user_info["email"]).first()
        if user is None:
            user = User(name=user_info["name"], email=user_info["email"])
            db.add(user)
            db.flush()
            users_added += 1
        user_by_email[user.email] = user

    ticket_by_title: dict[str, Ticket] = {}
    for ticket_info in SYNTHETIC_TICKETS:
        owner = user_by_email[ticket_info["user_email"]]
        ticket = (
            db.query(Ticket)
            .filter(Ticket.title == ticket_info["title"], Ticket.user_id == owner.id)
            .first()
        )
        if ticket is None:
            ticket = Ticket(
                title=ticket_info["title"],
                description=ticket_info["description"],
                status=ticket_info["status"],
                priority=ticket_info["priority"],
                user_id=owner.id,
            )
            db.add(ticket)
            db.flush()
            tickets_added += 1
        ticket_by_title[ticket.title] = ticket

    for comment_info in SYNTHETIC_COMMENTS:
        ticket = ticket_by_title[comment_info["ticket_title"]]
        author = user_by_email[comment_info["user_email"]]
        existing = (
            db.query(Comment)
            .filter(
                Comment.ticket_id == ticket.id,
                Comment.user_id == author.id,
                Comment.content == comment_info["content"],
            )
            .first()
        )
        if existing is None:
            comment = Comment(
                content=comment_info["content"],
                ticket_id=ticket.id,
                user_id=author.id,
            )
            db.add(comment)
            comments_added += 1

    db.commit()
    return users_added, tickets_added, comments_added


def main() -> None:
    db = SessionLocal()
    try:
        users_added, tickets_added, comments_added = seed_data(db)
        print(
            f"Seed complete: {users_added} users, "
            f"{tickets_added} tickets, {comments_added} comments added."
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
