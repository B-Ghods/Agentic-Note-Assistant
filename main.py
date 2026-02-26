import logging
import subprocess

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.agent.routes import agent_router
from app.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

app = FastAPI()


@app.on_event("startup")
def run_migrations_on_startup() -> None:
    """Run Alembic migrations before serving (for free-tier hosts without Pre-Deploy Command)."""
    try:
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        logger.info("Database migrations completed successfully")
    except subprocess.CalledProcessError as e:
        logger.exception("Migration failed: %s", e)
        raise


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.exception("Unhandled exception on %s %s", request.method, request.url.path)
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


app.include_router(agent_router)