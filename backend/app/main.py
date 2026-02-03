from fastapi import FastAPI

from app.api.v1.api import api_router
from app.core.config import settings
from app.db.init_db import init_db


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.PROJECT_NAME,
        version=settings.VERSION,
        openapi_url=f"{settings.API_V1_STR}/openapi.json",
    )

    @app.on_event("startup")
    def _startup():
        init_db()

    app.include_router(api_router, prefix=settings.API_V1_STR)
    return app


app = create_app()