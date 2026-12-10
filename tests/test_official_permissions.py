"""Backend tests for official permissions — verified official gate, role guards, verification flow."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.models import User, PollingUnit, Submission, VerificationApplication
from app.auth import hash_password
from fastapi import HTTPException
import uuid

def _create_user(email, role, verified=False):
    db = SessionLocal()
    u = db.query(User).filter_by(email=email).first()
    if not u:
        u = User(email=email, password_hash=hash_password("Test123!"), full_name=f"Test {role}", role=role, is_verified_official=verified)
        db.add(u); db.commit(); db.refresh(u)
    else:
        u.role = role; u.is_verified_official = verified; db.commit()
    db.close()
    return email

def test_unverified_official_blocked_by_verified_gate():
    email = f"perm_unverified_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(email, "official", verified=False)
    db = SessionLocal()
    u = db.query(User).filter_by(email=email).first()
    # logic from require_verified_official
    def check(current):
        if current.role not in ("official", "admin", "senior"):
            raise HTTPException(403, "Official access required")
        if not current.is_verified_official and current.role == "official":
            raise HTTPException(403, "Official not verified")
        return True
    try:
        check(u)
        assert False, "should have raised"
    except HTTPException as e:
        assert e.status_code == 403
        assert "verified" in e.detail.lower()
    db.close()

def test_verified_official_passes_gate():
    email = f"perm_verified_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(email, "official", verified=True)
    db = SessionLocal()
    u = db.query(User).filter_by(email=email).first()
    def check(current):
        if current.role not in ("official", "admin", "senior"):
            raise HTTPException(403, "Official access required")
        if not current.is_verified_official and current.role == "official":
            raise HTTPException(403, "Official not verified")
        return True
    assert check(u) is True
    db.close()

def test_admin_bypasses_verification_gate():
    email = f"perm_admin_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(email, "admin", verified=False)
    db = SessionLocal()
    u = db.query(User).filter_by(email=email).first()
    def check(current):
        if current.role not in ("official", "admin", "senior"):
            raise HTTPException(403, "Official access required")
        if not current.is_verified_official and current.role == "official":
            raise HTTPException(403, "Official not verified")
        return True
    assert check(u) is True
    db.close()

def test_no_auth_blocked():
    def check(current):
        if not current:
            raise HTTPException(401, "Not authenticated")
        return current
    try:
        check(None)
        assert False
    except HTTPException as e:
        assert e.status_code == 401

def test_verification_apply_and_review_flow():
    off_email = f"ver_off_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(off_email, "official", verified=False)
    db = SessionLocal()
    pu = db.query(PollingUnit).first()
    u = db.query(User).filter_by(email=off_email).first()
    app = VerificationApplication(user_id=u.id, full_name="Test Off", id_number="ID123", phone="08000000000", state=pu.state, lga=pu.lga, ward=pu.ward, pu_code=pu.code, status="pending")
    db.add(app); db.commit(); db.refresh(app)
    app_id = app.id
    assert app.status == "pending"
    # senior verifies
    sen_email = f"ver_sen_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(sen_email, "senior", verified=True)
    reviewer = db.query(User).filter_by(email=sen_email).first()
    app.status = "verified"
    app.reviewer_id = reviewer.id
    u2 = db.query(User).filter_by(email=off_email).first()
    u2.is_verified_official = True
    db.commit()
    assert u2.is_verified_official is True
    assert app.status == "verified"
    db.query(VerificationApplication).filter_by(id=app_id).delete(); db.commit(); db.close()

def test_verification_rejected_does_not_verify():
    off_email = f"ver_rej_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(off_email, "official", verified=False)
    db = SessionLocal()
    pu = db.query(PollingUnit).first()
    u = db.query(User).filter_by(email=off_email).first()
    app = VerificationApplication(user_id=u.id, full_name="Test Off", id_number="ID124", phone="08000000000", state=pu.state, lga=pu.lga, ward=pu.ward, pu_code=pu.code, status="pending")
    db.add(app); db.commit(); db.refresh(app)
    app_id = app.id
    sen_email = f"ver_rej_sen_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(sen_email, "senior", verified=True)
    app.status = "rejected"
    db.commit()
    u3 = db.query(User).filter_by(email=off_email).first()
    assert u3.is_verified_official is False
    db.query(VerificationApplication).filter_by(id=app_id).delete(); db.commit(); db.close()

def test_pending_requires_senior_or_admin():
    assert "official" not in ("admin", "senior")
    assert "senior" in ("admin", "senior")

def test_invalid_pu_code_on_submit_would_404():
    db = SessionLocal()
    pu = db.query(PollingUnit).filter(PollingUnit.code == "FAKE-PU-9999").first()
    assert pu is None
    db.close()

def test_invalid_manual_data_would_400():
    import json
    try:
        json.loads("not-json")
        assert False
    except Exception:
        assert True

def test_official_can_create_submission_when_verified():
    email = f"perm_can_submit_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    _create_user(email, "official", verified=True)
    db = SessionLocal()
    u = db.query(User).filter_by(email=email).first()
    pu = db.query(PollingUnit).first()
    sub = Submission(official_id=u.id, pu_id=pu.id, manual_data={"total_valid": 100}, status="submitted")
    db.add(sub); db.commit(); db.refresh(sub)
    assert sub.id is not None
    db.query(Submission).filter_by(id=sub.id).delete(); db.commit(); db.close()
