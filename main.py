"""
HackWin Local Agent

Two ways to run it:
  1) CLI mode:  python main.py
  2) API mode:  uvicorn main:app --reload
"""

import json
import logging
import os
import sys
from pathlib import Path

# Make sure Python can always see the "app" package next to this file
BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from dotenv import load_dotenv  # noqa: E402
from fastapi import FastAPI, HTTPException  # noqa: E402
from pydantic import BaseModel, Field  # noqa: E402

from app.agents.orchestrator import HackWinOrchestrator  # noqa: E402
from app.providers.llm_provider import get_model_provider  # noqa: E402

# override=True means the .env file wins over any old Windows variable
ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH, override=True)

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("hackwin")

BRIEF_PATH = BASE_DIR / "data" / "project_brief.json"


def build_orchestrator() -> HackWinOrchestrator:
    # Real model is the default. Mock only if you say USE_MOCK_LLM=true
    raw_value = os.getenv("USE_MOCK_LLM", "false")
    use_mock = raw_value.strip().lower() == "true"

    print("\n==============================")
    print(f"Looking for .env at: {ENV_PATH}")
    print(f".env found: {ENV_PATH.exists()}")
    print(f"USE_MOCK_LLM value: {raw_value!r}")

    try:
        provider = get_model_provider(use_mock=use_mock)
    except Exception as err:
        print(f"WARNING: real provider failed to start: {err}")
        print("Falling back to the FAKE mock provider.")
        provider = get_model_provider(use_mock=True)

    print(f">>> Using provider: {type(provider).__name__} <<<")
    print("==============================\n")
    return HackWinOrchestrator(provider=provider)


orchestrator = build_orchestrator()

app = FastAPI(title="HackWin Local Agent")


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    response: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    message = req.message.strip()
    if not message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    try:
        return ChatResponse(response=orchestrator.route(message))
    except Exception:
        log.exception("The agent failed while handling a chat message")
        raise HTTPException(
            status_code=500,
            detail="The agent hit a problem. Check the server logs for details.",
        )


def load_progress() -> list[dict[str, str]]:
    if not BRIEF_PATH.exists():
        return []
    try:
        data = json.loads(BRIEF_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        log.warning("Could not read the old progress file, starting fresh.")
        return []


def save_progress(history: list[dict[str, str]]) -> None:
    BRIEF_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = BRIEF_PATH.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    tmp_path.replace(BRIEF_PATH)


def run_cli() -> None:
    print("HackWin CLI ready. Type 'exit' to quit.")
    history = load_progress()
    if history:
        print(f"Loaded {len(history)} earlier messages from your last session.")

    while True:
        try:
            user_msg = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nClosing up...")
            break

        if not user_msg:
            continue

        if user_msg.lower() in {"exit", "quit"}:
            break

        try:
            reply = orchestrator.route(user_msg)
        except Exception as err:
            log.exception("The agent failed on that message")
            print(f"\nSomething went wrong: {err}")
            continue

        history.append({"you": user_msg, "agent": reply})
        save_progress(history)
        print("\n" + reply)

    save_progress(history)
    print(f"Saved progress to {BRIEF_PATH}. Good luck!")


if __name__ == "__main__":
    run_cli