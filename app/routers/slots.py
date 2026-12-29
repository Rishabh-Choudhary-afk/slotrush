from datetime import date, datetime, time, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import and_, select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Booking, Resource, Slot
from app.rules import CAMPUS_TIMEZONE
from app.schemas import ResourceOut, SlotOut

router = APIRouter(tags=["Courts and slots"])


@router.get("/resources")
def list_resources(db: Annotated[Session, Depends(get_db)]) -> list[ResourceOut]:
    resources = db.scalars(
        select(Resource).where(Resource.is_active).order_by(Resource.name)
    )
    return [
        ResourceOut(id=r.id, name=r.name, sport=r.sport, campus=r.campus)
        for r in resources
    ]


@router.get("/slots")
def list_slots(
    date: date,
    db: Annotated[Session, Depends(get_db)],
    sport: str | None = None,
) -> list[SlotOut]:
    """List the slots of one day, in campus time."""
    day_start = datetime.combine(date, time(0), CAMPUS_TIMEZONE)
    day_end = day_start + timedelta(days=1)

    # An outer join keeps slots that have no booking; booking_id is then None.
    query = (
        select(Slot, Resource.name, Booking.id.label("booking_id"))
        .join(Resource, Slot.resource_id == Resource.id)
        .outerjoin(
            Booking,
            and_(Booking.slot_id == Slot.id, Booking.status == "confirmed"),
        )
        .where(
            Resource.is_active,
            Slot.starts_at >= day_start,
            Slot.starts_at < day_end,
        )
        .order_by(Slot.starts_at, Resource.name)
    )
    if sport is not None:
        query = query.where(Resource.sport == sport)

    slots = []
    for slot, resource_name, booking_id in db.execute(query):
        if booking_id is not None:
            status = "taken"
        elif slot.is_blocked:
            status = "closed"
        else:
            status = "free"
        slots.append(
            SlotOut(
                id=slot.id,
                resource_id=slot.resource_id,
                resource_name=resource_name,
                starts_at=slot.starts_at.astimezone(CAMPUS_TIMEZONE),
                opens_at=slot.opens_at.astimezone(CAMPUS_TIMEZONE),
                status=status,
            )
        )
    return slots
