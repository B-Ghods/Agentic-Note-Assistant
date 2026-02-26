import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession

from langchain_core.tools import tool

from app.db_crud import (
    create_note as create_note_crud,
    get_note as get_note_crud,
    get_notes as get_notes_crud,
    update_note as update_note_crud,
    delete_note as delete_note_crud,
    create_tag_crud,
    get_tags_crud,
    get_note_tags_crud,
    create_tag_and_attach_to_note_crud,
)
from app.schemas import NoteCreate, NoteUpdate, TagCreate

logger = logging.getLogger(__name__)


def make_create_note_tool(session: AsyncSession, user_id: int):
    """Factory that returns a create_note tool bound to the given session and user_id."""

    @tool
    async def create_note(title: str, content: str) -> str:
        """Creates a new note with the given title and content. Use when the user wants to save a new note, reminder, or idea. Requires both title and content as strings."""
        note_in = NoteCreate(title=title, content=content)
        note = await create_note_crud(session, note_in, user_id)
        logger.info("Agent tool create_note: created id=%s for user_id=%s", note.id, user_id)
        return f"Note created with id {note.id}: {note.title}"

    return create_note


def make_search_notes_tool(session: AsyncSession, user_id: int):
    """Factory that returns a search_notes tool bound to the given session and user_id."""

    @tool
    async def search_notes(
        search: str = "",
        page: int = 1,
        limit: int = 10,
    ) -> str:
        """Searches notes by title, content or tag. Use when the user wants to find, list, or browse notes. Pass empty string for search to get all notes. Returns note id, title, and content for each match."""
        notes = await get_notes_crud(session, user_id, search, page, limit)
        if not notes:
            return "No notes found."
        lines = [f"id={n.id}: {n.title} | {n.content[:100]}..." if len(n.content) > 100 else f"id={n.id}: {n.title} | {n.content}" for n in notes]
        return "\n".join(lines)

    return search_notes


def make_get_note_tool(session: AsyncSession, user_id: int):
    """Factory that returns a get_note tool bound to the given session and user_id."""

    @tool
    async def get_note(note_id: int) -> str:
        """Gets a single note by its id. Use when the user wants to read or view a specific note. Requires the note id (integer)."""
        note = await get_note_crud(session, note_id, user_id)
        if note is None:
            return "Note not found."
        return f"id={note.id} | title={note.title} | content={note.content}"

    return get_note


def make_update_note_tool(session: AsyncSession, user_id: int):
    """Factory that returns an update_note tool bound to the given session and user_id."""

    @tool
    async def update_note(note_id: int, title: Optional[str] = None, content: Optional[str] = None) -> str:
        """Updates an existing note by id. Use when the user wants to edit or change a note. Provide note_id and at least one of title or content to update."""
        if title is None and content is None:
            return "Error: Provide at least title or content to update."
        note_in = NoteUpdate(**{k: v for k, v in [("title", title), ("content", content)] if v is not None})
        note = await update_note_crud(session, note_id, user_id, note_in)
        if note is None:
            return "Note not found."
        logger.info("Agent tool update_note: updated id=%s for user_id=%s", note_id, user_id)
        return f"Note updated: id={note.id} | title={note.title}"

    return update_note


def make_delete_note_tool(session: AsyncSession, user_id: int):
    """Factory that returns a delete_note tool bound to the given session and user_id."""

    @tool
    async def delete_note(note_id: int) -> str:
        """Deletes a note by id. Use when the user wants to remove or delete a note. Requires the note id (integer)."""
        deleted = await delete_note_crud(session, note_id, user_id)
        if not deleted:
            return "Note not found."
        logger.info("Agent tool delete_note: deleted id=%s for user_id=%s", note_id, user_id)
        return f"Note {note_id} deleted."

    return delete_note


def make_attach_tag_to_note_tool(session: AsyncSession, user_id: int):
    """Factory that returns an attach_tag_to_note tool bound to the given session and user_id."""

    @tool
    async def attach_tag_to_note(note_id: int, tag_name: str) -> str:
        """Attaches a tag to a note. Creates the tag if it does not exist. Use when the user wants to tag, label, or categorize a note. Requires note_id (integer) and tag_name (string)."""
        result = await create_tag_and_attach_to_note_crud(session, TagCreate(name=tag_name), note_id, user_id)
        if result == "note_not_found":
            return "Note not found."
        if result == "already_attached":
            return f"Tag '{tag_name}' is already attached to note {note_id}."
        logger.info("Agent tool attach_tag_to_note: attached tag=%s to note_id=%s", tag_name, note_id)
        return f"Tag '{result.name}' (id={result.id}) attached to note {note_id}."

    return attach_tag_to_note


def make_list_tags_for_note_tool(session: AsyncSession, user_id: int):
    """Factory that returns a list_tags_for_note tool bound to the given session and user_id."""

    @tool
    async def list_tags_for_note(note_id: int) -> str:
        """Lists all tags attached to a note. Use when the user wants to see what tags a note has. Requires note_id (integer)."""
        note = await get_note_crud(session, note_id, user_id)
        if note is None:
            return "Note not found."
        tags = await get_note_tags_crud(session, note_id, user_id)
        if not tags:
            return f"Note {note_id} has no tags."
        return ", ".join(f"{t.name} (id={t.id})" for t in tags)

    return list_tags_for_note


def make_list_all_tags_tool(session: AsyncSession, user_id: int):
    """Factory that returns a list_all_tags tool bound to the given session and user_id."""

    @tool
    async def list_all_tags() -> str:
        """Lists all tags for the user. Use when the user wants to see their tags or available tags."""
        tags = await get_tags_crud(session, user_id)
        if not tags:
            return "No tags yet."
        return ", ".join(f"{t.name} (id={t.id})" for t in tags)

    return list_all_tags


def make_create_tag_tool(session: AsyncSession, user_id: int):
    """Factory that returns a create_tag tool bound to the given session and user_id."""

    @tool
    async def create_tag(name: str) -> str:
        """Creates a new tag. Use when the user wants to create a tag without attaching it to a note. Requires name (string)."""
        tag = await create_tag_crud(session, TagCreate(name=name), user_id)
        logger.info("Agent tool create_tag: created id=%s for user_id=%s", tag.id, user_id)
        return f"Tag '{tag.name}' created with id {tag.id}."

    return create_tag
