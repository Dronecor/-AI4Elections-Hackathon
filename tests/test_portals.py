import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.models import User, PollingUnit, VerificationApplication, Submission

def test_roles_seed():
    db = SessionLocal()
    assert db.query(User).filter_by(email="admin@resulttrail.ng").first().role == "admin"
    assert db.query(User).filter_by(email="senior@resulttrail.ng").first().role == "senior"
    db.close()

def test_polling_units_seeded():
    db = SessionLocal()
    assert db.query(PollingUnit).count() >= 100
    db.close()

def test_verification_flow():
    from app.auth import hash_password
    db = SessionLocal()
    email = "flowtest@resulttrail.ng"
    u = db.query(User).filter_by(email=email).first()
    if not u:
        u = User(email=email, password_hash=hash_password("Test123!"), full_name="Flow Test", role="official")
        db.add(u); db.commit(); db.refresh(u)
    # create application
    app = VerificationApplication(user_id=u.id, full_name="Flow Test", id_number="ID999", phone="08000000000", state="Lagos", lga="Ikeja", ward="Ward 1", pu_code="SIM-00001", status="pending")
    db.add(app); db.commit(); db.refresh(app)
    assert app.status == "pending"
    # approve
    app.status = "verified"
    u.is_verified_official = True
    db.commit()
    assert u.is_verified_official is True
    # cleanup
    db.delete(app); db.commit()
    db.close()

def test_submission_lifecycle():
    from app.auth import hash_password
    db = SessionLocal()
    # use verified official
    official = db.query(User).filter_by(email="testofficial@resulttrail.ng").first()
    if not official:
        official = User(email="testofficial@resulttrail.ng", password_hash=hash_password("Test123!"), full_name="Test", role="official", is_verified_official=True)
        db.add(official); db.commit(); db.refresh(official)
    else:
        official.is_verified_official = True; db.commit()
    pu = db.query(PollingUnit).first()
    sub = Submission(official_id=official.id, pu_id=pu.id, manual_data={"parties": {"APC": 10}}, status="submitted")
    db.add(sub); db.commit(); db.refresh(sub)
    assert sub.status == "submitted"
    sub.status = "flagged"; db.commit()
    assert sub.status == "flagged"
    sub.status = "approved"; db.commit()
    sub.status = "published"; db.commit()
    assert sub.status == "published"
    db.delete(sub); db.commit()
    db.close()
