"""Repeatable, non-destructive demo seed for RT-001..RT-008.
Idempotent: re-running does not duplicate. Never presented as real results.
Uses existing PollingUnit and Election records, creates synthetic Submissions with flags.
"""
from app.db import SessionLocal, init_db
from app.models import PollingUnit, Election, User, Submission, VerificationApplication, Flag
from app.auth import hash_password
from datetime import datetime, timezone
import hashlib

DEMO_EMAIL = "demo_official@resulttrail.ng"
DEMO_PW = "Demo123!"
ADMIN_EMAIL = "admin@resulttrail.ng"

def _get_or_create_demo_official(db):
    u = db.query(User).filter_by(email=DEMO_EMAIL).first()
    if not u:
        u = User(email=DEMO_EMAIL, password_hash=hash_password(DEMO_PW), full_name="Demo Official (Synthetic)", role="official", is_verified_official=True)
        db.add(u); db.commit(); db.refresh(u)
    else:
        if not u.is_verified_official:
            u.is_verified_official = True; db.commit()
    return u

def _ensure_assignment(db, user, pu_code):
    app = db.query(VerificationApplication).filter_by(user_id=user.id, pu_code=pu_code).first()
    if not app:
        app = VerificationApplication(user_id=user.id, full_name=user.full_name, id_number="DEMO999", phone="08000000000", state="Demo", lga="Demo", ward="Demo", pu_code=pu_code, status="verified")
        app.reviewed_at = datetime.now(timezone.utc)
        db.add(app); db.commit()
    elif app.status != "verified":
        app.status = "verified"; db.commit()
    return app

def _make_ai_parties(parties: dict, confidences: dict = None, override_votes: dict=None):
    """parties dict -> party_results list with confidences"""
    pr = []
    for i, (party, votes) in enumerate(parties.items()):
        v = override_votes.get(party, votes) if override_votes else votes
        conf = confidences.get(party, 0.95) if confidences else 0.95
        party_conf = confidences.get(f"{party}_party", 0.96) if confidences else 0.96
        pr.append({
            "s_n": i+1,
            "party_name_raw": party,
            "party_name_normalised": party,
            "party_confidence": party_conf,
            "votes_raw": str(v),
            "votes": v,
            "vote_confidence": conf,
            "needs_review": conf < 0.75,
            "review_reason": "low_confidence" if conf < 0.75 else None
        })
    return pr

def _verif(party_sum, total_valid, accredited=500, registered=600):
    # simple verification that will produce pass/fail
    return [
        {"check": "party_votes_equal_valid_votes", "status": "pass" if party_sum==total_valid else "fail", "expected": total_valid, "actual": party_sum, "difference": party_sum-total_valid if party_sum is not None and total_valid is not None else None, "message": "Sum of party votes should equal total valid votes.", "severity": "error" if party_sum!=total_valid else "info"},
        {"check": "accredited_le_registered", "status": "pass" if accredited <= registered else "fail", "expected": f"<= {registered}", "actual": accredited, "difference": 0 if accredited<=registered else accredited-registered, "message": "Accredited does not exceed registered.", "severity": "info" if accredited<=registered else "error"},
    ]

def seed_demo(db=None):
    init_db()
    close = False
    if db is None:
        db = SessionLocal()
        close = True
    else:
        close = False
    try:
        # Ensure we have at least 8 PUs
        pus = db.query(PollingUnit).order_by(PollingUnit.id).limit(20).all()
        if len(pus) < 8:
            print("Not enough polling units for demo seed")
            return
        election = db.query(Election).first()
        if not election:
            election = Election(name="2027 General Election [DEMO]", date="2027-02-27")
            db.add(election); db.commit(); db.refresh(election)
        admin = db.query(User).filter_by(email=ADMIN_EMAIL).first()
        demo_official = _get_or_create_demo_official(db)

        # Use first 8 PUs for each scenario
        scenarios = []

        # RT-001 clean
        scenarios.append({
            "demo_id": "RT-001",
            "pu": pus[0],
            "manual": {"parties": {"APC": 125, "PDP": 87, "LP": 42}, "valid": 254, "rejected": 5, "demo_id": "RT-001", "demo_label": "[SYNTHETIC DEMO] Clean — match"},
            "ai_override": None,
            "confidences": None,
            "verif": _verif(254, 254),
            "lat": None, "lng": None,
            "image_hash": hashlib.sha256(b"demo-rt001-clean").hexdigest(),
            "status": "submitted",
            "note": "Clean submission — ready for review and approval"
        })
        # RT-002 mismatch PDP 87 vs 82
        scenarios.append({
            "demo_id": "RT-002",
            "pu": pus[1],
            "manual": {"parties": {"APC": 125, "PDP": 87, "LP": 42}, "valid": 254, "rejected": 5, "demo_id": "RT-002", "demo_label": "[SYNTHETIC DEMO] Manual vs AI mismatch"},
            "ai_override": {"PDP": 82},
            "confidences": None,
            "verif": _verif(254, 254),
            "lat": None, "lng": None,
            "image_hash": hashlib.sha256(b"demo-rt002-mismatch").hexdigest(),
            "status": "submitted",
            "note": "PDP mismatch"
        })
        # RT-003 math inconsistency party sum 254 vs valid 300
        scenarios.append({
            "demo_id": "RT-003",
            "pu": pus[2],
            "manual": {"parties": {"APC": 100, "PDP": 80, "LP": 74}, "valid": 300, "rejected": 5, "demo_id": "RT-003", "demo_label": "[SYNTHETIC DEMO] Mathematical inconsistency"},
            "ai_override": None,
            "confidences": None,
            "verif": _verif(254, 300),
            "lat": None, "lng": None,
            "image_hash": hashlib.sha256(b"demo-rt003-math").hexdigest(),
            "status": "submitted",
            "note": "Party sum differs from valid"
        })
        # RT-004 low OCR confidence
        scenarios.append({
            "demo_id": "RT-004",
            "pu": pus[3],
            "manual": {"parties": {"APC": 90, "PDP": 110, "LP": 30}, "valid": 230, "rejected": 2, "demo_id": "RT-004", "demo_label": "[SYNTHETIC DEMO] Low OCR confidence"},
            "ai_override": None,
            "confidences": {"APC": 0.45, "PDP": 0.92, "LP": 0.88, "APC_party": 0.96},
            "verif": _verif(230, 230),
            "lat": None, "lng": None,
            "image_hash": hashlib.sha256(b"demo-rt004-lowconf").hexdigest(),
            "status": "submitted",
            "note": "Low confidence on APC votes"
        })
        # RT-005 duplicate — same hash as RT-001
        scenarios.append({
            "demo_id": "RT-005",
            "pu": pus[4],
            "manual": {"parties": {"APC": 60, "PDP": 70, "LP": 20}, "valid": 150, "rejected": 3, "demo_id": "RT-005", "demo_label": "[SYNTHETIC DEMO] Possible duplicate"},
            "ai_override": None,
            "confidences": None,
            "verif": _verif(150, 150),
            "lat": None, "lng": None,
            "image_hash": hashlib.sha256(b"demo-rt001-clean").hexdigest(),  # duplicate of RT-001
            "status": "submitted",
            "note": "Duplicate hash with RT-001"
        })
        # RT-006 location discrepancy — far coords
        pu6 = pus[5]
        scenarios.append({
            "demo_id": "RT-006",
            "pu": pu6,
            "manual": {"parties": {"APC": 80, "PDP": 90, "LP": 40}, "valid": 210, "rejected": 4, "demo_id": "RT-006", "demo_label": "[SYNTHETIC DEMO] Location discrepancy"},
            "ai_override": None,
            "confidences": None,
            "verif": _verif(210, 210),
            "lat": (pu6.lat or 6.5) + 1.0,  # ~111km away
            "lng": (pu6.lng or 3.3) + 1.0,
            "accuracy": 10,
            "image_hash": hashlib.sha256(b"demo-rt006-location").hexdigest(),
            "status": "submitted",
            "note": "Location far from PU"
        })
        # RT-007 missing information — no parties
        scenarios.append({
            "demo_id": "RT-007",
            "pu": pus[6],
            "manual": {"parties": {}, "valid": 0, "rejected": 0, "demo_id": "RT-007", "demo_label": "[SYNTHETIC DEMO] Missing information"},
            "ai_override": None,
            "confidences": None,
            "verif": [{"check": "missing_registered", "status": "fail", "expected": "present", "actual": None, "message": "Missing registered", "severity": "warning"}],
            "lat": None, "lng": None,
            "image_hash": hashlib.sha256(b"demo-rt007-missing").hexdigest(),
            "status": "submitted",
            "note": "Missing parties"
        })
        # RT-008 clean approved and published
        scenarios.append({
            "demo_id": "RT-008",
            "pu": pus[7],
            "manual": {"parties": {"APC": 150, "PDP": 95, "LP": 55}, "valid": 300, "rejected": 7, "demo_id": "RT-008", "demo_label": "[SYNTHETIC DEMO] Published result"},
            "ai_override": None,
            "confidences": None,
            "verif": _verif(300, 300),
            "lat": None, "lng": None,
            "image_hash": hashlib.sha256(b"demo-rt008-published").hexdigest(),
            "status": "published",
            "note": "Should be published"
        })

        created_count = 0
        for sc in scenarios:
            # idempotency: check by demo_id in manual_data JSON
            # SQLite JSON search via string like; simpler: fetch all and check python
            existing = None
            for s in db.query(Submission).all():
                md = s.manual_data or {}
                if md.get("demo_id") == sc["demo_id"]:
                    existing = s
                    break
            if existing:
                print(f"Demo {sc['demo_id']} already exists #{existing.id} — skipping creation")
                # Ensure assignment
                _ensure_assignment(db, demo_official, sc["pu"].code)
                continue
            _ensure_assignment(db, demo_official, sc["pu"].code)
            # Build AI data
            parties = sc["manual"]["parties"]
            ai_parties = _make_ai_parties(parties, sc["confidences"], sc["ai_override"])
            ai_data = {
                "party_results": ai_parties,
                "accounting": {
                    "total_valid": {"normalised": sc["manual"]["valid"], "confidence": 0.95},
                    "registered": {"normalised": 600, "confidence": 0.95},
                    "accredited": {"normalised": 500, "confidence": 0.95},
                },
                "pipeline_meta": {"use_mock": True, "demo": True, "note": sc["manual"]["demo_label"]},
                "verification": sc["verif"],
            }
            sub = Submission(
                official_id=demo_official.id,
                pu_id=sc["pu"].id,
                election_id=election.id,
                manual_data=sc["manual"],
                ai_data=ai_data,
                verification_report=sc["verif"],
                image_path=f"uploads/synthetic_{sc['demo_id'].lower()}.jpg",
                image_hash=sc["image_hash"],
                lat=sc.get("lat"),
                lng=sc.get("lng"),
                accuracy=sc.get("accuracy"),
                status=sc["status"] if sc["status"] != "published" else "submitted",
            )
            db.add(sub)
            db.flush()
            # Generate flags
            try:
                from app.flags import generate_flags_for_submission
                generate_flags_for_submission(sub, db)
                db.flush()
            except Exception as e:
                print(f"Flag generation failed for {sc['demo_id']}: {e}")

            # Handle RT-008 publication: must go through approved → published
            if sc["demo_id"] == "RT-008":
                # approve then publish
                sub.status = "approved"
                sub.approved_by = admin.id if admin else demo_official.id
                sub.approved_at = datetime.now(timezone.utc)
                sub.approval_note = "[SYNTHETIC] Approved for demo — ready for publication"
                db.flush()
                # then publish
                sub.status = "published"
                sub.published_by = admin.id if admin else demo_official.id
                sub.published_at = datetime.now(timezone.utc)
                sub.publication_note = "[SYNTHETIC] Published demo result — visible to voters"
                from app.models import PublicationRecord
                pub = PublicationRecord(submission_id=sub.id, publisher_id=sub.published_by, action="published", detail=sub.publication_note)
                db.add(pub)
                db.flush()
            elif sc["demo_id"] == "RT-001":
                # Clean — remove any accidental duplicate flag (RT-005 shares hash)
                for f in db.query(Flag).filter(Flag.submission_id == sub.id).all():
                    if f.category == "duplicate_submission":
                        db.delete(f)
                db.flush()
                # Ensure status remains submitted (or ready)
                if db.query(Flag).filter(Flag.submission_id == sub.id).count() > 0:
                    sub.status = "flagged"
                else:
                    sub.status = "submitted"
            else:
                # For flagged ones, ensure status flagged
                if sub.status == "submitted":
                    flag_count = db.query(Flag).filter(Flag.submission_id == sub.id).count()
                    if flag_count > 0:
                        sub.status = "flagged"

            db.commit(); db.refresh(sub)
            print(f"Created demo {sc['demo_id']} submission #{sub.id} PU {sc['pu'].code} status {sub.status}")
            created_count += 1

        db.commit()
        print(f"Demo seed complete — {created_count} new records, others were existing")
        return {"created": created_count}
    finally:
        if close:
            db.close()

if __name__ == "__main__":
    seed_demo()
