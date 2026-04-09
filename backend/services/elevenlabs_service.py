from backend.config import ELEVENLABS_API_KEY


class ElevenLabsService:
    """Synthesizes speech from text via ElevenLabs."""

    def __init__(self):
        self.api_key = ELEVENLABS_API_KEY

    async def synthesize(self, text: str, voice_id: str) -> bytes:
        """Convert text to audio. Returns mp3 bytes."""
        raise NotImplementedError
