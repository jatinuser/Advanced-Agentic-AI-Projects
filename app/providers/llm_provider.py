import os


class MockProvider:
    """A fake LLM. It only repeats your message."""

    def generate(self, message: str, system_prompt: str | None = None) -> str:
        return f"[mock reply] You said: {message}"


class OllamaProvider:
    """Real answers from a free model running on your own PC."""

    def __init__(self) -> None:
        try:
            import requests
        except ImportError as err:
            raise ValueError("The requests package is missing. Run: pip install requests") from err

        self.requests = requests
        base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
        self.url = base_url + "/api/chat"
        self.model = os.getenv("OLLAMA_MODEL", "llama3.2")

    def generate(self, message: str, system_prompt: str | None = None) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": message})

        try:
            resp = self.requests.post(
                self.url,
                json={"model": self.model, "messages": messages, "stream": False},
                timeout=300,
            )
            resp.raise_for_status()
        except self.requests.exceptions.ConnectionError as err:
            raise RuntimeError(
                "Cannot reach Ollama. Open the Ollama app from the Start menu and try again."
            ) from err
        except self.requests.exceptions.HTTPError as err:
            raise RuntimeError(
                f"Ollama returned an error. Did you run: ollama pull {self.model} ? ({err})"
            ) from err

        return resp.json()["message"]["content"]


def get_model_provider(use_mock: bool = True):
    if use_mock:
        return MockProvider()
    return OllamaProvider()