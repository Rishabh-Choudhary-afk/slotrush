from fastapi import FastAPI

# Uvicorn, the web server, looks for this variable by name: "app.main:app"
# means "the variable `app` in the file app/main.py".
app = FastAPI(title="SlotRush")
@app.get("/health")
def health():
    return {"status": "ok"}    # Key-value pair -> dictionary
