"""Candidate model – job applicant records with AI scoring."""
from sqlalchemy import Column, Integer, String, DateTime, Text, Float, Boolean
from datetime import datetime
from app.database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    phone = Column(String(20), default="")
    position_applied = Column(String(200), nullable=False)
    resume_path = Column(String(500), default="")        # local path to uploaded resume
    resume_text = Column(Text, default="")               # extracted text from resume
    skills = Column(Text, default="")                    # comma-separated skills
    experience_years = Column(Float, default=0)
    education = Column(String(500), default="")
    ai_score = Column(Float, default=0)                  # AI matching score 0–100
    ai_summary = Column(Text, default="")               # AI-generated candidate summary
    status = Column(String(30), default="applied")       # applied, shortlisted, interviewed, hired, rejected
    is_shortlisted = Column(Boolean, default=False)
    interview_date = Column(DateTime, nullable=True)
    notes = Column(Text, default="")
    applied_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Candidate {self.full_name} – {self.position_applied} – score:{self.ai_score}>"
