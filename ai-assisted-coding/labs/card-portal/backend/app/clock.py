"""One place to ask for the current time.

All datetimes in this service are naive UTC (no tzinfo), which is how they are stored in SQLite.
Tests freeze the clock with `clock.freeze(...)` so that date logic is deterministic.
"""
from datetime import date, datetime, timezone
from typing import Optional

_frozen: Optional[datetime] = None


def now() -> datetime:
    """Current time as naive UTC."""
    if _frozen is not None:
        return _frozen
    return datetime.now(timezone.utc).replace(tzinfo=None)


def today() -> date:
    return now().date()


def freeze(at: datetime) -> None:
    global _frozen
    _frozen = at


def unfreeze() -> None:
    global _frozen
    _frozen = None
