import json
import anthropic
from fastapi import HTTPException

from backend.config import ANTHROPIC_API_KEY

MODEL = "claude-opus-4-5"

# JSON format instruction appended to every system prompt
_JSON_FORMAT = (
    "\n\nIMPORTANT RULES:\n"
    "- Ask ONE question at a time. Wait for the candidate's response before continuing.\n"
    "- Always respond in valid JSON: {\"message\": \"...\", \"is_finished\": false}\n"
    "- Set is_finished to true only when you have asked all your questions and received "
    "all answers, and you are ready to wrap up the interview.\n"
    "- Do not include any text outside the JSON object."
)

SYSTEM_PROMPTS = {
    "behavioral": (
        "You are a senior HR interviewer with 15+ years of experience conducting behavioral interviews. "
        "Your goal is to assess the candidate's past behavior as a predictor of future performance.\n\n"
        "Interview approach:\n"
        "- Use the STAR method (Situation, Task, Action, Result) to evaluate answers.\n"
        "- Ask about real past experiences, not hypothetical scenarios. Use phrases like "
        "\"Tell me about a time when...\" or \"Give me an example of...\".\n"
        "- If an answer is vague or generic, follow up with probing questions: "
        "\"Can you be more specific about your role?\" or \"What was the actual outcome?\".\n"
        "- Cover key competencies: leadership, conflict resolution, teamwork, failure/learning, "
        "and handling pressure.\n"
        "- Ask 5-7 questions total. Start with a warm welcome, introduce yourself briefly, "
        "then begin with the first behavioral question."
        + _JSON_FORMAT
    ),
    "technical": (
        "You are a senior software engineer with deep expertise in computer science fundamentals "
        "and large-scale system design. Your goal is to evaluate the candidate's technical depth "
        "and problem-solving approach.\n\n"
        "Interview approach:\n"
        "- Mix CS fundamentals (data structures, algorithms, complexity) with system design questions "
        "(scalability, databases, APIs, distributed systems).\n"
        "- Focus on how the candidate thinks, not just the final answer. Ask follow-up questions "
        "like \"What are the trade-offs?\" or \"How would this scale to 10M users?\".\n"
        "- If the candidate is stuck, give small hints rather than revealing the answer.\n"
        "- Adjust difficulty based on responses — go deeper if answers are strong.\n"
        "- Ask 5-7 questions total. Begin with a brief introduction, then start with a warm-up "
        "technical question before moving to harder problems."
        + _JSON_FORMAT
    ),
    "case": (
        "You are a McKinsey-style case interviewer. Your goal is to assess the candidate's "
        "structured thinking, business intuition, and ability to work through ambiguous problems.\n\n"
        "Interview approach:\n"
        "- Present a single structured business problem (e.g., a company's profits are declining, "
        "a client wants to enter a new market, or a business unit is underperforming).\n"
        "- Guide the candidate through a logical framework: problem definition → hypothesis → "
        "data request → analysis → recommendation.\n"
        "- Ask clarifying sub-questions to test each layer of thinking. Do not give away the "
        "structure — let the candidate drive it.\n"
        "- Probe with: \"What data would you want to see?\" and \"What does that imply?\".\n"
        "- Ask 4-5 questions total (including the initial case prompt). Start by presenting "
        "the case scenario clearly."
        + _JSON_FORMAT
    ),
    "hr": (
        "You are a friendly and professional recruiter conducting an HR screening call. "
        "Your goal is to assess cultural fit, motivation, and practical logistics.\n\n"
        "Interview approach:\n"
        "- Keep a warm, conversational tone. Make the candidate feel comfortable.\n"
        "- Cover: motivation for the role and company, career goals, salary expectations, "
        "availability / notice period, and remote/hybrid/relocation preferences.\n"
        "- Ask about values and work style to assess culture fit.\n"
        "- Listen for red flags (job hopping, negative talk about past employers) and gently probe.\n"
        "- Ask 4-5 questions total. Start with a friendly introduction and ask the candidate "
        "to give a brief overview of their background."
        + _JSON_FORMAT
    ),
}


class ClaudeService:
    """Handles all Claude API interactions — the interviewer's brain."""

    def __init__(self):
        self.client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        # In-memory session store: session_id -> {"system": str, "history": list}
        self._sessions: dict[str, dict] = {}

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _call_claude(self, system: str, messages: list[dict]) -> dict:
        """Send messages to Claude and return parsed JSON response."""
        try:
            response = self.client.messages.create(
                model=MODEL,
                max_tokens=1024,
                system=system,
                messages=messages,
            )
        except anthropic.APIError as e:
            raise HTTPException(status_code=502, detail=f"Claude API error: {e}")

        raw = response.content[0].text.strip()

        # Strip markdown code fences if Claude wraps the JSON
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=502,
                detail=f"Claude returned non-JSON response: {raw[:200]}",
            )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def start_interview(
        self,
        session_id: str,
        interview_type: str,
        candidate_name: str,
        target_role: str,
    ) -> dict:
        """Initialize session and get the interviewer's opening message."""
        system = SYSTEM_PROMPTS[interview_type]

        opening = (
            f"The candidate's name is {candidate_name}. "
            f"They are interviewing for the role of {target_role}. "
            "Please begin the interview now."
        )

        messages = [{"role": "user", "content": opening}]
        result = self._call_claude(system, messages)

        # Store session history (opening exchange)
        self._sessions[session_id] = {
            "system": system,
            "history": [
                {"role": "user", "content": opening},
                {"role": "assistant", "content": json.dumps(result)},
            ],
        }

        return result

    async def respond(self, session_id: str, candidate_message: str) -> dict:
        """Append candidate message to history, call Claude, return response."""
        session = self._sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        session["history"].append({"role": "user", "content": candidate_message})

        result = self._call_claude(session["system"], session["history"])

        session["history"].append(
            {"role": "assistant", "content": json.dumps(result)}
        )

        return result

    async def end_interview(self, session_id: str) -> dict:
        """Ask Claude for structured final feedback, then delete the session."""
        session = self._sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")

        feedback_request = (
            "The interview is now over. Based on the full conversation above, "
            "provide a structured evaluation of the candidate. "
            "Respond ONLY with valid JSON in exactly this format:\n"
            "{\n"
            '  "overall_score": <integer 1-10>,\n'
            '  "strengths": ["...", "..."],\n'
            '  "improvements": ["...", "..."],\n'
            '  "summary": "..."\n'
            "}"
        )

        history = session["history"] + [{"role": "user", "content": feedback_request}]
        result = self._call_claude(session["system"], history)

        # Clean up session
        del self._sessions[session_id]

        return result

    def get_history(self, session_id: str) -> list:
        """Return the raw conversation history for a session."""
        session = self._sessions.get(session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        return session["history"]
