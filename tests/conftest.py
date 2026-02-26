import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from main import app
from app.database import engine, AsyncSessionLocal


@pytest_asyncio.fixture
async def db_session() -> AsyncSession:
    """Provides an async DB session for unit testing tools."""
    async with AsyncSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def async_client() -> AsyncClient:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

@pytest_asyncio.fixture(autouse=True)
async def _dispose_engine_between_tests():
    yield
    await engine.dispose()