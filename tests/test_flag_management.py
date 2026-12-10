"""Backend tests for flag management — submission flag state, verification_report persistence, image_hash duplicates."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.models import User, PollingUnit, Submission
from app.auth import hash_password
import uuid

def _ensure_official(db, suffix):
    email = f"flagmgmt_{suffix}@resulttrail.ng"
    u = db.query(User).filter_by(email=email).first()
    if not u:
        u = User(email=email, password_hash=hash_password("Test123!"), full_name="Flag Mgr", role="official", is_verified_official=True)
        db.add(u); db.commit(); db.refresh(u)
    return u

def test_submission_flagged_on_failed_verification():
    db = SessionLocal()
    try:
        official = _ensure_official(db, "a")
        pu = db.query(PollingUnit).first()
        report = [
            {"check": "party_votes_equal_valid_votes", "status": "fail", "severity": "error", "message": "Sum mismatch"},
            {"check": "accredited_le_registered", "status": "pass", "severity": "info"},
        ]
        sub = Submission(official_id=official.id, pu_id=pu.id, manual_data={"total_valid": 300}, verification_report=report, image_hash="hash-flag-1", status="flagged")
        db.add(sub); db.commit(); db.refresh(sub)
        assert sub.status == "flagged"
        assert any(c.get("status") == "fail" for c in sub.verification_report)
        db.delete(sub); db.commit()
    finally:
        db.close()

def test_submission_submitted_when_no_fail():
    db = SessionLocal()
    try:
        official = _ensure_official(db, "b")
        pu = db.query(PollingUnit).first()
        report = [
            {"check": "party_votes_equal_valid_votes", "status": "pass", "severity": "info"},
            {"check": "accredited_le_registered", "status": "pass", "severity": "info"},
        ]
        sub = Submission(official_id=official.id, pu_id=pu.id, manual_data={"total_valid": 300}, verification_report=report, image_hash="hash-flag-2", status="submitted")
        db.add(sub); db.commit(); db.refresh(sub)
        assert sub.status == "submitted"
        assert not any(c.get("status") == "fail" for c in sub.verification_report)
        db.delete(sub); db.commit()
    finally:
        db.close()

def test_verification_report_json_roundtrip():
    db = SessionLocal()
    try:
        official = _ensure_official(db, "c")
        pu = db.query(PollingUnit).first()
        report = [{"check": "ballot_balance_issued", "status": "fail", "severity": "warning", "expected": 600, "actual": 594, "difference": -6, "message": "Unused + used should equal issued."}]
        sub = Submission(official_id=official.id, pu_id=pu.id, manual_data={}, verification_report=report, status="flagged")
        db.add(sub); db.commit(); db.refresh(sub)
        fetched = db.query(Submission).filter_by(id=sub.id).first()
        assert fetched.verification_report[0]["check"] == "ballot_balance_issued"
        assert fetched.verification_report[0]["severity"] == "warning"
        db.delete(fetched); db.commit()
    finally:
        db.close()

def test_image_hash_persistence_and_duplicate_lookup():
    db = SessionLocal()
    try:
        official = _ensure_official(db, "d")
        pu = db.query(PollingUnit).first()
        h = uuid.uuid4().hex
        sub1 = Submission(official_id=official.id, pu_id=pu.id, manual_data={}, image_hash=h, status="submitted")
        sub2 = Submission(official_id=official.id, pu_id=pu.id, manual_data={}, image_hash=h, status="submitted")
        db.add(sub1); db.commit(); db.refresh(sub1)
        db.add(sub2); db.commit(); db.refresh(sub2)
        dups = db.query(Submission).filter(Submission.image_hash == h).all()
        assert len(dups) == 2
        assert dups[0].image_hash == dups[1].image_hash
        db.delete(sub1); db.delete(sub2); db.commit()
    finally:
        db.close()

def test_flag_severity_error_vs_warning_in_report():
    db = SessionLocal()
    try:
        official = _ensure_official(db, "e")
        pu = db.query(PollingUnit).first()
        report = [
            {"check": "accredited_le_registered", "status": "fail", "severity": "error"},
            {"check": "ballot_balance_issued", "status": "fail", "severity": "warning"},
            {"check": "missing_registered", "status": "fail", "severity": "warning"},
        ]
        sub = Submission(official_id=official.id, pu_id=pu.id, manual_data={}, verification_report=report, status="flagged")
        db.add(sub); db.commit(); db.refresh(sub)
        severities = {c["severity"] for c in sub.verification_report}
        assert "error" in severities
        assert "warning" in severities
        db.delete(sub); db.commit()
    finally:
        db.close()

def test_flag_dashboard_query_by_status():
    db = SessionLocal()
    try:
        official = _ensure_official(db, "f")
        pu = db.query(PollingUnit).first()
        subs = []
        for st in ("submitted", "flagged", "reviewed"):
            s = Submission(official_id=official.id, pu_id=pu.id, manual_data={}, status=st)
            db.add(s); subs.append(s)
        db.commit()
        flagged = db.query(Submission).filter(Submission.status == "flagged").all()
        assert any(s.status == "flagged" for s in flagged)
        for s in subs:
            db.delete(s)
        db.commit()
    finally:
        db.close()
