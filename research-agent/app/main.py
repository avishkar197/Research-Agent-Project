from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.database.base import Base
from app.database.session import engine
import app.database.tables  # noqa: F401


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Research Agent", version="0.1.0", lifespan=lifespan)
app.include_router(router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

