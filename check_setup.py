import os
from pathlib import Path

from dotenv import dotenv_values

base = Path(__file__).resolve().parent
print("Project folder:", base)

env_path = base / ".env"
print(".env exists:", env_path.exists())
if env_path.exists():
    print(".env values:", dict(dotenv_values(env_path)))
else:
    print("Files in this folder:", [p.name for p in base.iterdir()])

prov = base / "app" / "providers" / "llm_provider.py"
text = prov.read_text(encoding="utf-8") if prov.exists() else ""
print("llm_provider.py has OllamaProvider:", "OllamaProvider" in text)

print("Windows variable USE_MOCK_LLM:", os.environ.get("USE_MOCK_LLM"))

try:
    import requests
    r = requests.get("http://localhost:11434/api/tags", timeout=5)
    print("Ollama models:", [m["name"] for m in r.json().get("models", [])])
except Exception as err:
    print("Ollama not reachable:", err)