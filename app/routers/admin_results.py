from fastapi import APIRouter, Depends, HTTPException, Query, Form
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.db import get_db
from app.models import Submission, PollingUnit, User, Flag, ReviewRecord, AuditLog, PublicationRecord, Election
from app.auth import require_roles, get_current_user
from typing import Optional
from datetime import datetime, timezone
import json

router = APIRouter(prefix="/api/admin/results", tags=["admin-results"])

@router.post("/seed-demo")
def seed_demo_endpoint(current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    try:
        from app.seed_demo import seed_demo
        seed_demo(db)
        return {"ok": True, "message": "Demo data seeded — RT-001..RT-008"}
    except Exception as e:
        raise HTTPException(500, f"Seed failed: {e}")

def _submission_to_dict(db, sub: Submission):
    pu = db.query(PollingUnit).filter(PollingUnit.id == sub.pu_id).first()
    official = db.query(User).filter(User.id == sub.official_id).first()
    flag_count = db.query(Flag).filter(Flag.submission_id == sub.id).count()
    election = db.query(Election).filter(Election.id == sub.election_id).first() if sub.election_id else None
    return {
        "id": sub.id,
        "status": sub.status,
        "pu_id": sub.pu_id,
        "pu_code": pu.code if pu else None,
        "pu_name": pu.name if pu else None,
        "state": pu.state if pu else None,
        "lga": pu.lga if pu else None,
        "ward": pu.ward if pu else None,
        "official_id": sub.official_id,
        "official_email": official.email if official else None,
        "official_name": official.full_name if official else None,
        "election_id": sub.election_id,
        "election_name": election.name if election else None,
        "election_date": election.date if election else None,
        "created_at": sub.created_at.isoformat() if sub.created_at else None,
        "updated_at": sub.updated_at.isoformat() if sub.updated_at else None,
        "flag_count": flag_count,
        "image_path": sub.image_path,
        "approved_by": sub.approved_by,
        "approved_at": sub.approved_at.isoformat() if sub.approved_at else None,
        "published_by": sub.published_by,
        "published_at": sub.published_at.isoformat() if sub.published_at else None,
        "lat": sub.lat, "lng": sub.lng, "accuracy": sub.accuracy
    }

@router.get("")
def list_results(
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
    query = db.query(Submission).join(PollingUnit, Submission.pu_id == PollingUnit.id, isouter=True)
    if status:
        query = query.filter(Submission.status == status)
    if state:
        query = query.filter(PollingUnit.state == state)
    if lga:
        query = query.filter(PollingUnit.lga == lga)
    if pu_code:
        query = query.filter(PollingUnit.code == pu_code)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(PollingUnit.code.ilike(like), PollingUnit.name.ilike(like), PollingUnit.ward.ilike(like)))
    if date_from:
        try:
            dt = datetime.fromisoformat(date_from.replace("Z", "+00:00"))
            query = query.filter(Submission.created_at >= dt)
        except: pass
    if date_to:
        try:
            dt = datetime.fromisoformat(date_to.replace("Z", "+00:00"))
            query = query.filter(Submission.created_at <= dt)
        except: pass
    subs = query.order_by(Submission.created_at.desc()).limit(limit).all()
    return [_submission_to_dict(db, s) for s in subs]

@router.get("/stats")
def results_stats(current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    from sqlalchemy import func
    statuses = ["submitted","processing","pending_review","flagged","ready_for_verification","reviewed","approved","published","rejected","returned_for_correction"]
    out = {}
    for st in statuses:
        out[st] = db.query(Submission).filter(Submission.status == st).count()
    # group counts: pending review etc as required by spec
    grouped = {
        "pending_review": out.get("pending_review",0) + out.get("submitted",0) + out.get("processing",0),
        "flagged": out.get("flagged",0),
        "ready_for_verification": out.get("ready_for_verification",0) + out.get("reviewed",0),
        "approved": out.get("approved",0),
        "published": out.get("published",0),
        "rejected": out.get("rejected",0),
        "total": sum(out.values())
    }
    grouped.update(out)
    return grouped

def _compare_manual_ai(manual, ai_data):
    """Produce side-by-side table rows: party, manual, ai, confidence, status"""
    rows = []
    manual_parties = {}
    if manual:
        parties = manual.get("parties") or manual.get("party_results") or {}
        if isinstance(parties, dict):
            for k,v in parties.items():
                try:
                    manual_parties[str(k).upper()] = int(v) if v is not None and str(v)!="" else None
                except: manual_parties[str(k).upper()] = v
        elif isinstance(parties, list):
            for p in parties:
                if isinstance(p, dict):
                    name = str(p.get("party") or p.get("name") or "").upper()
                    if name:
                        try: manual_parties[name] = int(p.get("votes") or p.get("value"))
                        except: manual_parties[name]= p.get("votes")
    ai_parties = {}
    if isinstance(ai_data, dict):
        pr = ai_data.get("party_results") or []
        for r in pr:
            if isinstance(r, dict):
                name = str(r.get("party_name_normalised") or r.get("party_name_raw") or r.get("party") or "").upper()
                if name:
                    ai_parties[name] = {
                        "votes": r.get("votes"),
                        "vote_confidence": r.get("vote_confidence"),
                        "party_confidence": r.get("party_confidence")
                    }
    all_parties = sorted(set(list(manual_parties.keys()) + list(ai_parties.keys())))
    for party in all_parties:
        m = manual_parties.get(party)
        a = ai_parties.get(party, {})
        a_votes = a.get("votes")
        a_party_conf = a.get("party_confidence")
        a_vote_conf = a.get("vote_confidence")
        if m is None and a_votes is not None:
            status = "missing_manual"
        elif m is not None and a_votes is None:
            status = "missing_ai"
        elif m is not None and a_votes is not None and str(m) != str(a_votes):
            status = "mismatch"
        elif m is not None and a_votes is not None and str(m) == str(a_votes):
            status = "match"
        else:
            status = "unknown"
        rows.append({
            "party": party,
            "manual": m,
            "ai": a_votes,
            "party_confidence": a_party_conf,
            "vote_confidence": a_vote_conf,
            "status": status
        })
    return rows

@router.get("/{sid}")
def get_result_detail(sid: int, current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    pu = db.query(PollingUnit).filter(PollingUnit.id == sub.pu_id).first()
    official = db.query(User).filter(User.id == sub.official_id).first()
    election = db.query(Election).filter(Election.id == sub.election_id).first() if sub.election_id else None
    flags = db.query(Flag).filter(Flag.submission_id == sub.id).order_by(Flag.created_at.desc()).all()
    reviews = db.query(ReviewRecord).filter(ReviewRecord.submission_id == sub.id).order_by(ReviewRecord.created_at.desc()).all()
    pubs = db.query(PublicationRecord).filter(PublicationRecord.submission_id == sub.id).order_by(PublicationRecord.published_at.desc()).all()
    audits = db.query(AuditLog).filter(or_(AuditLog.entity_id == str(sub.id), AuditLog.target == str(sub.id))).order_by(AuditLog.created_at.desc()).limit(50).all()

    manual = sub.manual_data or {}
    ai_data = sub.ai_data or {}
    comparison = _compare_manual_ai(manual, ai_data)

    # Verification checks normalized
    checks = sub.verification_report or []
    # ensure list
    if isinstance(checks, dict):
        checks = [checks]

    return {
        "submission": {
            "id": sub.id,
            "status": sub.status,
            "created_at": sub.created_at.isoformat() if sub.created_at else None,
            "updated_at": sub.updated_at.isoformat() if sub.updated_at else None,
            "approved_by": sub.approved_by,
            "approved_at": sub.approved_at.isoformat() if sub.approved_at else None,
            "published_by": sub.published_by,
            "published_at": sub.published_at.isoformat() if sub.published_at else None,
            "approval_note": sub.approval_note,
            "publication_note": sub.publication_note,
            "review_note": sub.review_note,
            "image_path": sub.image_path,
            "image_hash": sub.image_hash,
            "lat": sub.lat, "lng": sub.lng, "accuracy": sub.accuracy,
            "manual_data": manual,
            "ai_data": ai_data,
            "verification_report": checks,
            "comparison": comparison,
            "election": {"id": election.id, "name": election.name, "date": election.date} if election else None,
            "polling_unit": {"id": pu.id, "code": pu.code, "name": pu.name, "state": pu.state, "lga": pu.lga, "ward": pu.ward, "lat": pu.lat, "lng": pu.lng, "registered_voters": pu.registered_voters} if pu else None,
            "official": {"id": official.id, "email": official.email, "full_name": official.full_name, "role": official.role, "is_verified": official.is_verified_official, "phone": official.phone} if official else None,
        },
        "flags": [
            {"id": f.id, "flag_type": getattr(f, "category", None), "category": getattr(f, "category", None), "severity": getattr(f, "severity", None), "title": getattr(f, "check_name", None) or getattr(f, "category", None), "description": getattr(f, "message", None), "evidence": getattr(f, "detail", None), "field": getattr(f, "check_name", None), "expected_value": getattr(f, "expected", None), "actual_value": getattr(f, "actual", None), "confidence": None, "status": getattr(f, "status", None), "created_at": f.created_at.isoformat() if f.created_at else None, "resolved_at": getattr(f, "resolved_at", None).isoformat() if getattr(f, "resolved_at", None) else None, "resolution_note": getattr(f, "resolution_note", None)}
            for f in flags
        ],
        "reviews": [
            {"id": r.id, "reviewer_id": r.reviewer_id, "decision": getattr(r, "action", None), "comment": getattr(r, "reason", None), "previous_status": getattr(r, "previous_status", None), "new_status": getattr(r, "new_status", None), "created_at": r.created_at.isoformat() if r.created_at else None}
            for r in reviews
        ],
        "publications": [
            {"id": p.id, "published_by": getattr(p, "publisher_id", None), "published_at": getattr(p, "created_at", None).isoformat() if getattr(p, "created_at", None) else None, "publication_status": getattr(p, "action", None), "publication_note": getattr(p, "detail", None)}
            for p in pubs
        ],
        "audit": [
            {"id": a.id, "user_id": a.user_id, "action": a.action, "previous_value": a.previous_value, "new_value": a.new_value, "reason": a.reason, "created_at": a.created_at.isoformat() if a.created_at else None}
            for a in audits
        ]
    }

@router.post("/{sid}/review")
def add_review(sid: int, comment: str = Form(None), decision: str = Form("reviewed"), current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    if decision not in ("reviewed", "ready_for_verification", "returned_for_correction"):
        decision = "reviewed"
    prev = sub.status
    new_status = "reviewed" if decision in ("reviewed", "ready_for_verification") else "returned_for_correction"
    sub.status = new_status
    sub.review_note = comment
    rec = ReviewRecord(submission_id=sid, reviewer_id=current.id, action=decision, reason=comment, previous_status=prev, new_status=new_status)
    db.add(rec)
    db.add(AuditLog(user_id=current.id, action=f"submission_{decision}", target=str(sid), target_id=str(sid), target_type="submission", detail=(comment or "") + f" [{prev} -> {new_status}]"))
    db.commit()
    db.refresh(sub)
    return _submission_to_dict(db, sub)

@router.post("/{sid}/approve")
def approve_result(sid: int, note: str = Form(None), current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    if sub.status == "published":
        raise HTTPException(400, "Already published — cannot re-approve")
    if sub.status == "approved":
        raise HTTPException(400, "Already approved")
    if sub.status not in ("reviewed", "flagged", "submitted", "pending_review", "ready_for_verification", "processing"):
        raise HTTPException(400, f"Cannot approve from status {sub.status}")
    prev = sub.status
    sub.status = "approved"
    sub.approved_by = current.id
    sub.approved_at = datetime.now(timezone.utc)
    sub.approval_note = note
    rec = ReviewRecord(submission_id=sid, reviewer_id=current.id, action="approved", reason=note, previous_status=prev, new_status="approved")
    db.add(rec)
    db.add(AuditLog(user_id=current.id, action="submission_approved", target=str(sid), target_id=str(sid), target_type="submission", detail=(note or "") + f" [{prev} -> approved]"))
    db.commit()
    db.refresh(sub)
    return _submission_to_dict(db, sub)

@router.post("/{sid}/reject")
def reject_result(sid: int, note: str = Form(None), current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    if sub.status == "published":
        raise HTTPException(400, "Cannot reject a published result — unpublish first")
    prev = sub.status
    sub.status = "rejected"
    rec = ReviewRecord(submission_id=sid, reviewer_id=current.id, action="rejected", reason=note, previous_status=prev, new_status="rejected")
    db.add(rec)
    db.add(AuditLog(user_id=current.id, action="submission_rejected", target=str(sid), target_id=str(sid), target_type="submission", detail=(note or "") + f" [{prev} -> rejected]"))
    db.commit()
    db.refresh(sub)
    return _submission_to_dict(db, sub)

@router.post("/{sid}/publish")
def publish_result(sid: int, note: str = Form(None), current: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    if sub.status != "approved":
        raise HTTPException(400, "Only approved submissions can be published. Current status: " + sub.status)
    if sub.published_at and sub.status == "published":
        raise HTTPException(400, "Already published")
    prev = sub.status
    sub.status = "published"
    sub.published_by = current.id
    sub.published_at = datetime.now(timezone.utc)
    sub.publication_note = note
    pub = PublicationRecord(submission_id=sid, publisher_id=current.id, action="published", detail=note)
    db.add(pub)
    db.add(AuditLog(user_id=current.id, action="submission_published", target=str(sid), target_id=str(sid), target_type="submission", detail=(note or "") + f" [{prev} -> published]"))
    db.commit()
    db.refresh(sub)
    return _submission_to_dict(db, sub)

@router.post("/{sid}/unpublish")
def unpublish_result(sid: int, note: str = Form(None), current: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    if sub.status != "published":
        raise HTTPException(400, "Only published submissions can be unpublished")
    prev = sub.status
    sub.status = "approved"
    pub = PublicationRecord(submission_id=sid, publisher_id=current.id, action="unpublished", detail=note)
    db.add(pub)
    db.add(AuditLog(user_id=current.id, action="submission_unpublished", target=str(sid), target_id=str(sid), target_type="submission", detail=(note or "") + f" [{prev} -> approved]"))
    db.commit()
    db.refresh(sub)
    return _submission_to_dict(db, sub)
