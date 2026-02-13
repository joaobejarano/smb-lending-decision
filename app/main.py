from fastapi import FastAPI

from app.db.models import Base
from app.db.session import engine
from app.api.routes.applications import router as applications_router
from app.api.routes.webhooks import router as webhooks_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Maior MVP - Lending Decision API")

app.include_router(applications_router)
app.include_router(webhooks_router)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
