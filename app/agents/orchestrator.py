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
        "for the hackathon, with clear tasks and who does what."
    ),
    "general": (
        "You are a friendly hackathon mentor. Give practical, honest, short answers."
    ),
}

KEYWORDS = {
    "idea": ["idea", "ideas", "brainstorm", "theme"],
    "pitch": ["pitch", "present", "presentation", "demo", "judges"],
    "plan": ["plan", "schedule", "timeline", "tasks", "roadmap"],
}


class HackWinOrchestrator:
    def __init__(self, provider):
        # The provider is the LLM (mock or real) that answers messages
        self.provider = provider

    def pick_role(self, message: str) -> str:
        text = message.lower()
        for role, words in KEYWORDS.items():
            if any(word in text for word in words):
                return role
        return "general"

    def route(self, message: str) -> str:
        role = self.pick_role(message)
        return self.provider.generate(message, system_prompt=ROLES[role])