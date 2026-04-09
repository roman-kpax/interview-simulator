from uuid import uuid4

from fastapi import APIRouter

from backend.models.schemas import (
    InterviewStartRequest,
    InterviewStartResponse,
    InterviewRespondRequest,
    InterviewRespondResponse,
    InterviewEndRequest,
    InterviewEndResponse,
)
from backend.services.claude_service import ClaudeService

router = APIRouter(prefix="/interview", tags=["interview"])

# Single shared service instance (holds in-memory session state)
_service = ClaudeService()


@router.post("/start", response_model=InterviewStartResponse)
async def start_interview(body: InterviewStartRequest):
    """Start a new interview session."""
    session_id = str(uuid4())
    result = await _service.start_interview(
        session_id=session_id,
        interview_type=body.interview_type,
        candidate_name=body.candidate_name,
        target_role=body.target_role,
    )
    return InterviewStartResponse(session_id=session_id, message=result["message"])


@router.post("/respond", response_model=InterviewRespondResponse)
async def respond(body: InterviewRespondRequest):
    """Send candidate's answer and receive the next question."""
    result = await _service.respond(
        session_id=body.session_id,
        candidate_message=body.message,
    )
    return InterviewRespondResponse(
        session_id=body.session_id,
        message=result["message"],
        is_finished=result.get("is_finished", False),
    )


@router.post("/end", response_model=InterviewEndResponse)
async def end_interview(body: InterviewEndRequest):
    """End the session and return a structured final evaluation."""
    result = await _service.end_interview(session_id=body.session_id)
    return InterviewEndResponse(**result)
