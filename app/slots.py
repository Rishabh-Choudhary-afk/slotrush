"""Creating slots."""

from datetime import date, datetime, time, timedelta

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.models import Resource, Slot
from app.rules import (
    BOOKING_OPENS_AT,
    CAMPUS_TIMEZONE,
    FIRST_SLOT_HOUR,
    LAST_SLOT_HOUR,
)


def create_slots(db: Session, first_day: date, last_day: date) -> int:
    """Create every missing slot from first_day to last_day, both included.

    Returns how many were created. Running it twice is safe: slots that already
    exist are skipped. The caller commits.
    """
    resource_ids = db.scalars(select(Resource.id).where(Resource.is_active)).all()

    rows = []
    day = first_day
    while day <= last_day:
        day_before = day - timedelta(days=1)
        opens_at = datetime.combine(day_before, BOOKING_OPENS_AT, CAMPUS_TIMEZONE)
        for hour in range(FIRST_SLOT_HOUR, LAST_SLOT_HOUR + 1):
            starts_at = datetime.combine(day, time(hour), CAMPUS_TIMEZONE)
            for resource_id in resource_ids:
                rows.append(
                    {
                        "resource_id": resource_id,
                        "starts_at": starts_at,
                        "opens_at": opens_at,
                    }
                )
        day += timedelta(days=1)

    if not rows:
        return 0

    created = db.scalars(
        insert(Slot).on_conflict_do_nothing().returning(Slot.id), rows
    )
    return len(created.all())
