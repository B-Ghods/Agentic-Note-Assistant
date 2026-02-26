import logging
import os
from pathlib import Path
from typing import Sequence

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_openai import ChatOpenAI

# Ensure .env is loaded (e.g. when running under uvicorn --reload)
load_dotenv(Path(__file__).resolve().parents[2] / ".env")

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a helpful note assistant. You help users manage their notes and tags.
You can: create, search, get, update, and delete notes; create tags; attach tags to notes; list tags for a note or all tags.
Use the available tools to carry out the user's request. For multi-step tasks (e.g. "find notes about X and tag them"), use search_notes first, then attach_tag_to_note for each result.
Respond concisely. After using tools, summarize what you did for the user."""

MAX_ITERATIONS = 10


async def run_agent(
    user_message: str,
    tools: Sequence,
) -> str:
    """Run the agent loop: LLM -> tools -> LLM until the model returns text."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY must be set in environment or .env")
    model_name = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    model = ChatOpenAI(
        model=model_name,
        temperature=0,
        api_key=api_key,
    )
    llm_with_tools = model.bind_tools(list(tools))
    tool_map = {t.name: t for t in tools}

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=user_message),
    ]

    for _ in range(MAX_ITERATIONS):
        response: AIMessage = await llm_with_tools.ainvoke(messages)

        if not response.tool_calls:
            return response.content or ""

        tool_messages = []
        for tc in response.tool_calls:
            name = tc.get("name", "") if isinstance(tc, dict) else getattr(tc, "name", "")
            args = tc.get("args", {}) if isinstance(tc, dict) else getattr(tc, "args", {}) or {}
            tc_id = tc.get("id", "") if isinstance(tc, dict) else getattr(tc, "id", "")
            if not name:
                logger.warning("Tool call missing name: %s", tc)
                continue
            tool = tool_map.get(name)
            if not tool:
                logger.warning("Unknown tool: %s", name)
                tool_messages.append(
                    ToolMessage(tool_call_id=tc_id, content=f"Error: Unknown tool {name}")
                )
                continue
            try:
                logger.info("Agent invoking tool: %s with args: %s", name, args)
                result = await tool.ainvoke(args)
                result_str = str(result)
                logger.info("Agent tool %s result: %s", name, result_str[:200] + "..." if len(result_str) > 200 else result_str)
                tool_messages.append(ToolMessage(tool_call_id=tc_id, content=str(result)))
            except Exception as e:
                logger.exception("Tool %s failed", name)
                tool_messages.append(
                    ToolMessage(tool_call_id=tc_id, content=f"Error: {e!s}")
                )

        messages.append(response)
        messages.extend(tool_messages)

    return "Sorry, I reached the maximum number of steps. Please try a simpler request."
