import logging
from fastapi import APIRouter, Depends

from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field

from app.database import get_db
from app.auth import get_current_user_db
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
from app.agent.agent_service import run_agent

logger = logging.getLogger(__name__)

agent_router = APIRouter(prefix="/agent", tags=["agent"])


class AgentAskRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Natural language request for the note assistant")


class AgentAskResponse(BaseModel):
    response: str


@agent_router.post("/ask", response_model=AgentAskResponse, summary="Ask the note assistant")
async def agent_ask(
    body: AgentAskRequest,
    session: AsyncSession = Depends(get_db),
    user_id: int = Depends(get_current_user_db),
):
    logger.info("Agent ask request user_id=%s message_len=%s", user_id, len(body.message))
    tools = [
        make_create_note_tool(session, user_id),
        make_search_notes_tool(session, user_id),
        make_get_note_tool(session, user_id),
        make_update_note_tool(session, user_id),
        make_delete_note_tool(session, user_id),
        make_attach_tag_to_note_tool(session, user_id),
        make_list_tags_for_note_tool(session, user_id),
        make_list_all_tags_tool(session, user_id),
        make_create_tag_tool(session, user_id),
    ]
    response_text = await run_agent(body.message, tools)
    return AgentAskResponse(response=response_text)
