from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import DBSettings, SettingsSchema

router = APIRouter(prefix="/api/settings", tags=["settings"])

@router.get("", response_model=SettingsSchema)
def get_settings(db: Session = Depends(get_db)):
    settings = db.query(DBSettings).first()
    if not settings:
        settings = DBSettings()
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings

@router.post("", response_model=SettingsSchema)
def update_settings(payload: SettingsSchema, db: Session = Depends(get_db)):
    settings = db.query(DBSettings).first()
    if not settings:
        settings = DBSettings()
        db.add(settings)

    for field, val in payload.model_dump().items():
        if hasattr(settings, field):
            setattr(settings, field, val)

    db.commit()
    db.refresh(settings)
    return settings
