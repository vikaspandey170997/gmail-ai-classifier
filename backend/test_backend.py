import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from app.database import SessionLocal, Base, engine
from app.models import DBEmail, DBSettings
from app.services.google_ai_service import GoogleAIService
from app.services.mock_service import get_synthetic_seed_emails

def run_tests():
    print("[TEST] Running Backend Integration Tests...")
    
    # 1. Initialize DB
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    print("[SUCCESS] Database initialized successfully.")

    # 2. Test Classifier
    ai_service = GoogleAIService(api_key="")
    profile = {
        "candidate_name": "Alex Johnson",
        "candidate_role": "Senior Full Stack Engineer",
        "candidate_skills": "Python, FastAPI, React",
        "candidate_experience_years": "6+ years",
        "candidate_portfolio_url": "https://github.com/alexjohnson-dev",
        "auto_reply_custom_template": "Hi {recruiter_name}, thanks for reaching out for the {job_title} role!"
    }

    test_job_email = "We reviewed your background and would love to schedule a 30-minute interview for the Lead AI Engineer position at Stripe."
    res = ai_service.classify_email("Job Opportunity - Stripe", test_job_email, "sarah@stripe.com", profile)
    
    print("[SUCCESS] Classification Test Result:")
    print(f"   Category: {res['category']}")
    print(f"   Confidence: {res['confidence']}")
    print(f"   Is Job: {res['is_job_opportunity']}")
    assert res['is_job_opportunity'] == True, "Failed to classify job email correctly"

    # 3. Seed Synthetic Inbox
    seeds = get_synthetic_seed_emails()
    print(f"[SUCCESS] Loaded {len(seeds)} synthetic email seeds.")

    for item in seeds:
        existing = db.query(DBEmail).filter(DBEmail.message_id == item["message_id"]).first()
        if not existing:
            classified = ai_service.classify_email(item["subject"], item["body"], item["sender"], profile)
            db_email = DBEmail(
                message_id=item["message_id"],
                subject=item["subject"],
                sender=item["sender"],
                sender_email=item["sender_email"],
                date_str=item["date_str"],
                body=item["body"],
                snippet=item["snippet"],
                category=classified["category"],
                confidence=classified["confidence"],
                reasoning=classified["reasoning"],
                is_job_opportunity=classified["is_job_opportunity"],
                auto_reply_status="Draft Queue (Demo)" if classified["is_job_opportunity"] else "None",
                auto_reply_content=classified["auto_reply_content"]
            )
            db.add(db_email)

    db.commit()

    total_emails = db.query(DBEmail).count()
    job_count = db.query(DBEmail).filter(DBEmail.is_job_opportunity == True).count()
    print("[SUCCESS] Database population complete:")
    print(f"   Total DB Emails: {total_emails}")
    print(f"   Job Opportunities Tagged: {job_count}")

    db.close()
    print("[SUCCESS] All backend tests passed successfully!")

if __name__ == "__main__":
    run_tests()
