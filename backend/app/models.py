from sqlalchemy import Column, Integer, String, Float, Text, Boolean, DateTime
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from app.database import Base

# SQLAlchemy Models
class DBEmail(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    message_id = Column(String, unique=True, index=True)
    thread_id = Column(String, nullable=True)
    subject = Column(String, index=True)
    sender = Column(String)
    sender_email = Column(String)
    recipient = Column(String)
    date_str = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)
    body = Column(Text)
    snippet = Column(String)
    
    # Classification fields
    category = Column(String, default="Unclassified")
    confidence = Column(Float, default=0.0)
    reasoning = Column(Text, nullable=True)
    key_topics = Column(Text, nullable=True) # JSON or comma-separated
    embedding_scores = Column(Text, nullable=True) # JSON string of category distances
    
    # Auto reply fields
    is_job_opportunity = Column(Boolean, default=False)
    auto_reply_status = Column(String, default="None") # None, Pending, Drafted, Sent, Manual_Sent, Skipped, Disabled
    auto_reply_content = Column(Text, nullable=True)
    auto_reply_sent_at = Column(DateTime, nullable=True)

class DBSettings(Base):
    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    google_client_id = Column(String, default="")
    google_client_secret = Column(String, default="")
    gemini_api_key = Column(String, default="")
    oauth_token_json = Column(Text, default="")
    
    # Classification & Auto-Reply Rules
    auto_reply_enabled = Column(Boolean, default=True)
    auto_reply_mode = Column(String, default="Draft Queue") # "Draft Queue" or "Auto Send"
    confidence_threshold = Column(Float, default=0.70)
    
    # User Candidate Profile for personalized auto-replies
    candidate_name = Column(String, default="Alex Johnson")
    candidate_role = Column(String, default="Senior Full Stack & AI Engineer")
    candidate_skills = Column(String, default="Python, FastAPI, React, Node.js, PyTorch, AWS, Docker")
    candidate_experience_years = Column(String, default="6+ years")
    candidate_portfolio_url = Column(String, default="https://github.com/alexjohnson-dev")
    candidate_notice_period = Column(String, default="Immediate / 2 weeks")
    auto_reply_custom_template = Column(Text, default="""Hi {recruiter_name},

Thank you for reaching out regarding the {job_title} role at {company_name}! 

I am currently open to exciting new opportunities. With over {experience_years} of experience building scalable software and AI-driven platforms, I believe my background aligns well with what you're looking for.

Key Stack: {skills}
Portfolio / Code Samples: {portfolio_url}

I would be happy to discuss how my background fits your team's goals. Please feel free to suggest a convenient time for a brief introductory call.

Best regards,
{candidate_name}
""")

class DBLog(Base):
    __tablename__ = "logs"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    level = Column(String, default="INFO")
    message = Column(Text)
    category = Column(String, default="System")

# Pydantic Schemas
class EmailBase(BaseModel):
    subject: str
    sender: str
    sender_email: Optional[str] = ""
    recipient: Optional[str] = ""
    date_str: Optional[str] = ""
    body: str
    snippet: Optional[str] = ""

class EmailResponse(EmailBase):
    id: int
    message_id: str
    timestamp: datetime
    category: str
    confidence: float
    reasoning: Optional[str] = ""
    key_topics: Optional[str] = ""
    embedding_scores: Optional[str] = ""
    is_job_opportunity: bool
    auto_reply_status: str
    auto_reply_content: Optional[str] = ""
    auto_reply_sent_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class SettingsSchema(BaseModel):
    google_client_id: Optional[str] = ""
    google_client_secret: Optional[str] = ""
    gemini_api_key: Optional[str] = ""
    auto_reply_enabled: bool = True
    auto_reply_mode: str = "Draft Queue"
    confidence_threshold: float = 0.70
    candidate_name: str = "Alex Johnson"
    candidate_role: str = "Senior Full Stack & AI Engineer"
    candidate_skills: str = "Python, FastAPI, React, Node.js, PyTorch, AWS"
    candidate_experience_years: str = "6+ years"
    candidate_portfolio_url: str = "https://github.com/alexjohnson-dev"
    candidate_notice_period: str = "Immediate / 2 weeks"
    auto_reply_custom_template: str

    class Config:
        from_attributes = True

class ClassificationTestRequest(BaseModel):
    text: str
    use_gemini: bool = True

class ManualReplyRequest(BaseModel):
    reply_content: str
    mode: str = "Send" # "Send" or "Save Draft"
