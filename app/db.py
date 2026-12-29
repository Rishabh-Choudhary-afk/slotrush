import os
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

# The address and password come from outside the code, so the same code runs on
# a laptop, on GitHub and online, and no password is saved in the repository.
#
# The engine keeps a few database connections open and lends them out.
# pool_pre_ping checks a connection before using it, because an online database
# may have closed it while it was asleep.
engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)

SessionLocal = sessionmaker(engine)


def get_db() -> Iterator[Session]:
    """Give one request its own database session, and close it afterwards."""
    with SessionLocal() as db:
        yield db
