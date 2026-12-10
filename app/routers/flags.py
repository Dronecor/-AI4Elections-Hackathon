from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.db import get_db
from app.models import Flag, Submission, PollingUnit, AuditLog, User
from app.auth import require_roles
from typing import Optional
from datetime import datetime, timezone

router = APIRouter(prefix="/api/admin/flags", tags=["flags"])

def _enrich_flag(db, flag):
    sub = db.query(Submission).filter(Submission.id == flag.submission_id).first()
    pu = None
    if sub:
        pu = db.query(PollingUnit).filter(PollingUnit.id == sub.pu_id).first()
    detail = flag.detail or {}
    # Extract enriched fields from detail stash
    title = detail.get("_title") or (flag.message.split(":")[0] if flag.message else flag.category)
    description = detail.get("_description") or flag.message or ""
    field = detail.get("_field") or flag.check_name
    expected_value = detail.get("_expected") or flag.expected
    actual_value = detail.get("_actual") or flag.actual
    confidence = detail.get("_confidence")
    evidence = {k: v for k, v in detail.items() if not k.startswith("_")}
    # fallback: if detail was simple evidence dict without stash
    if not evidence and detail:
        evidence = detail
    return {
        "id": flag.id,
        "submission_id": flag.submission_id,
        "flag_type": flag.category,
        "category": flag.category,
        "severity": flag.severity,
        "title": title,
        "description": description,
        "evidence": evidence,
        "field": field,
        "expected_value": expected_value,
        "actual_value": actual_value,
        "confidence": confidence,
        "status": flag.status,
        "assigned_reviewer_id": flag.assigned_to,
        "assigned_to": flag.assigned_to,
        "created_at": flag.created_at.isoformat() if flag.created_at else None,
        "resolved_at": flag.resolved_at.isoformat() if flag.resolved_at else None,
        "resolved_by": flag.resolved_by,
        "resolution_note": flag.resolution_note,
        "pu_code": pu.code if pu else None,
        "pu_name": pu.name if pu else None,
        "state": pu.state if pu else None,
        "lga": pu.lga if pu else None,
        "submission_status": sub.status if sub else None,
    }

@router.get("")
def list_flags(
    flag_type: Optional[str] = None,
    severity: Optional[str] = None,
    status: Optional[str] = None,
    state: Optional[str] = None,
    lga: Optional[str] = None,
    pu_code: Optional[str] = None,
    q: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
    limit: int = Query(200, le=500),
    current: User = Depends(require_roles("admin", "senior")),
    db: Session = Depends(get_db),
):
    query = db.query(Flag).join(Submission, Flag.submission_id == Submission.id).join(PollingUnit, Submission.pu_id == PollingUnit.id, isouter=True)
    if flag_type:
        query = query.filter(Flag.category == flag_type)
    if severity:
        query = query.filter(Flag.severity == severity)
    if status:
        query = query.filter(Flag.status == status)
    if state:
        query = query.filter(PollingUnit.state == state)
    if lga:
        query = query.filter(PollingUnit.lga == lga)
    if pu_code:
        query = query.filter(PollingUnit.code == pu_code)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(Flag.message.ilike(like), Flag.category.ilike(like), Flag.check_name.ilike(like), PollingUnit.code.ilike(like)))
    if date_from:
        try:
            dt = datetime.fromisoformat(date_from.replace("Z", "+00:00"))
            query = query.filter(Flag.created_at >= dt)
        except:
            pass
    if date_to:
        try:
            dt = datetime.fromisoformat(date_to.replace("Z", "+00:00"))
            query = query.filter(Flag.created_at <= dt)
        except:
            pass
    flags = query.order_by(Flag.created_at.desc()).limit(limit).all()
    return [_enrich_flag(db, f) for f in flags]

@router.get("/stats")
def flag_stats(current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    total = db.query(Flag).count()
    open_c = db.query(Flag).filter(Flag.status == "open").count()
    under = db.query(Flag).filter(Flag.status.in_(["under_review", "investigating"])).count()
    resolved = db.query(Flag).filter(Flag.status == "resolved").count()
    dismissed = db.query(Flag).filter(Flag.status == "dismissed").count()
    critical = db.query(Flag).filter(Flag.severity == "critical").count()
    high = db.query(Flag).filter(Flag.severity == "high").count()
    # also include error/high/critical grouped
    error = db.query(Flag).filter(Flag.severity == "error").count()
    return {"total": total, "open": open_c, "under_review": under, "investigating": under, "resolved": resolved, "dismissed": dismissed, "critical": critical, "high": high, "error": error}

@router.get("/{flag_id}")
def get_flag(flag_id: int, current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    flag = db.query(Flag).filter(Flag.id == flag_id).first()
    if not flag:
        raise HTTPException(404, "Flag not found")
    data = _enrich_flag(db, flag)
    # full context
    sub = db.query(Submission).filter(Submission.id == flag.submission_id).first()
    if sub:
        pu = db.query(PollingUnit).filter(PollingUnit.id == sub.pu_id).first()
        official = db.query(User).filter(User.id == sub.official_id).first()
        other_flags = db.query(Flag).filter(Flag.submission_id == sub.id).all()
        # audit history - query both AuditLog and AuditRecord style, but our AuditLog now has target_type/target_id
        audits = db.query(AuditLog).filter(AuditLog.target_type == "flag", AuditLog.target_id == str(flag.id)).order_by(AuditLog.created_at.desc()).all()
        # fallback: also search by target=text
        if not audits:
            audits = db.query(AuditLog).filter(AuditLog.target == f"flag:{flag.id}").order_by(AuditLog.created_at.desc()).all()
        data["submission"] = {
            "id": sub.id,
            "status": sub.status,
            "manual_data": sub.manual_data,
            "ai_data": sub.ai_data,
            "verification_report": sub.verification_report,
            "image_path": sub.image_path,
            "lat": sub.lat, "lng": sub.lng, "accuracy": sub.accuracy,
            "created_at": sub.created_at.isoformat() if sub.created_at else None,
            "pu": {"code": pu.code, "name": pu.name, "state": pu.state, "lga": pu.lga, "ward": pu.ward, "lat": pu.lat, "lng": pu.lng} if pu else None,
            "official": {"id": official.id, "email": official.email, "full_name": official.full_name, "role": official.role, "is_verified": official.is_verified_official} if official else None,
        }
        data["other_flags"] = [_enrich_flag(db, f) for f in other_flags]
        data["audit_history"] = [{"id": a.id, "user_id": a.user_id, "action": a.action, "detail": a.detail, "target": a.target, "created_at": a.created_at.isoformat() if a.created_at else None} for a in audits]
    return data

def _audit_flag(db, user_id, flag, prev, new, action, reason=None):
    detail = reason or f"{prev} -> {new}"
    db.add(AuditLog(user_id=user_id, action=action, target=f"flag:{flag.id}", target_id=str(flag.id), target_type="flag", detail=detail))

@router.post("/{flag_id}/review")
def review_flag(flag_id: int, reason: str = None, assign_to: int = None, current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    flag = db.query(Flag).filter(Flag.id == flag_id).first()
    if not flag:
        raise HTTPException(404, "Flag not found")
    prev = flag.status
    flag.status = "under_review"
    if assign_to:
        flag.assigned_to = assign_to
    else:
        if not flag.assigned_to:
            flag.assigned_to = current.id
    db.flush()
    _audit_flag(db, current.id, flag, prev, flag.status, "flag_under_review", reason)
    db.commit()
    db.refresh(flag)
    return _enrich_flag(db, flag)

@router.post("/{flag_id}/resolve")
def resolve_flag(flag_id: int, reason: str = None, current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    flag = db.query(Flag).filter(Flag.id == flag_id).first()
    if not flag:
        raise HTTPException(404, "Flag not found")
    prev = flag.status
    flag.status = "resolved"
    flag.resolved = True
    flag.resolved_at = datetime.now(timezone.utc)
    flag.resolved_by = current.id
    flag.resolution_note = reason
    _audit_flag(db, current.id, flag, prev, flag.status, "flag_resolved", reason)
    db.commit()
    db.refresh(flag)
    return _enrich_flag(db, flag)

@router.post("/{flag_id}/dismiss")
def dismiss_flag(flag_id: int, reason: str = None, current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    if not reason:
        raise HTTPException(400, "Dismissal requires a reason")
    flag = db.query(Flag).filter(Flag.id == flag_id).first()
    if not flag:
        raise HTTPException(404, "Flag not found")
    prev = flag.status
    flag.status = "dismissed"
    flag.resolved = True
    flag.resolved_at = datetime.now(timezone.utc)
    flag.resolved_by = current.id
    flag.resolution_note = reason
    _audit_flag(db, current.id, flag, prev, flag.status, "flag_dismissed", reason)
    db.commit()
    db.refresh(flag)
    return _enrich_flag(db, flag)
