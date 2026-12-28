# SlotRush

A booking system for shared campus sports courts, built so that each slot goes to exactly one person even when many people book at once.

**Status:** early development. Booking does not work yet.

## Run it

You need [Docker Desktop](https://docs.docker.com/desktop/).

```
docker compose up --build
```

Then open http://localhost:8000/docs. Press Ctrl+C to stop.

## Run the tests

```
docker compose run --rm api pytest
```

## Folders

- `app/`: the API code
- `tests/`: automated tests
- `docs/decisions.md`: why things are built the way they are
