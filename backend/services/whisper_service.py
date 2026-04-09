from backend.config import OPENAI_API_KEY


class WhisperService:
    """Transcribes audio to text via OpenAI Whisper."""

    def __init__(self):
        self.api_key = OPENAI_API_KEY

    async def transcribe(self, audio_bytes: bytes, filename: str = "audio.webm") -> str:
        """Convert audio bytes to text. Returns the recognized string."""
        raise NotImplementedError
