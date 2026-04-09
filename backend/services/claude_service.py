from backend.config import ANTHROPIC_API_KEY


class ClaudeService:
    """Handles all Claude API interactions — the interviewer's brain."""

    def __init__(self):
        self.api_key = ANTHROPIC_API_KEY

    async def start_interview(self, position: str, candidate_name: str) -> str:
        """Generate a greeting and the first interview question."""
        raise NotImplementedError

    async def respond(self, session_id: str, user_message: str) -> tuple[str, bool]:
        """Reply to the candidate's message. Returns (response, is_finished)."""
        raise NotImplementedError

    async def end_interview(self, session_id: str) -> str:
        """Wrap up the interview and return a final evaluation."""
        raise NotImplementedError
