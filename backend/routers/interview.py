from fastapi import APIRouter
from backend.models.schemas import (
    InterviewStartRequest,
    InterviewStartResponse,
    InterviewRespondRequest,
    InterviewRespondResponse,
    InterviewEndRequest,
)

router = APIRouter(prefix="/interview", tags=["interview"])


@router.post("/start", response_model=InterviewStartResponse)
async def start_interview(body: InterviewStartRequest):
    """Start a new interview session."""
    # TODO: call ClaudeService.start_interview
    raise NotImplementedError


@router.post("/respond", response_model=InterviewRespondResponse)
async def respond(body: InterviewRespondRequest):
    """Send candidate's answer and receive the next question."""
    # TODO: call ClaudeService.respond
    raise NotImplementedError


@router.post("/end")
async def end_interview(body: InterviewEndRequest):
    """End the session and return a final evaluation."""
    # TODO: call ClaudeService.end_interview
    raise NotImplementedError
