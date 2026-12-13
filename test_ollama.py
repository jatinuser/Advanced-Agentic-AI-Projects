import requests

try:
    r = requests.post(
        "http://localhost:11434/api/chat",
        json={
            "model": "llama3.2",
            "messages": [{"role": "user", "content": "Give me 3 hackathon ideas"}],
            "stream": False,
        },
        timeout=300,
    )
    print("Status:", r.status_code)
    print(r.json())
except Exception as err:
    print("FAILED:", err)