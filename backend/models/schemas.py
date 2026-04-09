from pydantic import BaseModel
from typing import Literal


# --- Requests ---

class InterviewStartRequest(BaseModel):
    # Type of interview to conduct
    interview_type: Literal["behavioral", "technical", "case", "hr"]
    # Candidate's name
    candidate_name: str
    # Role the candidate is applying for
    target_role: str


class InterviewRespondRequest(BaseModel):
    # Current session ID
    session_id: str
    # Candidate's response text
    message: str


class InterviewEndRequest(BaseModel):
    # Session ID to terminate
    session_id: str


# --- Responses ---

class InterviewStartResponse(BaseModel):
    # Newly created session ID
    session_id: str
    # Interviewer's opening message
    message: str


class InterviewRespondResponse(BaseModel):
    # Interviewer's reply
    message: str
    # Session ID
    session_id: str
    # Whether the interview has ended
    is_finished: bool


class InterviewEndResponse(BaseModel):
    # Overall score out of 10
    overall_score: int
    # List of candidate strengths
    strengths: list[str]
    # List of areas to improve
    improvements: list[str]
    # Short narrative summary
    summary: str


class AudioTranscribeResponse(BaseModel):
    # Transcribed text from the audio input
    text: str
