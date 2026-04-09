from fastapi import APIRouter, UploadFile, File
from backend.models.schemas import AudioTranscribeResponse

router = APIRouter(prefix="/audio", tags=["audio"])


@router.post("/transcribe", response_model=AudioTranscribeResponse)
async def transcribe_audio(file: UploadFile = File(...)):
    """Accept an audio file and return transcribed text."""
    # TODO: call WhisperService.transcribe
    raise NotImplementedError


@router.post("/synthesize")
async def synthesize_audio(text: str, voice_id: str):
    """Accept text and return synthesized audio (mp3)."""
    # TODO: call ElevenLabsService.synthesize
    raise NotImplementedError
