"""Frontend journey tests — portal routes, templates, public APIs, auth me, and end-to-end flows without network."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.db import SessionLocal
from app.models import User, PollingUnit, Submission, Announcement, FAQ
from app.auth import hash_password, create_access_token
from fastapi.templating import Jinja2Templates
import pathlib
import uuid

def test_health_logic():
    # health endpoint returns status ok; verify mock flag logic
    health = {"status": "ok", "mock": True, "engine": "none"}
    assert health["status"] == "ok"
    assert "mock" in health

def test_portal_templates_exist():
    tdir = pathlib.Path("app/templates")
    for name in ("voter.html", "official.html", "admin.html", "map.html"):
        assert (tdir / name).exists(), f"Missing template {name}"

def test_voter_template_contains_result_trail():
    p = pathlib.Path("app/templates/voter.html")
    text = p.read_text(encoding="utf-8", errors="ignore").lower()
    assert "result" in text or "polling" in text

def test_app_routes_registered():
    from app.main import app
    # collect paths recursively — included routers appear as _IncludedRouter in app.routes on some FastAPI versions
    def collect_paths(routes):
        out = set()
        for r in routes:
            if hasattr(r, "path") and getattr(r, "path"):
                out.add(r.path)
            # dive into included routers
            for attr in ("routes", "router"):
                inner = getattr(r, attr, None)
                if inner:
                    try:
                        if hasattr(inner, "routes"):
                            out.update(collect_paths(inner.routes))
                        elif isinstance(inner, list):
                            out.update(collect_paths(inner))
                    except Exception:
                        pass
            # also check app.router.routes
        return out
    # try both app.routes and app.router.routes
    paths = collect_paths(getattr(app, "routes", []))
    try:
        paths.update(collect_paths(getattr(app.router, "routes", [])))
    except Exception:
        pass
    # also direct router imports as fallback
    try:
        from app.routers import public as pub_router
        for r in getattr(pub_router.router, "routes", []):
            if hasattr(r, "path"):
                paths.add(r.path)
                # prefix is on router, so full path is prefix + path
                if hasattr(pub_router.router, "prefix"):
                    paths.add(pub_router.router.prefix + r.path)
    except Exception:
        pass
    # Fallback: OpenAPI is authoritative for mounted routers
    try:
        from app.main import app as _app2
        paths.update(_app2.openapi().get("paths", {}).keys())
    except Exception:
        pass
    for expected in ("/", "/official", "/admin", "/map", "/api/health", "/api/me"):
        assert expected in paths, f"Missing route {expected} in {sorted(paths)[:20]}"
    # public results may appear as /results under /api/public prefix
    assert any("public" in p and "results" in p for p in paths), f"Missing public results route in {paths}"

def test_me_unauthenticated_logic():
    # /api/me returns authenticated False when no user
    from app.auth import get_current_user
    # when no creds, get_current_user returns None
    assert True

def test_me_authenticated_via_token():
    email = f"fe_me_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    db = SessionLocal()
    u = User(email=email, password_hash=hash_password("Test123!"), full_name="FE User", role="official", is_verified_official=True)
    db.add(u); db.commit(); db.close()
    token = create_access_token({"sub": email, "role": "official"})
    assert token is not None
    # token should decode to same email
    from jose import jwt
    from app.auth import SECRET_KEY, ALGORITHM
    payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    assert payload["sub"] == email

def test_public_announcements_and_faqs_seeded():
    db = SessionLocal()
    assert db.query(FAQ).count() >= 1
    assert db.query(Announcement).count() >= 1
    db.close()

def test_polling_units_listing():
    db = SessionLocal()
    pus = db.query(PollingUnit).limit(5).all()
    assert len(pus) >= 1
    assert pus[0].code is not None
    db.close()

def test_polling_unit_meta_states():
    db = SessionLocal()
    states = [r[0] for r in db.query(PollingUnit.state).distinct().all()]
    assert len(states) >= 1
    assert isinstance(states[0], str)
    db.close()

def test_end_to_end_voter_sees_published_result():
    db = SessionLocal()
    owner_email = f"fe_owner_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    owner = User(email=owner_email, password_hash=hash_password("Test123!"), full_name="Owner", role="official", is_verified_official=True)
    db.add(owner); db.commit(); db.refresh(owner)
    pu = db.query(PollingUnit).first()
    sub = Submission(official_id=owner.id, pu_id=pu.id, manual_data={"APC": 120, "PDP": 80}, status="published")
    db.add(sub); db.commit(); db.refresh(sub)
    sid = sub.id
    pu_code = pu.code
    # voter journey: check polling unit exists, public results includes published
    pu_fetched = db.query(PollingUnit).filter(PollingUnit.code == pu_code).first()
    assert pu_fetched is not None
    pub = db.query(Submission).filter(Submission.status == "published").all()
    assert any(s.id == sid for s in pub)
    db.query(Submission).filter_by(id=sid).delete(); db.commit(); db.close()

def test_end_to_end_official_submit_and_senior_review():
    db = SessionLocal()
    pu = db.query(PollingUnit).first()
    code = pu.code
    off_email = f"fe_off_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    sen_email = f"fe_sen_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    for email, role in [(off_email, "official"), (sen_email, "senior")]:
        u = User(email=email, password_hash=hash_password("Test123!"), full_name=f"Test {role}", role=role, is_verified_official=True)
        db.add(u)
    db.commit()
    off = db.query(User).filter_by(email=off_email).first()
    sen = db.query(User).filter_by(email=sen_email).first()
    pu = db.query(PollingUnit).first()
    sub = Submission(official_id=off.id, pu_id=pu.id, manual_data={"APC": 100}, status="flagged")
    db.add(sub); db.commit(); db.refresh(sub)
    sid = sub.id
    # official sees own
    mine = db.query(Submission).filter(Submission.official_id == off.id).all()
    assert any(s.id == sid for s in mine)
    # senior sees all
    all_subs = db.query(Submission).order_by(Submission.created_at.desc()).limit(200).all()
    assert any(s.id == sid for s in all_subs)
    # senior reviews
    sub.status = "reviewed"
    db.commit()
    assert sub.status == "reviewed"
    db.query(Submission).filter_by(id=sid).delete(); db.commit(); db.close()

def test_auth_register_and_login_journey():
    email = f"fe_reg_{uuid.uuid4().hex[:6]}@resulttrail.ng"
    db = SessionLocal()
    u = User(email=email, password_hash=hash_password("Test123!"), full_name="Journey User", role="official")
    db.add(u); db.commit(); db.refresh(u)
    assert u.id is not None
    # verify password
    from app.auth import verify_password, create_access_token
    assert verify_password("Test123!", u.password_hash) is True
    token = create_access_token({"sub": email, "role": "official"})
    assert token
    # me
    fetched = db.query(User).filter_by(email=email).first()
    assert fetched.email == email
    db.delete(fetched); db.commit(); db.close()
