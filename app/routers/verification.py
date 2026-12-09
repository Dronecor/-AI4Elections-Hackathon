from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import VerificationApplication, AuditLog
from app.auth import require_user, require_roles, get_current_user
from app.models import User
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/verification", tags=["verification"])

class ApplyIn(BaseModel):
    full_name: str
    id_number: str
    phone: str
    state: str
    lga: str
    ward: str
    pu_code: str
    election_ref: Optional[str] = None

class ReviewIn(BaseModel):
    action: str  # verified, rejected, under_review, suspended
    reason: Optional[str] = None

@router.post("/apply")
def apply(data: ApplyIn, current: User = Depends(require_user), db: Session = Depends(get_db)):
    app = VerificationApplication(user_id=current.id, full_name=data.full_name, id_number=data.id_number, phone=data.phone, state=data.state, lga=data.lga, ward=data.ward, pu_code=data.pu_code, election_ref=data.election_ref, status="pending")
    db.add(app)
    db.add(AuditLog(user_id=current.id, action="verification_apply", target=data.pu_code))
    db.commit(); db.refresh(app)
    return app

@router.get("/mine")
def my_applications(current: User = Depends(require_user), db: Session = Depends(get_db)):
    return db.query(VerificationApplication).filter(VerificationApplication.user_id == current.id).order_by(VerificationApplication.created_at.desc()).all()

@router.get("/pending")
def pending(current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    return db.query(VerificationApplication).filter(VerificationApplication.status.in_(["pending", "under_review"])).order_by(VerificationApplication.created_at.desc()).all()

@router.get("/all")
def all_apps(current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    return db.query(VerificationApplication).order_by(VerificationApplication.created_at.desc()).limit(200).all()

@router.post("/{app_id}/review")
def review(app_id: int, data: ReviewIn, current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    app = db.query(VerificationApplication).filter(VerificationApplication.id == app_id).first()
    if not app:
        raise HTTPException(404, "Not found")
    if data.action not in ("verified", "rejected", "under_review", "suspended"):
        raise HTTPException(400, "Invalid action")
    app.status = data.action
    app.reason = data.reason
    from datetime import datetime, timezone
    app.reviewed_at = datetime.now(timezone.utc)
    app.reviewer_id = current.id
    # update user flag
    user = db.query(User).filter(User.id == app.user_id).first()
    if user:
        user.is_verified_official = (data.action == "verified")
    db.add(AuditLog(user_id=current.id, action=f"verification_{data.action}", target=str(app_id)))
    db.commit(); db.refresh(app)
    return app
