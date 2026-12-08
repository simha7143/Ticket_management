from datetime import datetime, timedelta, timezone
from typing import Literal
from zoneinfo import ZoneInfo

SLAState = Literal["closed", "missing", "overdue", "within_sla"]

BUSINESS_TIMEZONE = ZoneInfo("Asia/Kolkata")
WORKDAY_START_HOUR = 9
WORKDAY_END_HOUR = 17
BUSINESS_HOURS_BY_PRIORITY = {
    "urgent": 1,
    "high": 4,
    "medium": 8,
    "low": 24,
}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _as_business_time(value: datetime) -> datetime:
    if value.tzinfo is None or value.utcoffset() is None:
        return value.replace(tzinfo=BUSINESS_TIMEZONE)
    return value.astimezone(BUSINESS_TIMEZONE)


def _next_workday_start(value: datetime) -> datetime:
    next_day = (value + timedelta(days=1)).replace(
        hour=WORKDAY_START_HOUR,
        minute=0,
        second=0,
        microsecond=0,
    )
    while next_day.weekday() >= 5:
        next_day += timedelta(days=1)
    return next_day


def calculate_due_at(priority: str, start_at: datetime) -> datetime:
    try:
        remaining = timedelta(hours=BUSINESS_HOURS_BY_PRIORITY[priority])
    except KeyError as exc:
        raise ValueError(f"Unsupported SLA priority: {priority}") from exc

    cursor = _as_business_time(start_at)

    while cursor.weekday() >= 5:
        cursor = _next_workday_start(cursor)

    if cursor.hour < WORKDAY_START_HOUR:
        cursor = _next_workday_start(cursor)
    elif cursor.hour >= WORKDAY_END_HOUR:
        cursor = _next_workday_start(cursor)

    while remaining > timedelta(0):
        closing_time = cursor.replace(
            hour=WORKDAY_END_HOUR,
            minute=0,
            second=0,
            microsecond=0,
        )
        available = closing_time - cursor
        if remaining <= available:
            return cursor + remaining

        remaining -= available
        cursor = _next_workday_start(cursor)

    return cursor


def classify_sla_state(
    status: str,
    due_at: datetime | object | None,
    evaluation_time: datetime,
    priority: str | None = None,
) -> SLAState:
    if status == "closed":
        return "closed"
    if (
        not isinstance(due_at, datetime)
        or priority not in BUSINESS_HOURS_BY_PRIORITY
    ):
        return "missing"

    return (
        "overdue"
        if _as_business_time(evaluation_time) > _as_business_time(due_at)
        else "within_sla"
    )


def serialize_due_at(due_at: datetime | None) -> str | None:
    if due_at is None:
        return None
    return _as_business_time(due_at).isoformat()
