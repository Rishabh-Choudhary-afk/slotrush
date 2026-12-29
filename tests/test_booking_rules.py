"""Checks that the database itself refuses bad bookings, whatever the code does."""

from datetime import UTC, date, datetime

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.models import Booking, Resource, Slot, User
from app.slots import create_slots


@pytest.fixture
def users(db):
    users = [
        User(email=f"{name}@example.com", password_hash="x", name=name)
        for name in ("asha", "bala")
    ]
    db.add_all(users)
    db.commit()
    return users


@pytest.fixture
def slots(db):
    db.add(Resource(name="Squash", sport="squash"))
    db.flush()
    create_slots(db, date(2027, 1, 10), date(2027, 1, 10))
    db.commit()
    return db.scalars(select(Slot).order_by(Slot.starts_at)).all()


def book(db, user, slot, request_id):
    booking = Booking(
        user_id=user.id,
        slot_id=slot.id,
        request_id=request_id,
        counts_toward_limit=True,
    )
    db.add(booking)
    db.commit()
    return booking


def test_two_people_cannot_hold_the_same_slot(db, users, slots):
    book(db, users[0], slots[0], "tap-1")

    with pytest.raises(IntegrityError, match="uq_bookings_one_confirmed_per_slot"):
        book(db, users[1], slots[0], "tap-2")


def test_a_cancelled_slot_can_be_booked_again(db, users, slots):
    booking = book(db, users[0], slots[0], "tap-1")
    booking.status = "cancelled"
    booking.cancelled_at = datetime.now(UTC)
    db.commit()

    book(db, users[1], slots[0], "tap-2")


def test_the_same_tap_cannot_be_stored_twice(db, users, slots):
    book(db, users[0], slots[0], "tap-1")

    with pytest.raises(IntegrityError, match="uq_bookings_user_id_request_id"):
        book(db, users[0], slots[1], "tap-1")


def test_two_people_can_use_the_same_request_id(db, users, slots):
    book(db, users[0], slots[0], "tap-1")
    book(db, users[1], slots[1], "tap-1")
