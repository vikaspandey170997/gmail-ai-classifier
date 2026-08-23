import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from app.database import SessionLocal, Base, engine
from app.models import DBEmail

def purge_mock():
    db = SessionLocal()
    # Delete synthetic mock seed emails starting with 'mock_'
    mock_items = db.query(DBEmail).filter(DBEmail.message_id.like("mock_%")).all()
    count = len(mock_items)
    for m in mock_items:
        db.delete(m)
    db.commit()
    print(f"[SUCCESS] Purged {count} synthetic mock demo emails from database!")
    
    remaining = db.query(DBEmail).count()
    print(f"[STATUS] {remaining} real Gmail emails remain in SQLite database.")
    db.close()

if __name__ == "__main__":
    purge_mock()
