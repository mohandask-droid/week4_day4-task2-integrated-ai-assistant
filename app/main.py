from fastapi import FastAPI
from app.routers import documents, chat

app = FastAPI(title="Integrated AI Assistant")
app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/")
def health():
    return {"status": "ok"}