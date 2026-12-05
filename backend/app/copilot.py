"""Local-development AI Copilot using the existing ADK YAML agents."""
import asyncio
import logging
from collections import OrderedDict
from contextlib import aclosing
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from google.adk.agents import config_agent_utils
from google.adk.agents.run_config import RunConfig
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

router = APIRouter(prefix="/api/copilot", tags=["AI Copilot"])
logger = logging.getLogger(__name__)
APP = "supplyaxis_ai"
USER = "local_operator"
CONFIG = Path(__file__).resolve().parents[2] / APP / "root_agent.yaml"
_sessions = InMemorySessionService()
_runner = None
_lock = asyncio.Lock()
_recent = OrderedDict()
MAX_SESSIONS = 24
MAX_TURNS = 20


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=3000)
    session_id: UUID | None = None


async def run_turn(request: ChatRequest):
    global _runner
    if not request.message.strip():
        raise HTTPException(422, "Enter a message.")
    if _lock.locked():
        raise HTTPException(429, "Copilot is busy. Try again shortly.")
    async with _lock:
        if _runner is None:
            root = config_agent_utils.from_config(str(CONFIG))
            _runner = Runner(agent=root, app_name=APP, session_service=_sessions)
        if request.session_id is None:
            while len(_recent) >= MAX_SESSIONS:
                old, _ = _recent.popitem(last=False)
                await _sessions.delete_session(app_name=APP, user_id=USER, session_id=old)
            session = await _sessions.create_session(app_name=APP, user_id=USER)
            sid = session.id
            _recent[sid] = 0
        else:
            sid = str(request.session_id)
            if sid not in _recent:
                raise HTTPException(409, "Conversation expired. Start a new chat.")
            if _recent[sid] >= MAX_TURNS:
                raise HTTPException(409, "Conversation limit reached. Start a new chat.")
        _recent[sid] += 1
        _recent.move_to_end(sid)
        trace = []
        answers = []
        authors = []
        async with asyncio.timeout(90):
            async with aclosing(_runner.run_async(
                user_id=USER, session_id=sid,
                new_message=types.Content(role="user", parts=[types.Part(text=request.message.strip())]),
                run_config=RunConfig(max_llm_calls=12),
            )) as events:
                async for event in events:
                    if getattr(event, "error_code", None):
                        raise RuntimeError("Agent returned an error")
                    if event.author != "user" and event.author not in authors:
                        authors.append(event.author)
                    parts = event.content.parts if event.content and event.content.parts else []
                    for part in parts:
                        if part.function_call:
                            trace.append({"agent": event.author, "tool": part.function_call.name, "state": "called"})
                        if part.function_response:
                            result = part.function_response.response or {}
                            inner = result.get("result", result) if isinstance(result, dict) else {}
                            status = inner.get("status") if isinstance(inner, dict) else None
                            trace.append({"agent": event.author, "tool": part.function_response.name,
                                          "state": "error" if status == "error" else "success" if status == "success" else "returned"})
                    if event.author != "user" and event.is_final_response():
                        text = "\n".join(p.text for p in parts if p.text and not getattr(p, "thought", False))
                        if text.strip():
                            answers.append(text)
        return {"status": "success", "session_id": sid,
                "reply": "\n\n".join(answers) or "The agent returned no text. Check the execution trace and stored records.",
                "agents": authors, "trace": trace}


@router.post("/chat")
async def chat(request: ChatRequest):
    try:
        return await run_turn(request)
    except HTTPException:
        raise
    except Exception as exc:
        logger.warning("Copilot execution failed: %s", type(exc).__name__)
        raise HTTPException(502, "Agent request failed or timed out. Check the backend terminal and stored records before retrying an action.") from None
