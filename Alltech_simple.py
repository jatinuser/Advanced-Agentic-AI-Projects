"""
HackWin Simple Agent: one file, talks straight to Ollama.
Run it with:  python hackwin_simple.py
"""

import json
from pathlib import Path

import requests

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "llama3.2"
SAVE_FILE = Path(__file__).resolve().parent / "data" / "simple_history.json"

ROLES = {
    "idea": (
        "You are a hackathon idea coach. Suggest 3 winning project ideas that can be "
        "built in 24 to 48 hours. For each one, give the problem, the solution, and the tech stack."
    ),
    "pitch": (
        "You are a pitch expert. Write a clear 2 minute pitch with a hook, problem, "
        "solution, demo flow, and a strong closing line."
    ),
    "plan": (
        "You are a project planner. Break the project into an hour by hour plan "
        "for the hackathon, with clear tasks."
    ),
    "general": "You are a friendly hackathon mentor. Give practical, honest, short answers.",
}

KEYWORDS = {
    "idea": ["idea", "ideas", "brainstorm", "theme"],
    "pitch": ["pitch", "present", "presentation", "demo", "judges"],
    "plan": ["plan", "schedule", "timeline", "tasks", "roadmap"],
}


def pick_role(message: str) -> str:
    text = message.lower()
    for role, words in KEYWORDS.items():
        if any(word in text for word in words):
            return role
    return "general"


def ask_ollama(message: str, role: str) -> str:
    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": ROLES[role]},
            {"role": "user", "content": message},
        ],
    }
    try:
        resp = requests.post(OLLAMA_URL, json=payload, timeout=300)
        resp.raise_for_status()
        return resp.json()["message"]["content"]
    except requests.exceptions.ConnectionError:
        return "ERROR: Cannot reach Ollama. Open the Ollama app from the Start menu and try again."
    except requests.exceptions.HTTPError as err:
        return f"ERROR: Ollama said no ({err}). Try running: ollama pull {MODEL}"
    except Exception as err:
        return f"ERROR: {err}"


def save(history: list) -> None:
    SAVE_FILE.parent.mkdir(parents=True, exist_ok=True)
    SAVE_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")


def main() -> None:
    print("==============================")
    print(f"HackWin Simple Agent using Ollama model: {MODEL}")
    print("Type 'exit' to quit.")
    print("==============================")

    history = []
    while True:
        try:
            user_msg = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not user_msg:
            continue
        if user_msg.lower() in {"exit", "quit"}:
            break

        role = pick_role(user_msg)
        print(f"(thinking as: {role}, first answer can take up to a minute...)")
        reply = ask_ollama(user_msg, role)
        print("\n" + reply)

        history.append({"you": user_msg, "agent": reply})
        save(history)

    print("Saved your chat. Good luck at the hackathon!")


if __name__ == "__main__":
    main()