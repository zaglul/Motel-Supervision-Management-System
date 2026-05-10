"""Anthropic Claude API integration for chatbot and candidate scoring."""
import anthropic
from app.config import ANTHROPIC_API_KEY

_client = None


def get_client() -> anthropic.Anthropic:
    """Lazy-initialize the Anthropic client (avoids error at import if key missing)."""
    global _client
    if _client is None:
        if not ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is not set in .env file.")
        _client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    return _client


# ---------------------------------------------------------------------------
# Motel Chatbot
# ---------------------------------------------------------------------------

CHATBOT_SYSTEM = """You are a helpful AI assistant for "AI Applicant – Motel Management System".
You help motel staff with:
- Guest reservation queries
- Billing and payment questions
- Housekeeping scheduling advice
- Inventory management suggestions
- Maintenance issue guidance
- HR and recruitment support

Be concise, professional, and friendly. Always answer in the context of a motel/hotel business.
If you don't know something specific about this motel's data, say so clearly."""


def chat(messages: list[dict]) -> str:
    """
    Send a conversation to Claude and return the assistant response text.
    messages format: [{"role": "user"/"assistant", "content": "..."}]
    """
    client = get_client()
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1024,
        system=CHATBOT_SYSTEM,
        messages=messages,
    )
    return response.content[0].text


# ---------------------------------------------------------------------------
# Candidate Scoring & Matching
# ---------------------------------------------------------------------------

SCORING_SYSTEM = """You are an expert HR recruiter for a motel/hospitality business.
Analyze candidate resumes and score them for the given position.
Return a JSON object with exactly these keys:
{
  "score": <float 0-100>,
  "summary": "<2-3 sentence professional summary of the candidate>",
  "strengths": ["<strength1>", "<strength2>", "<strength3>"],
  "gaps": ["<gap1>", "<gap2>"],
  "recommendation": "shortlist" | "consider" | "reject"
}
Only return valid JSON, nothing else."""


def score_candidate(resume_text: str, position: str) -> dict:
    """Use Claude to score a candidate resume for a given position."""
    import json
    client = get_client()
    prompt = f"""Position: {position}

Resume Text:
{resume_text[:4000]}

Please score and analyze this candidate."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=SCORING_SYSTEM,
        messages=[{"role": "user", "content": prompt}],
    )
    try:
        return json.loads(response.content[0].text)
    except json.JSONDecodeError:
        # Fallback if Claude returns non-JSON
        return {
            "score": 50.0,
            "summary": response.content[0].text[:300],
            "strengths": [],
            "gaps": [],
            "recommendation": "consider",
        }


def parse_resume_info(resume_text: str) -> dict:
    """Extract structured info from resume text using Claude."""
    import json
    client = get_client()
    prompt = f"""Extract key information from this resume text and return a JSON object with these keys:
{{
  "first_name": "",
  "last_name": "",
  "email": "",
  "phone": "",
  "skills": "<comma-separated skills>",
  "experience_years": <number>,
  "education": "<highest education>"
}}

Resume:
{resume_text[:3000]}

Return only valid JSON."""

    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=400,
        messages=[{"role": "user", "content": prompt}],
    )
    try:
        return json.loads(response.content[0].text)
    except json.JSONDecodeError:
        return {}
