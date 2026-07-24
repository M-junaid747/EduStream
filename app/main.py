from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import Base, engine
from app.routers import auth_router, dashboard, quizzes, webhook

# Creates tables if they don't exist yet (Alembic handles real migrations in prod)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="WhatsApp/SMS Learning Analytics Aggregator")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth_router.router)
app.include_router(quizzes.router)
app.include_router(webhook.router)
app.include_router(dashboard.router)


@app.get("/health")
def health():
    return {"status": "ok"}
