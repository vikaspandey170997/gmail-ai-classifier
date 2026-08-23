from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import ClassificationTestRequest, DBSettings
from app.services.google_ai_service import GoogleAIService

router = APIRouter(prefix="/api/classifier", tags=["classifier"])

@router.post("/test")
def test_classification(payload: ClassificationTestRequest, db: Session = Depends(get_db)):
    settings = db.query(DBSettings).first()
    gemini_key = settings.gemini_api_key if settings and payload.use_gemini else ""

    profile = {
        "candidate_name": settings.candidate_name if settings else "Alex Johnson",
        "candidate_role": settings.candidate_role if settings else "Senior Full Stack Engineer",
        "candidate_experience_years": settings.candidate_experience_years if settings else "6+ years",
        "candidate_skills": settings.candidate_skills if settings else "Python, React",
        "candidate_portfolio_url": settings.candidate_portfolio_url if settings else "https://github.com",
        "auto_reply_custom_template": settings.auto_reply_custom_template if settings else ""
    }

    ai_service = GoogleAIService(api_key=gemini_key)
    result = ai_service.classify_email(
        subject="Test Inquiry Text",
        body=payload.text,
        sender="test.user@example.com",
        candidate_profile=profile
    )

    return {
        "text_tested": payload.text,
        "mode_used": "Google Gemini Flash API" if gemini_key else "Local Sentence Embedding Fallback",
        "result": result
    }
