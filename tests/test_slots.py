from datetime import UTC, date, datetime

import pytest
from sqlalchemy import func, select

from app.models import Booking, Resource, Slot, User
from app.slots import create_slots

DAY = date(2027, 1, 10)


@pytest.fixture
def court(db):
    court = Resource(name="Squash", sport="squash")
    db.add(court)
    db.commit()
    return court


def test_a_day_has_15_slots_from_6am_to_8pm(db, court):
    created = create_slots(db, DAY, DAY)

    starts = db.scalars(select(Slot.starts_at).order_by(Slot.starts_at)).all()
    assert created == len(starts) == 15
    # India is 5 hours 30 minutes ahead of UTC.
    assert starts[0] == datetime(2027, 1, 10, 0, 30, tzinfo=UTC)
    assert starts[-1] == datetime(2027, 1, 10, 14, 30, tzinfo=UTC)


def test_slots_open_at_8pm_the_day_before(db, court):
    create_slots(db, DAY, DAY)

    opens = db.scalars(select(Slot.opens_at).distinct()).all()
    assert opens == [datetime(2027, 1, 9, 14, 30, tzinfo=UTC)]


def test_creating_slots_twice_adds_nothing(db, court):
    create_slots(db, DAY, DAY)

    assert create_slots(db, DAY, DAY) == 0
    assert db.scalar(select(func.count()).select_from(Slot)) == 15


def test_inactive_courts_get_no_slots(db, court):
    court.is_active = False
    db.commit()

    assert create_slots(db, DAY, DAY) == 0


def test_resources_lists_active_courts(client, db, court):
    db.add(Resource(name="Old court", sport="tennis", is_active=False))
    db.commit()

    response = client.get("/resources")

    assert response.status_code == 200
    assert [r["name"] for r in response.json()] == ["Squash"]


def test_slots_lists_only_the_chosen_day_in_campus_time(client, db, court):
    create_slots(db, DAY, date(2027, 1, 11))
    db.commit()

    slots = client.get("/slots", params={"date": "2027-01-10"}).json()

    assert len(slots) == 15
    assert slots[0]["starts_at"] == "2027-01-10T06:00:00+05:30"
    assert slots[0]["opens_at"] == "2027-01-09T20:00:00+05:30"


def test_slots_can_be_filtered_by_sport(client, db, court):
    db.add(Resource(name="Tennis", sport="tennis"))
    db.flush()
    create_slots(db, DAY, DAY)
    db.commit()

    slots = client.get("/slots", params={"date": "2027-01-10", "sport": "tennis"}).json()

    assert len(slots) == 15
    assert {s["resource_name"] for s in slots} == {"Tennis"}


def test_slots_show_free_taken_and_closed(client, db, court):
    create_slots(db, DAY, DAY)
    user = User(email="a@example.com", password_hash="x", name="A")
    db.add(user)
    first, second, third = db.scalars(
        select(Slot).order_by(Slot.starts_at).limit(3)
    ).all()
    db.flush()
    db.add(booking(user, first, "tap-1"))
    second.is_blocked = True
    # A cancelled booking leaves the slot free.
    db.add(
        booking(
            user,
            third,
            "tap-2",
            status="cancelled",
            cancelled_at=datetime.now(UTC),
        )
    )
    db.commit()

    slots = client.get("/slots", params={"date": "2027-01-10"}).json()

    assert [s["status"] for s in slots[:3]] == ["taken", "closed", "free"]


def booking(user, slot, request_id, **other):
    return Booking(
        user_id=user.id,
        slot_id=slot.id,
        request_id=request_id,
        counts_toward_limit=True,
        **other,
    )
