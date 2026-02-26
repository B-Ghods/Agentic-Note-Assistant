from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from app.database import get_db


def get_current_user_id() -> int:
    return 1

async def get_current_user_db(session: AsyncSession = Depends(get_db)) -> int:
    return get_current_user_id()