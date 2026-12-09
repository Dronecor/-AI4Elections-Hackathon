from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Submission, PollingUnit, FAQ, Announcement

router = APIRouter(prefix="/api/public", tags=["public"])

@router.get("/results")
def public_results(db: Session = Depends(get_db)):
    subs = db.query(Submission).filter(Submission.status == "published").order_by(Submission.created_at.desc()).limit(200).all()
    out = []
    for s in subs:
        pu = db.query(PollingUnit).filter(PollingUnit.id == s.pu_id).first()
        out.append({
            "id": s.id, "pu_code": pu.code if pu else None, "pu_name": pu.name if pu else None,
            "state": pu.state if pu else None, "lga": pu.lga if pu else None,
            "image_path": s.image_path, "manual_data": s.manual_data, "ai_data": s.ai_data,
            "created_at": s.created_at.isoformat() if s.created_at else None,
        })
    return out

@router.get("/announcements")
def announcements(db: Session = Depends(get_db)):
    return db.query(Announcement).order_by(Announcement.created_at.desc()).all()

@router.get("/faqs")
def faqs(db: Session = Depends(get_db)):
    return db.query(FAQ).all()
