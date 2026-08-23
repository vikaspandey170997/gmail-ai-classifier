from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime

from app.database import get_db
from app.models import DBEmail, DBSettings, EmailResponse, ManualReplyRequest
from app.services.google_ai_service import GoogleAIService
from app.services.gmail_service import GmailService
from app.services.mock_service import get_synthetic_seed_emails

router = APIRouter(prefix="/api/emails", tags=["emails"])

@router.get("", response_model=List[EmailResponse])
def get_emails(
    category: Optional[str] = None,
    is_job: Optional[bool] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    query = db.query(DBEmail)
    
    if category and category != "All":
        query = query.filter(DBEmail.category == category)
    if is_job is not None:
        query = query.filter(DBEmail.is_job_opportunity == is_job)
    if search:
        search_fmt = f"%{search}%"
        query = query.filter(
            (DBEmail.subject.like(search_fmt)) |
            (DBEmail.sender.like(search_fmt)) |
            (DBEmail.body.like(search_fmt))
        )
        
    return query.order_by(DBEmail.timestamp.desc(), DBEmail.id.desc()).all()

@router.post("/sync")
def sync_emails(db: Session = Depends(get_db)):
    settings = db.query(DBSettings).first()
    if not settings:
        settings = DBSettings()
        db.add(settings)
        db.commit()

    candidate_profile = {
        "candidate_name": settings.candidate_name,
        "candidate_role": settings.candidate_role,
        "candidate_experience_years": settings.candidate_experience_years,
        "candidate_skills": settings.candidate_skills,
        "candidate_portfolio_url": settings.candidate_portfolio_url,
        "auto_reply_custom_template": settings.auto_reply_custom_template
    }

    ai_service = GoogleAIService(api_key=settings.gemini_api_key)
    gmail_svc = GmailService(
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        token_json=settings.oauth_token_json
    )

    incoming_emails = []
    if gmail_svc.is_connected():
        incoming_emails = gmail_svc.fetch_recent_emails(max_results=250)
    
    if not incoming_emails:
        incoming_emails = get_synthetic_seed_emails()

    new_count = 0
    classified_count = 0
    auto_reply_count = 0

    for item in incoming_emails:
        existing = db.query(DBEmail).filter(DBEmail.message_id == item["message_id"]).first()
        if existing:
            continue

        new_count += 1
        classification = ai_service.classify_email(
            subject=item["subject"],
            body=item["body"],
            sender=item["sender"],
            candidate_profile=candidate_profile
        )

        is_job = classification.get("is_job_opportunity", False)
        auto_reply_status = "None"
        auto_reply_content = classification.get("auto_reply_content", "")

        if is_job and settings.auto_reply_enabled and classification.get("confidence", 0.0) >= settings.confidence_threshold:
            if settings.auto_reply_mode == "Auto Send" and gmail_svc.is_connected():
                sent_ok = gmail_svc.send_reply(
                    to_email=item["sender_email"],
                    subject=item["subject"],
                    body_text=auto_reply_content,
                    thread_id=item.get("thread_id")
                )
                if sent_ok:
                    auto_reply_status = "Sent"
                    auto_reply_count += 1
                else:
                    auto_reply_status = "Drafted"
            else:
                if gmail_svc.is_connected():
                    gmail_svc.create_draft(
                        to_email=item["sender_email"],
                        subject=item["subject"],
                        body_text=auto_reply_content,
                        thread_id=item.get("thread_id")
                    )
                    auto_reply_status = "Drafted"
                else:
                    auto_reply_status = "Draft Queue (Demo)"
                auto_reply_count += 1

        email_db = DBEmail(
            message_id=item["message_id"],
            thread_id=item.get("thread_id"),
            subject=item["subject"],
            sender=item["sender"],
            sender_email=item["sender_email"],
            recipient=item.get("recipient", "me"),
            date_str=item.get("date_str", ""),
            timestamp=item.get("timestamp", datetime.utcnow()),
            body=item["body"],
            snippet=item.get("snippet", ""),
            category=classification.get("category", "Unclassified"),
            confidence=classification.get("confidence", 0.0),
            reasoning=classification.get("reasoning", ""),
            key_topics=classification.get("key_topics", ""),
            embedding_scores=classification.get("embedding_scores", ""),
            is_job_opportunity=is_job,
            auto_reply_status=auto_reply_status,
            auto_reply_content=auto_reply_content,
            auto_reply_sent_at=datetime.utcnow() if auto_reply_status in ["Sent", "Drafted"] else None
        )
        db.add(email_db)
        classified_count += 1

    db.commit()

    return {
        "status": "success",
        "synced_total": len(incoming_emails),
        "new_added": new_count,
        "classified_count": classified_count,
        "auto_replies_triggered": auto_reply_count,
        "mode": "Gmail API" if gmail_svc.is_connected() else "Synthetic Demo Mode"
    }

@router.post("/{email_id}/reclassify")
def reclassify_email(email_id: int, new_category: Optional[str] = None, db: Session = Depends(get_db)):
    email = db.query(DBEmail).filter(DBEmail.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    settings = db.query(DBSettings).first()
    candidate_profile = {
        "candidate_name": settings.candidate_name if settings else "Alex Johnson",
        "candidate_role": settings.candidate_role if settings else "Senior Full Stack Engineer",
        "candidate_experience_years": settings.candidate_experience_years if settings else "6+ years",
        "candidate_skills": settings.candidate_skills if settings else "Python, React",
        "candidate_portfolio_url": settings.candidate_portfolio_url if settings else "https://github.com",
        "auto_reply_custom_template": settings.auto_reply_custom_template if settings else ""
    }

    if new_category:
        email.category = new_category
        email.is_job_opportunity = (new_category == "Job Opportunity")
        email.confidence = 0.95
        email.reasoning = f"Manually classified as {new_category} by user."
    else:
        ai_service = GoogleAIService(api_key=settings.gemini_api_key if settings else "")
        classification = ai_service.classify_email(
            subject=email.subject,
            body=email.body,
            sender=email.sender,
            candidate_profile=candidate_profile
        )
        email.category = classification.get("category", email.category)
        email.confidence = classification.get("confidence", email.confidence)
        email.reasoning = classification.get("reasoning", email.reasoning)
        email.key_topics = classification.get("key_topics", email.key_topics)
        email.is_job_opportunity = classification.get("is_job_opportunity", False)
        if classification.get("auto_reply_content"):
            email.auto_reply_content = classification.get("auto_reply_content")

    if email.is_job_opportunity and not email.auto_reply_content:
        template = candidate_profile["auto_reply_custom_template"]
        if template:
            email.auto_reply_content = template.format(
                recruiter_name=email.sender.split("<")[0].strip() or "Hiring Manager",
                company_name="your team",
                job_title="the open position",
                candidate_name=candidate_profile["candidate_name"],
                skills=candidate_profile["candidate_skills"],
                experience_years=candidate_profile["candidate_experience_years"],
                portfolio_url=candidate_profile["candidate_portfolio_url"]
            )
            email.auto_reply_status = "Drafted"

    db.commit()
    db.refresh(email)
    return {"status": "success", "category": email.category, "is_job": email.is_job_opportunity}

@router.post("/{email_id}/reply")
def trigger_manual_reply(email_id: int, payload: ManualReplyRequest, db: Session = Depends(get_db)):
    email = db.query(DBEmail).filter(DBEmail.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")

    settings = db.query(DBSettings).first()
    gmail_svc = GmailService(
        client_id=settings.google_client_id if settings else "",
        client_secret=settings.google_client_secret if settings else "",
        token_json=settings.oauth_token_json if settings else ""
    )

    if gmail_svc.is_connected() and payload.mode == "Send":
        sent = gmail_svc.send_reply(
            to_email=email.sender_email,
            subject=email.subject,
            body_text=payload.reply_content,
            thread_id=email.thread_id
        )
        if sent:
            email.auto_reply_status = "Manual_Sent"
            email.auto_reply_content = payload.reply_content
            email.auto_reply_sent_at = datetime.utcnow()
            db.commit()
            return {"status": "success", "message": "Reply sent via Gmail API"}
    
    email.auto_reply_status = "Sent (Simulated)" if payload.mode == "Send" else "Drafted"
    email.auto_reply_content = payload.reply_content
    email.auto_reply_sent_at = datetime.utcnow()
    db.commit()

    return {"status": "success", "message": f"Reply saved ({email.auto_reply_status})"}

@router.delete("/{email_id}")
def delete_email(email_id: int, db: Session = Depends(get_db)):
    email = db.query(DBEmail).filter(DBEmail.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    db.delete(email)
    db.commit()
    return {"status": "success", "message": "Email deleted"}
