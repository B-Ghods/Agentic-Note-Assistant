# Imports you need
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from dotenv import load_dotenv
import os
from typing import AsyncGenerator

# 1. Load .env
load_dotenv()

# 2. URL
DATABASE_URL = os.getenv("DATABASE_URL")

# Render and other clouds provide postgresql://; async requires postgresql+asyncpg://
if DATABASE_URL and DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://", 1)

# 3. Engine
engine = create_async_engine(DATABASE_URL, echo=True, pool_pre_ping=True)

# 4. Session factory
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# 5. Dependency
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


