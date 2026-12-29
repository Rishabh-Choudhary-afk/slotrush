"""Fill the database with the campus courts and the next two weeks of slots.

Run it with: docker compose exec api python -m app.seed
Running it again is safe, and adds only what is missing.
"""

from datetime import datetime, timedelta

from sqlalchemy.dialects.postgresql import insert

from app.db import SessionLocal
from app.models import Resource
from app.rules import CAMPUS_TIMEZONE
from app.slots import create_slots

DAYS = 14

COURTS = [
    {"name": "Badminton 1", "sport": "badminton", "campus": None},
    {"name": "Badminton 2", "sport": "badminton", "campus": None},
    {"name": "Badminton 3", "sport": "badminton", "campus": None},
    {"name": "Badminton 4", "sport": "badminton", "campus": None},
    {"name": "Table Tennis 1", "sport": "table_tennis", "campus": None},
    {"name": "Table Tennis 2", "sport": "table_tennis", "campus": None},
    {"name": "Tennis", "sport": "tennis", "campus": None},
    {"name": "Squash", "sport": "squash", "campus": None},
    {"name": "Basketball North", "sport": "basketball", "campus": "north"},
    {"name": "Basketball South", "sport": "basketball", "campus": "south"},
    {"name": "Volleyball North", "sport": "volleyball", "campus": "north"},
    {"name": "Volleyball South", "sport": "volleyball", "campus": "south"},
]


def main() -> None:
    today = datetime.now(CAMPUS_TIMEZONE).date()
    with SessionLocal() as db:
        db.execute(insert(Resource).on_conflict_do_nothing(), COURTS)
        created = create_slots(db, today, today + timedelta(days=DAYS - 1))
        db.commit()
    print(f"Created {created} slots.")


if __name__ == "__main__":
    main()
