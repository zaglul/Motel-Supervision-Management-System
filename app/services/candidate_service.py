"""Candidate (job applicant) management and AI-powered matching."""
from sqlalchemy.orm import Session
from app.models.candidate import Candidate


def add_candidate(session: Session, **kwargs) -> Candidate:
    candidate = Candidate(**kwargs)
    session.add(candidate)
    session.commit()
    session.refresh(candidate)
    return candidate


def update_candidate(session: Session, candidate_id: int, **kwargs) -> Candidate:
    candidate = session.get(Candidate, candidate_id)
    for key, value in kwargs.items():
        if hasattr(candidate, key):
            setattr(candidate, key, value)
    session.commit()
    return candidate


def score_and_update(session: Session, candidate_id: int) -> Candidate:
    """Run AI scoring on a candidate and save results."""
    from app.services import ai_service  # lazy import – avoids failure when anthropic not installed
    candidate = session.get(Candidate, candidate_id)
    if not candidate.resume_text:
        return candidate

    result = ai_service.score_candidate(candidate.resume_text, candidate.position_applied)
    candidate.ai_score = result.get("score", 0)
    candidate.ai_summary = result.get("summary", "")
    if result.get("recommendation") == "shortlist":
        candidate.is_shortlisted = True
    session.commit()
    return candidate


def get_shortlisted(session: Session) -> list[Candidate]:
    return (
        session.query(Candidate)
        .filter(Candidate.is_shortlisted == True)
        .order_by(Candidate.ai_score.desc())
        .all()
    )


def get_all_candidates(session: Session) -> list[Candidate]:
    return session.query(Candidate).order_by(Candidate.ai_score.desc()).all()


def get_candidates_by_position(session: Session, position: str) -> list[Candidate]:
    return (
        session.query(Candidate)
        .filter(Candidate.position_applied.ilike(f"%{position}%"))
        .order_by(Candidate.ai_score.desc())
        .all()
    )
