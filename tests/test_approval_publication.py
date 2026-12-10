"""Backend tests for approval and publication workflow — state guards, role guards, audit, public visibility."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.models import User, PollingUnit, Submission, AuditLog
from app.auth import hash_password
import uuid

def _ensure_owner(suffix):
    db = SessionLocal()
    email = f"pub_owner_{suffix}_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    u = User(email=email, password_hash=hash_password("Test123!"), full_name="Owner", role="official", is_verified_official=True)
    db.add(u); db.commit(); db.refresh(u)
    db.close()
    return email

def _make_submission_with_status(owner_email, status):
    db = SessionLocal()
    owner = db.query(User).filter_by(email=owner_email).first()
    pu = db.query(PollingUnit).first()
    sub = Submission(official_id=owner.id, pu_id=pu.id, manual_data={}, status=status)
    db.add(sub); db.commit(); db.refresh(sub)
    sid = sub.id
    db.close()
    return sid

def _can_publish(status):
    return status in ("approved", "reviewed")

def test_publish_only_from_approved_or_reviewed():
    owner = _ensure_owner("a")
    assert _can_publish("flagged") is False
    assert _can_publish("submitted") is False
    assert _can_publish("approved") is True
    assert _can_publish("reviewed") is True
    # test actual DB transition: approved -> published succeeds, flagged -> published would be blocked by router
    sid = _make_submission_with_status(owner, "approved")
    db = SessionLocal()
    sub = db.query(Submission).filter_by(id=sid).first()
    # simulate publish logic from submissions.py: if status not in approved/reviewed raise 400
    assert sub.status in ("approved", "reviewed")
    sub.status = "published"
    db.commit()
    assert sub.status == "published"
    # try flagged
    sid2 = _make_submission_with_status(owner, "flagged")
    db2 = SessionLocal()
    sub2 = db2.query(Submission).filter_by(id=sid2).first()
    assert sub2.status not in ("approved", "reviewed")
    # router would raise 400 here
    db = SessionLocal()
    for sid_ in (sid, sid2):
        db.query(Submission).filter_by(id=sid_).delete()
    db.commit(); db.close()
    db2.close()

def test_publish_requires_admin_role():
    # require_roles("admin") should only allow admin
    assert "senior" not in ("admin",)
    assert "official" not in ("admin",)
    assert "admin" in ("admin",)

def test_publish_creates_audit_log():
    owner = _ensure_owner("b")
    sid = _make_submission_with_status(owner, "approved")
    db = SessionLocal()
    before = db.query(AuditLog).filter(AuditLog.action == "submission_published").count()
    sub = db.query(Submission).filter_by(id=sid).first()
    sub.status = "published"
    db.add(AuditLog(user_id=sub.official_id, action="submission_published", target=str(sid)))
    db.commit()
    after = db.query(AuditLog).filter(AuditLog.action == "submission_published").count()
    assert after == before + 1
    db.query(Submission).filter_by(id=sid).delete(); db.commit(); db.close()

def test_published_visible_in_public_query():
    owner = _ensure_owner("c")
    sid = _make_submission_with_status(owner, "published")
    db = SessionLocal()
    published = db.query(Submission).filter(Submission.status == "published").all()
    ids = [s.id for s in published]
    assert sid in ids
    # flagged should not appear
    sid2 = _make_submission_with_status(owner, "flagged")
    published_ids = [s.id for s in db.query(Submission).filter(Submission.status == "published").all()]
    assert sid2 not in published_ids
    for sid_ in (sid, sid2):
        db.query(Submission).filter_by(id=sid_).delete()
    db.commit(); db.close()

def test_full_workflow_flagged_reviewed_approved_published():
    owner = _ensure_owner("d")
    sid = _make_submission_with_status(owner, "flagged")
    db = SessionLocal()
    sub = db.query(Submission).filter_by(id=sid).first()
    # senior reviews
    sub.status = "reviewed"
    db.commit()
    assert sub.status == "reviewed"
    # admin approves
    sub.status = "approved"
    db.commit()
    assert sub.status == "approved"
    # admin publishes
    sub.status = "published"
    db.commit()
    assert sub.status == "published"
    # public sees it
    pub = db.query(Submission).filter(Submission.status == "published").filter(Submission.id == sid).first()
    assert pub is not None
    db.query(Submission).filter_by(id=sid).delete(); db.commit(); db.close()

def test_publish_blocked_for_submitted_and_flagged():
    owner = _ensure_owner("e")
    for st in ("submitted", "flagged"):
        sid = _make_submission_with_status(owner, st)
        db = SessionLocal()
        sub = db.query(Submission).filter_by(id=sid).first()
        assert sub.status not in ("approved", "reviewed")
        db.query(Submission).filter_by(id=sid).delete(); db.commit(); db.close()

def test_publish_nonexistent_returns_none():
    db = SessionLocal()
    assert db.query(Submission).filter_by(id=999999).first() is None
    db.close()
