FROM python:3.14-slim

WORKDIR /code

# Copied before the app code so that Docker can reuse the installed packages
# when only the code has changed.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY tests ./tests

# 0.0.0.0 accepts connections from outside the container. With the default,
# 127.0.0.1, the browser on your laptop could not reach the app.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
