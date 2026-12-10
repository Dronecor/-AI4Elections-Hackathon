from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Submission, PollingUnit, FAQ, Announcement
from typing import Optional

router = APIRouter(prefix="/api/public", tags=["public"])

def _public_row(s: Submission, pu: Optional[PollingUnit], db: Session = None):
    flag_count = 0
    verification_status = "verified"
    try:
        from app.models import Flag
        if db is not None:
            flag_count = db.query(Flag).filter(Flag.submission_id == s.id).count()
        # derive badge from verification_report
        vr = s.verification_report or []
        if any(isinstance(c, dict) and c.get("status") == "fail" and c.get("severity") == "error" for c in vr):
            verification_status = "flagged"
        elif any(isinstance(c, dict) and c.get("status") == "fail" for c in vr):
            verification_status = "needs_review"
    except Exception:
        pass
    return {
        "id": s.id, "pu_code": pu.code if pu else None, "pu_name": pu.name if pu else None,
        "state": pu.state if pu else None, "lga": pu.lga if pu else None, "ward": pu.ward if pu else None,
        "lat": s.lat if s.lat else (pu.lat if pu else None),
        "lng": s.lng if s.lng else (pu.lng if pu else None),
        "image_path": s.image_path, "manual_data": s.manual_data, "ai_data": s.ai_data,
        "verification_report": s.verification_report,
        "status": s.status,
        "verification_status": verification_status,
        "flag_count": flag_count,
        "published_at": s.published_at.isoformat() if getattr(s, "published_at", None) else None,
        "created_at": s.created_at.isoformat() if s.created_at else None,
    }

@router.get("/results")
def public_results(
    pu_code: Optional[str] = Query(None),
    election_id: Optional[int] = Query(None),
    state: Optional[str] = Query(None),
    lga: Optional[str] = Query(None),
    q: Optional[str] = Query(None),
    limit: int = Query(200, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(Submission).filter(Submission.status == "published")
    if election_id:
        query = query.filter(Submission.election_id == election_id)
    # optional filters via join to PollingUnit
    if pu_code or state or lga or q:
        query = query.join(PollingUnit, Submission.pu_id == PollingUnit.id)
        if pu_code:
            query = query.filter(PollingUnit.code == pu_code)
        if state:
            query = query.filter(PollingUnit.state == state)
        if lga:
            query = query.filter(PollingUnit.lga == lga)
        if q:
            like = f"%{q}%"
            query = query.filter((PollingUnit.code.ilike(like)) | (PollingUnit.name.ilike(like)) | (PollingUnit.ward.ilike(like)))
    subs = query.order_by(Submission.created_at.desc()).offset(offset).limit(limit).all()
    out = []
    for s in subs:
        pu = db.query(PollingUnit).filter(PollingUnit.id == s.pu_id).first()
        out.append(_public_row(s, pu, db))
    return out

@router.get("/results/{result_id}")
def public_result_detail(result_id: int, db: Session = Depends(get_db)):
    s = db.query(Submission).filter(Submission.id == result_id, Submission.status == "published").first()
    if not s:
        raise HTTPException(404, "Published result not found")
    pu = db.query(PollingUnit).filter(PollingUnit.id == s.pu_id).first()
    row = _public_row(s, pu, db)
    # enrich with PU details and flag details for transparency
    try:
        from app.models import Flag
        flags = db.query(Flag).filter(Flag.submission_id == s.id).all()
        row["flags"] = []
        for f in flags:
            # support both old and new Flag schemas
            cat = getattr(f, "category", getattr(f, "flag_type", None))
            title = getattr(f, "check_name", getattr(f, "title", cat))
            desc = getattr(f, "message", getattr(f, "description", None))
            row["flags"].append({
                "id": f.id,
                "flag_type": cat,
                "category": cat,
                "severity": getattr(f, "severity", None),
                "title": title,
                "description": desc,
                "status": getattr(f, "status", None),
                "resolved": getattr(f, "resolved", False),
            })
    except Exception:
        row["flags"] = []
    row["polling_unit"] = {"code": pu.code, "name": pu.name, "state": pu.state, "lga": pu.lga, "ward": pu.ward, "registered_voters": pu.registered_voters, "lat": pu.lat, "lng": pu.lng} if pu else None
    return row

@router.get("/announcements")
def announcements(db: Session = Depends(get_db)):
    return db.query(Announcement).order_by(Announcement.created_at.desc()).all()

@router.get("/faqs")
def faqs(db: Session = Depends(get_db)):
    return db.query(FAQ).all()
