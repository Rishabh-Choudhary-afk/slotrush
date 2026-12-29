# SlotRush

A booking system for shared campus sports courts, built so that each slot goes to exactly one person even when many people book at once.

**Status:** early development. Booking does not work yet.

## Run it

You need [Docker Desktop](https://docs.docker.com/desktop/).

```
docker compose up --build
```

The first time, open a second terminal and add the campus courts and two weeks of slots:

```
docker compose exec api python -m app.seed
```

Then open http://localhost:8000/docs. Press Ctrl+C to stop. Your data is kept.

## Run the tests

```
docker compose run --rm api pytest
```

## Folders

- `app/`: the API code
  - `models.py`: the database tables
  - `rules.py`: slot hours and opening time
  - `slots.py`: creates slots
  - `routers/`: the API endpoints
- `migrations/`: step-by-step changes to the database tables
- `tests/`: automated tests
- `docs/decisions.md`: why things are built the way they are
