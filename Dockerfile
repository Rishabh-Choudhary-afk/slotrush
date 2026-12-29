FROM python:3.14-slim

WORKDIR /code

# Copied before the app code so that Docker can reuse the installed packages
# when only the code has changed.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY alembic.ini .
COPY migrations ./migrations
COPY app ./app
COPY tests ./tests

# Updates the tables, then starts the server. 0.0.0.0 accepts connections from
# outside the container. A hosting service can choose the port by setting PORT.
CMD alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}
