import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.agent.tools import (
    make_create_note_tool,
    make_search_notes_tool,
    make_get_note_tool,
    make_update_note_tool,
    make_delete_note_tool,
    make_attach_tag_to_note_tool,
    make_list_tags_for_note_tool,
    make_list_all_tags_tool,
    make_create_tag_tool,
)
from app.db_crud import create_note as create_note_crud
from app.schemas import NoteCreate

USER_ID = 1


@pytest.mark.asyncio
async def test_create_note_tool(db_session: AsyncSession):
    tool = make_create_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"title": "Sport Task", "content": "Go running"})
    assert "Note created with id" in result
    assert "Sport Task" in result


@pytest.mark.asyncio
async def test_search_notes_tool_empty(db_session: AsyncSession):
    tool = make_search_notes_tool(db_session, USER_ID)
    result = await tool.ainvoke({"search": "nonexistent123xyz"})
    assert result == "No notes found."


@pytest.mark.asyncio
async def test_search_notes_tool_finds_by_title(db_session: AsyncSession):
    await create_note_crud(db_session, NoteCreate(title="Work Meeting", content="Discuss Q1"), USER_ID)
    tool = make_search_notes_tool(db_session, USER_ID)
    result = await tool.ainvoke({"search": "Meeting"})
    assert "Work Meeting" in result
    assert "Discuss Q1" in result


@pytest.mark.asyncio
async def test_search_notes_tool_finds_by_content(db_session: AsyncSession):
    await create_note_crud(db_session, NoteCreate(title="Task", content="doing sport"), USER_ID)
    tool = make_search_notes_tool(db_session, USER_ID)
    result = await tool.ainvoke({"search": "sport"})
    assert "sport" in result.lower() or "Task" in result


@pytest.mark.asyncio
async def test_get_note_tool_found(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="My Note", content="Hello"), USER_ID)
    tool = make_get_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": note.id})
    assert "id=" in result
    assert "My Note" in result
    assert "Hello" in result


@pytest.mark.asyncio
async def test_get_note_tool_not_found(db_session: AsyncSession):
    tool = make_get_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": 99999})
    assert result == "Note not found."


@pytest.mark.asyncio
async def test_update_note_tool_success(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="Old", content="Content"), USER_ID)
    tool = make_update_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": note.id, "title": "New Title"})
    assert "Note updated" in result
    assert "New Title" in result


@pytest.mark.asyncio
async def test_update_note_tool_not_found(db_session: AsyncSession):
    tool = make_update_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": 99999, "title": "New"})
    assert result == "Note not found."


@pytest.mark.asyncio
async def test_update_note_tool_requires_title_or_content(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="Note", content="Content"), USER_ID)
    tool = make_update_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": note.id})
    assert "Error" in result
    assert "at least" in result.lower()


@pytest.mark.asyncio
async def test_delete_note_tool_success(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="To Delete", content="X"), USER_ID)
    tool = make_delete_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": note.id})
    assert f"Note {note.id} deleted" in result


@pytest.mark.asyncio
async def test_delete_note_tool_not_found(db_session: AsyncSession):
    tool = make_delete_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": 99999})
    assert result == "Note not found."


@pytest.mark.asyncio
async def test_attach_tag_to_note_tool_success(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="Note", content="Content"), USER_ID)
    tool = make_attach_tag_to_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": note.id, "tag_name": "work"})
    assert "attached" in result.lower()
    assert "work" in result


@pytest.mark.asyncio
async def test_attach_tag_to_note_tool_note_not_found(db_session: AsyncSession):
    tool = make_attach_tag_to_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": 99999, "tag_name": "work"})
    assert result == "Note not found."


@pytest.mark.asyncio
async def test_attach_tag_to_note_tool_already_attached(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="Note", content="Content"), USER_ID)
    tool = make_attach_tag_to_note_tool(db_session, USER_ID)
    await tool.ainvoke({"note_id": note.id, "tag_name": "repeat"})
    result = await tool.ainvoke({"note_id": note.id, "tag_name": "repeat"})
    assert "already attached" in result.lower()


@pytest.mark.asyncio
async def test_list_tags_for_note_tool_has_tags(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="Note", content="Content"), USER_ID)
    attach_tool = make_attach_tag_to_note_tool(db_session, USER_ID)
    await attach_tool.ainvoke({"note_id": note.id, "tag_name": "important"})
    list_tool = make_list_tags_for_note_tool(db_session, USER_ID)
    result = await list_tool.ainvoke({"note_id": note.id})
    assert "important" in result


@pytest.mark.asyncio
async def test_list_tags_for_note_tool_no_tags(db_session: AsyncSession):
    note = await create_note_crud(db_session, NoteCreate(title="Note", content="Content"), USER_ID)
    tool = make_list_tags_for_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": note.id})
    assert "no tags" in result.lower()


@pytest.mark.asyncio
async def test_list_tags_for_note_tool_note_not_found(db_session: AsyncSession):
    tool = make_list_tags_for_note_tool(db_session, USER_ID)
    result = await tool.ainvoke({"note_id": 99999})
    assert result == "Note not found."


@pytest.mark.asyncio
async def test_list_all_tags_tool_returns_string(db_session: AsyncSession):
    """List_all_tags returns a string (empty message or tag list). DB may have tags from other tests."""
    tool = make_list_all_tags_tool(db_session, USER_ID)
    result = await tool.ainvoke({})
    assert isinstance(result, str)
    assert result == "No tags yet." or "id=" in result


@pytest.mark.asyncio
async def test_list_all_tags_tool_with_tags(db_session: AsyncSession):
    create_tool = make_create_tag_tool(db_session, USER_ID)
    await create_tool.ainvoke({"name": "test_tag_abc"})
    list_tool = make_list_all_tags_tool(db_session, USER_ID)
    result = await list_tool.ainvoke({})
    assert "test_tag_abc" in result


@pytest.mark.asyncio
async def test_create_tag_tool(db_session: AsyncSession):
    tool = make_create_tag_tool(db_session, USER_ID)
    result = await tool.ainvoke({"name": "my_tag"})
    assert "Tag 'my_tag' created" in result
    assert "with id" in result
