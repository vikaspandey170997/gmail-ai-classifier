from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
import json
from app.database import get_db
from app.models import DBEmail

router = APIRouter(prefix="/api/analytics", tags=["analytics"])

@router.get("")
def get_analytics(db: Session = Depends(get_db)):
    total_emails = db.query(DBEmail).count()
    job_opps = db.query(DBEmail).filter(DBEmail.is_job_opportunity == True).count()
    auto_replied = db.query(DBEmail).filter(DBEmail.auto_reply_status.in_(["Sent", "Manual_Sent", "Drafted", "Draft Queue (Demo)", "Sent (Simulated)"])).count()
    
    # Average confidence calculation
    avg_conf = db.query(func.avg(DBEmail.confidence)).scalar() or 0.0

    # Category breakdown
    categories_query = db.query(DBEmail.category, func.count(DBEmail.id)).group_by(DBEmail.category).all()
    category_distribution = [{"name": cat or "Unclassified", "value": count} for cat, count in categories_query]

    # Auto-reply status breakdown
    reply_query = db.query(DBEmail.auto_reply_status, func.count(DBEmail.id)).group_by(DBEmail.auto_reply_status).all()
    reply_status_distribution = [{"status": status or "None", "count": count} for status, count in reply_query]

    # Confidence distribution histogram buckets
    confidence_buckets = [
        {"range": "90% - 100%", "count": db.query(DBEmail).filter(DBEmail.confidence >= 0.90).count()},
        {"range": "75% - 89%", "count": db.query(DBEmail).filter(DBEmail.confidence >= 0.75, DBEmail.confidence < 0.90).count()},
        {"range": "50% - 74%", "count": db.query(DBEmail).filter(DBEmail.confidence >= 0.50, DBEmail.confidence < 0.75).count()},
        {"range": "< 50%", "count": db.query(DBEmail).filter(DBEmail.confidence < 0.50).count()},
    ]

    # Recent activity
    recent_emails = db.query(DBEmail).order_by(DBEmail.id.desc()).limit(5).all()

    return {
        "kpis": {
            "total_emails": total_emails,
            "job_opportunities": job_opps,
            "job_percentage": round((job_opps / total_emails * 100), 1) if total_emails > 0 else 0,
            "auto_replied": auto_replied,
            "avg_confidence": round(float(avg_conf) * 100, 1)
        },
        "category_distribution": category_distribution,
        "reply_status_distribution": reply_status_distribution,
        "confidence_buckets": confidence_buckets,
        "recent_emails": [
            {
                "id": e.id,
                "subject": e.subject,
                "sender": e.sender,
                "category": e.category,
                "confidence": round(e.confidence * 100, 1),
                "is_job": e.is_job_opportunity,
                "auto_reply_status": e.auto_reply_status,
                "timestamp": e.timestamp.strftime("%Y-%m-%d %H:%M")
            } for e in recent_emails
        ]
    }
