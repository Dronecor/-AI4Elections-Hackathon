"""Find my polling unit (voter card lookup) and track a polling unit."""
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

from app.auth import hash_password
from app.db import SessionLocal
from app.main import app
from app.models import PollingUnit, Submission, User, Voter
from app.routers import voters as voters_router

client = TestClient(app)
FIND = "/api/public/find-my-polling-unit"


@pytest.fixture(scope="module", autouse=True)
def _clean_up_test_units():
    """These tests share the app's database; take their units back out so the voter search stays clean."""
    yield
    db = SessionLocal()
    ids = [i for (i,) in db.query(PollingUnit.id).filter(PollingUnit.code.like("TEST-%"))]
    if ids:
        db.query(Voter).filter(Voter.pu_id.in_(ids)).delete(synchronize_session=False)
        db.query(Submission).filter(Submission.pu_id.in_(ids)).delete(synchronize_session=False)
        db.query(PollingUnit).filter(PollingUnit.id.in_(ids)).delete(synchronize_session=False)
        db.query(User).filter(User.email.like("track\\_%@resulttrail.ng", escape="\\")).delete(synchronize_session=False)
        db.commit()
    db.close()


def _ip():
    """A fresh client address per test, so the lookup rate limit never leaks between tests."""
    return {"X-Forwarded-For": f"10.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}.{uuid.uuid4().int % 250}"}


def _vin():
    return uuid.uuid4().hex[:5].upper() + str(uuid.uuid4().int)[:14]


def _unit(**kw):
    db = SessionLocal()
    pu = PollingUnit(code="TEST-" + uuid.uuid4().hex[:8].upper(), name="Test Primary School", ward="Test Ward",
                     lga="Test LGA", state=kw.get("state", "Kano"), registered_voters=500, lat=12.0, lng=8.5)
    db.add(pu); db.commit(); db.refresh(pu)
    db.close()
    return pu


def _voter(pu, surname="Musa", other="Halima Ladi", dob="1991-07-09", vin=None):
    db = SessionLocal()
    v = Voter(vin=vin or _vin(), surname=surname, other_names=other, dob=dob, state=pu.state, pu_id=pu.id)
    db.add(v); db.commit(); db.refresh(v)
    db.close()
    return v


def _submission(pu, status, **kw):
    db = SessionLocal()
    u = User(email=f"track_{uuid.uuid4().hex[:8]}@resulttrail.ng", password_hash=hash_password("Test123!"),
             full_name="Track Official", role="official", is_verified_official=True)
    db.add(u); db.commit(); db.refresh(u)
    s = Submission(official_id=u.id, pu_id=pu.id, status=status,
                   manual_data={"parties": {"APC": 120, "PDP": 80}, "valid": 200, "rejected": 4}, **kw)
    db.add(s); db.commit(); db.refresh(s)
    db.close()
    return s


# ---------------------------------------------------------------- find my polling unit

def test_vin_lookup_finds_unit_and_hides_personal_details():
    pu = _unit()
    v = _voter(pu)
    spaced = " ".join([v.vin[:5], v.vin[5:10], v.vin[10:15], v.vin[15:]]).lower()
    r = client.post(FIND, json={"surname": "  musa ", "vin": spaced}, headers=_ip())
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["polling_unit"]["code"] == pu.code
    assert body["voter"]["name"] == "H. L. Musa"
    raw = r.text
    assert v.vin not in raw and v.dob not in raw and "Halima" not in raw


def test_wrong_surname_gets_the_same_answer_as_an_unknown_vin():
    pu = _unit()
    v = _voter(pu)
    wrong_name = client.post(FIND, json={"surname": "Bello", "vin": v.vin}, headers=_ip())
    unknown_vin = client.post(FIND, json={"surname": "Musa", "vin": _vin()}, headers=_ip())
    assert wrong_name.status_code == unknown_vin.status_code == 404
    assert wrong_name.json()["detail"] == unknown_vin.json()["detail"]


def test_date_of_birth_and_state_lookup():
    pu = _unit(state="Kano")
    _voter(pu, surname="Garba-" + uuid.uuid4().hex[:4], dob="1979-02-28")
    db = SessionLocal(); v = db.query(Voter).filter(Voter.pu_id == pu.id).first(); db.close()
    r = client.post(FIND, json={"surname": v.surname.upper(), "dob": "1979-02-28", "state": "kano"}, headers=_ip())
    assert r.status_code == 200, r.text
    assert r.json()["polling_unit"]["code"] == pu.code
    wrong_state = client.post(FIND, json={"surname": v.surname, "dob": "1979-02-28", "state": "Lagos"}, headers=_ip())
    assert wrong_state.status_code == 404


def test_name_alone_is_never_enough():
    pu = _unit()
    _voter(pu, surname="Onlyname")
    r = client.post(FIND, json={"surname": "Onlyname"}, headers=_ip())
    assert r.status_code == 422
    r = client.post(FIND, json={"surname": "Onlyname", "dob": "1991-07-09"}, headers=_ip())   # no state
    assert r.status_code == 422


def test_bad_vin_is_rejected_before_searching():
    r = client.post(FIND, json={"surname": "Musa", "vin": "ABC123"}, headers=_ip())
    assert r.status_code == 422
    assert "19" in r.json()["detail"]


def test_two_voters_with_the_same_birthday_must_use_their_vin():
    pu = _unit(state="Oyo")
    name = "Twin-" + uuid.uuid4().hex[:4]
    a = _voter(pu, surname=name, other="Taiwo", dob="2001-01-01")
    _voter(pu, surname=name, other="Kehinde", dob="2001-01-01")
    r = client.post(FIND, json={"surname": name, "dob": "2001-01-01", "state": "Oyo"}, headers=_ip())
    assert r.status_code == 409
    r = client.post(FIND, json={"surname": name, "vin": a.vin}, headers=_ip())
    assert r.status_code == 200 and r.json()["voter"]["name"] == f"T. {name.title()}"


def test_lookups_are_rate_limited_per_client():
    ip = _ip()
    codes = [client.post(FIND, json={"surname": "Nobody", "vin": _vin()}, headers=ip).status_code
             for _ in range(voters_router.LOOKUP_LIMIT + 1)]
    assert codes[:-1] == [404] * voters_router.LOOKUP_LIMIT
    assert codes[-1] == 429
    # a different client is not affected
    assert client.post(FIND, json={"surname": "Nobody", "vin": _vin()}, headers=_ip()).status_code == 404


def test_rate_limit_uses_the_last_forwarded_address():
    # The caller can prepend anything; the platform appends the real address last.
    real = _ip()["X-Forwarded-For"]
    for i in range(voters_router.LOOKUP_LIMIT):
        client.post(FIND, json={"surname": "Nobody", "vin": _vin()}, headers={"X-Forwarded-For": f"1.1.1.{i}, {real}:5555"})
    r = client.post(FIND, json={"surname": "Nobody", "vin": _vin()}, headers={"X-Forwarded-For": f"9.9.9.9, {real}"})
    assert r.status_code == 429


def test_demo_voters_are_seeded():
    r = client.post(FIND, json={"surname": "Okafor", "vin": "34B7D 20586 14397 0621"}, headers=_ip())
    assert r.status_code == 200
    assert r.json()["polling_unit"]["code"] == "SIM-00008"


# ---------------------------------------------------------------- track a polling unit

def _track(code):
    return client.get(f"/api/public/polling-units/{code}/track")


def test_unit_with_nothing_submitted():
    pu = _unit()
    r = _track(pu.code)
    assert r.status_code == 200
    d = r.json()
    assert d["progress"] == "none" and d["result"] is None
    assert [s["state"] for s in d["stages"]] == ["todo"] * 5


def test_flagged_result_shows_review_stage_and_nothing_else():
    pu = _unit()
    _submission(pu, "flagged")
    r = _track(pu.code)
    d = r.json()
    assert d["progress"] == "in_progress"
    assert {s["key"]: s["state"] for s in d["stages"]} == {
        "submitted": "done", "checked": "done", "review": "current", "approved": "todo", "published": "todo"}
    assert d["result"] is None
    text = r.text.lower()
    assert "flag" not in text and "parties" not in text and "official" not in text


def test_returned_result():
    pu = _unit()
    _submission(pu, "rejected")
    d = _track(pu.code).json()
    assert d["progress"] == "returned"
    assert d["stages"][2]["state"] == "returned"


def test_approved_waits_for_publication():
    pu = _unit()
    _submission(pu, "approved", approved_at=datetime.now(timezone.utc))
    d = _track(pu.code).json()
    assert [s["state"] for s in d["stages"]] == ["done", "done", "done", "done", "current"]
    assert d["result"] is None


def test_published_result_shows_figures_even_if_a_newer_sheet_is_pending():
    pu = _unit()
    now = datetime.now(timezone.utc)
    pub = _submission(pu, "published", approved_at=now, published_at=now, created_at=now - timedelta(hours=2))
    _submission(pu, "submitted", created_at=now)
    d = _track(pu.code).json()
    assert d["progress"] == "published"
    assert d["result"]["id"] == pub.id
    assert d["result"]["parties"] == {"APC": 120, "PDP": 80}
    assert d["result"]["valid"] == 200


def test_unknown_unit():
    assert _track("NOPE-" + uuid.uuid4().hex[:6]).status_code == 404


def test_track_page_renders():
    pu = _unit()
    r = client.get(f"/track/{pu.code}")
    assert r.status_code == 200
    assert pu.code in r.text
