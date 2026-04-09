from pydantic import BaseModel


# --- Requests ---

class InterviewStartRequest(BaseModel):
    # Job position the candidate is applying for
    position: str
    # Candidate's name
    candidate_name: str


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


class AudioTranscribeResponse(BaseModel):
    # Transcribed text from the audio input
    text: str
