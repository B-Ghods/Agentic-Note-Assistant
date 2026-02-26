import logging
from typing import List, Optional, Literal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import or_, select, func
from sqlalchemy.exc import SQLAlchemyError
from .db_models import NoteORM, TagORM, NoteTagORM
from .schemas import NoteCreate, NoteUpdate, TagCreate 

logger = logging.getLogger(__name__)


async def _commit_with_rollback(session: AsyncSession, action: str) -> None:
    try:
        await session.commit()
    except SQLAlchemyError:
        await session.rollback()
        logger.exception("Database error during %s", action)
        raise


async def create_note(session: AsyncSession, note_in: NoteCreate, user_id: int) -> NoteORM:
    note_orm = NoteORM(title=note_in.title, content=note_in.content, user_id=user_id)
    session.add(note_orm)
    await _commit_with_rollback(session, "create_note")
    await session.refresh(note_orm)
    logger.info("Created note id=%s for user_id=%s", note_orm.id, user_id)
    return note_orm


async def get_note(session:AsyncSession, note_id: int, user_id: int) -> Optional[NoteORM]:
    statement = select(NoteORM).where(NoteORM.id == note_id, NoteORM.user_id == user_id)
    result = await session.execute(statement)
    note_orm = result.scalar_one_or_none()
    return note_orm



async def get_notes(session: AsyncSession, user_id: int, search: str, page: int, limit: int) -> List[NoteORM]:
    statement = select(NoteORM).where(NoteORM.user_id == user_id)
    if search:
        pattern = f"%{search}%"
        statement = statement.where(
            or_(
                NoteORM.title.ilike(pattern),
                NoteORM.content.ilike(pattern),
            )
        )
    statement = (statement.order_by(NoteORM.id.desc()).offset((page - 1) * limit).limit(limit))
    result = await session.execute(statement)
    return result.scalars().all()


async def update_note(session: AsyncSession,note_id: int, user_id: int, note_in: NoteUpdate) -> Optional[NoteORM]:
    note_orm = await get_note(session, note_id, user_id)
    if note_orm is None:
        logger.warning("Update note failed: note_id=%s user_id=%s not found", note_id, user_id)
        return None
    update_data = note_in.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(note_orm, key, value)
    await _commit_with_rollback(session, "update_note")
    await session.refresh(note_orm)
    logger.info("Updated note id=%s for user_id=%s", note_id, user_id)
    return note_orm


async def delete_note(session: AsyncSession, note_id: int, user_id: int) -> bool:
    note_orm = await get_note(session, note_id, user_id)
    if note_orm is None or note_orm.user_id != user_id:
        logger.warning("Delete note failed: note_id=%s user_id=%s not found", note_id, user_id)
        return False
    await session.delete(note_orm)
    await _commit_with_rollback(session, "delete_note")
    logger.info("Deleted note id=%s for user_id=%s", note_id, user_id)
    return True

#=================TAGS=================#
async def create_tag_crud(session: AsyncSession, tag_in: TagCreate, user_id: int) -> TagORM:
    tag_orm = TagORM(name=tag_in.name, user_id=user_id)
    session.add(tag_orm)
    await _commit_with_rollback(session, "create_tag")
    await session.refresh(tag_orm)
    logger.info("Created tag id=%s for user_id=%s", tag_orm.id, user_id)
    return tag_orm

async def get_tag_crud(session: AsyncSession, tag_id: int, user_id: int) -> Optional[TagORM]:
    statement = select(TagORM).where(TagORM.id==tag_id, TagORM.user_id==user_id)
    result = await session.execute(statement)
    tag_orm = result.scalar_one_or_none()
    return tag_orm

async def get_tags_crud(session: AsyncSession, user_id: int) -> List[TagORM]:
    stmt = select (TagORM). where(TagORM.user_id == user_id). order_by(TagORM.name)
    result = await session.execute(stmt)
    return result.scalars().all()

async def delete_tag_crud(session: AsyncSession, tag_id: int, user_id: int) -> bool:
    tag_orm = await get_tag_crud(session, tag_id, user_id)
    if tag_orm is None or tag_orm.user_id != user_id:
        logger.warning("Delete tag failed: tag_id=%s user_id=%s not found", tag_id, user_id)
        return False
    await session.delete(tag_orm)
    await _commit_with_rollback(session, "delete_tag")
    logger.info("Deleted tag id=%s for user_id=%s", tag_id, user_id)
    return True


async def get_note_tags_crud(session: AsyncSession, note_id: int, user_id:int) -> List[TagORM]:
    stmt = select(TagORM).join(NoteTagORM, NoteTagORM.tag_id == TagORM.id) .join(NoteORM,NoteTagORM.note_id == NoteORM.id) .where (NoteORM.id == note_id, NoteORM.user_id == user_id). order_by (TagORM.name)
    result = await session.execute(stmt)
    return result.scalars().all()

async def create_tag_and_attach_to_note_crud(
    session: AsyncSession,
    tag_in: TagCreate,
    note_id: int,
    user_id: int,
) -> TagORM | Literal["note_not_found", "already_attached"]:
    note_stmt = select(NoteORM).where(NoteORM.id == note_id, NoteORM.user_id == user_id)
    note_result = await session.execute(note_stmt)
    note_orm = note_result.scalar_one_or_none()
    if note_orm is None:
        logger.warning("Create+attach tag failed: note_id=%s user_id=%s not found", note_id, user_id)
        return "note_not_found"

    tag_stmt = select(TagORM).where(
        TagORM.user_id == user_id,
        func.lower(TagORM.name) == tag_in.name.lower(),
    )
    tag_result = await session.execute(tag_stmt)
    tag_orm = tag_result.scalar_one_or_none()

    if tag_orm is None:
        tag_orm = TagORM(name=tag_in.name, user_id=user_id)
        session.add(tag_orm)
        await session.flush()

    link_stmt = select(NoteTagORM).where(
        NoteTagORM.note_id == note_id,
        NoteTagORM.tag_id == tag_orm.id,
    )
    link_result = await session.execute(link_stmt)
    existing_link = link_result.scalar_one_or_none()
    if existing_link is not None:
        logger.warning("Create+attach tag skipped: tag already attached note_id=%s tag_id=%s", note_id, tag_orm.id)
        return "already_attached"

    session.add(NoteTagORM(note_id=note_id, tag_id=tag_orm.id))
    await _commit_with_rollback(session, "create_tag_and_attach_to_note")
    await session.refresh(tag_orm)
    logger.info("Attached tag id=%s to note_id=%s user_id=%s", tag_orm.id, note_id, user_id)
    return tag_orm



