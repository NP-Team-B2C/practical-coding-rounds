"""FastAPI application factory. Run locally with: uvicorn app.main:app --reload --port 8000"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import accounts, authorizations, cards, disputes, payments, refunds, rewards, statements
from app.db import init_db
from app.errors import DomainError


def create_app(init_db_on_startup: bool = True) -> FastAPI:
    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        if init_db_on_startup:
            init_db()
        yield

    app = FastAPI(title="Lakeside Card Portal API", version="1.4.0", lifespan=lifespan)

    @app.exception_handler(DomainError)
    async def domain_error_handler(_request: Request, exc: DomainError):
        return JSONResponse(status_code=exc.status_code, content={"error": exc.code, "message": exc.message})

    @app.get("/health")
    def health():
        return {"status": "ok"}

    for module in (accounts, cards, authorizations, refunds, statements, payments, disputes, rewards):
        app.include_router(module.router)
    return app


app = create_app()
