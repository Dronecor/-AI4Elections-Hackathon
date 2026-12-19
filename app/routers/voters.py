"""Voter-facing polling-unit tools: find your unit from your voter card, then track it.

Finding follows INEC's own rules: surname plus VIN, or surname plus date of birth plus
state. A name alone is never enough, because it would reveal where a named person votes.
The answer carries the polling unit and the voter's initials only.

Tracking shows the stage a unit's result has reached. Figures appear only once the result
is published; flags and unpublished numbers stay with reviewers.
"""
import re
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import PollingUnit, PublicationRecord, ReviewRecord, Submission, Voter

router = APIRouter(prefix="/api/public", tags=["voters"])

# ---------------------------------------------------------------- rate limit
LOOKUP_LIMIT = 10          # lookups
LOOKUP_WINDOW = 60.0       # per this many seconds, per client
_hits = defaultdict(deque)
_hits_lock = threading.Lock()


def _client_ip(request: Request) -> str:
    # Azure's front end appends the caller's address to X-Forwarded-For, so the last entry is
    # the one the platform saw; earlier entries can be set by the caller.
    fwd = request.headers.get("x-forwarded-for")
    if fwd:
        last = fwd.split(",")[-1].strip()
        return re.sub(r":\d+$", "", last) or "unknown"
    return request.client.host if request.client else "unknown"


def _rate_limit(request: Request):
    key, now = _client_ip(request), time.monotonic()
    with _hits_lock:
        q = _hits[key]
        while q and now - q[0] > LOOKUP_WINDOW:
            q.popleft()
        if len(q) >= LOOKUP_LIMIT:
            raise HTTPException(429, "Too many lookups. Wait a minute and try again.")
        q.append(now)


# ---------------------------------------------------------------- find my polling unit
class LookupIn(BaseModel):
    surname: str = Field(..., max_length=80)
    vin: Optional[str] = Field(None, max_length=40)
    dob: Optional[str] = Field(None, max_length=10)      # YYYY-MM-DD
    state: Optional[str] = Field(None, max_length=60)


def _unit(pu: PollingUnit) -> dict:
    return {"code": pu.code, "name": pu.name, "ward": pu.ward, "lga": pu.lga, "state": pu.state,
            "registered_voters": pu.registered_voters, "lat": pu.lat, "lng": pu.lng}


def _initials(v: Voter) -> str:
    """'Chiamaka Adaeze' + 'Okafor' -> 'C. A. Okafor': enough to recognise yourself, no more."""
    initials = " ".join(f"{p[0].upper()}." for p in (v.other_names or "").split() if p)
    return f"{initials} {v.surname.strip().title()}".strip()


@router.post("/find-my-polling-unit")
def find_my_polling_unit(body: LookupIn, request: Request, db: Session = Depends(get_db)):
    surname = body.surname.strip()
    if len(surname) < 2:
        raise HTTPException(422, "Enter your surname as it is on your voter card")
    vin = re.sub(r"[\s-]", "", body.vin or "").upper()
    dob = (body.dob or "").strip()
    state = (body.state or "").strip()
    if not vin and not (dob and state):
        raise HTTPException(422, "Add your VIN, or your date of birth and state")
    if vin and not re.fullmatch(r"[0-9A-Z]{19}", vin):
        raise HTTPException(422, "A VIN has 19 letters and numbers")
    if not vin and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dob):
        raise HTTPException(422, "Enter your date of birth")

    _rate_limit(request)
    q = db.query(Voter).filter(func.lower(Voter.surname) == surname.lower())
    if vin:
        q = q.filter(Voter.vin == vin)
    else:
        q = q.filter(Voter.dob == dob, func.lower(Voter.state) == state.lower())
    matches = q.limit(2).all()
    if not matches:
        # One message for every miss, so a lookup never confirms which detail was right.
        raise HTTPException(404, "No voter record matches these details. Check them against your voter card.")
    if len(matches) > 1:
        raise HTTPException(409, "More than one voter matches. Use the VIN on your voter card instead.")
    voter = matches[0]
    pu = db.query(PollingUnit).filter(PollingUnit.id == voter.pu_id).first()
    if not pu:
        raise HTTPException(404, "No voter record matches these details. Check them against your voter card.")
    return {"voter": {"name": _initials(voter)}, "polling_unit": _unit(pu), "demo_register": True}


# ---------------------------------------------------------------- track my polling unit
STAGES = ["submitted", "checked", "review", "approved", "published"]
IN_REVIEW = {"submitted", "processing", "flagged", "needs_review", "pending_review", "under_review",
             "ready_for_verification", "reviewed"}


def _iso(dt):
    if not dt:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.isoformat()


def _figures(s: Submission) -> dict:
    m = s.manual_data or {}
    parties = m.get("parties") or {}
    if isinstance(parties, list):
        parties = {p.get("party") or p.get("name"): p.get("votes") for p in parties if isinstance(p, dict)}
    valid, rejected = m.get("valid", m.get("total_valid")), m.get("rejected")
    return {"id": s.id, "parties": parties, "valid": valid, "rejected": rejected,
            "published_at": _iso(s.published_at)}


@router.get("/polling-units/{code}/track")
def track_polling_unit(code: str, db: Session = Depends(get_db)):
    pu = db.query(PollingUnit).filter(PollingUnit.code == code).first()
    if not pu:
        raise HTTPException(404, "Polling unit not found")
    subs = db.query(Submission).filter(Submission.pu_id == pu.id).order_by(Submission.created_at.desc()).all()
    # The published result if there is one; otherwise the newest submission.
    s = next((x for x in subs if x.status == "published"), subs[0] if subs else None)

    stages = {k: {"key": k, "state": "todo", "at": None} for k in STAGES}
    progress, result = "none", None
    if s:
        status = (s.status or "submitted").lower()
        reviewed = (db.query(ReviewRecord).filter(ReviewRecord.submission_id == s.id)
                    .order_by(ReviewRecord.created_at.desc()).first())
        stages["submitted"].update(state="done", at=_iso(s.created_at))
        stages["checked"].update(state="done", at=_iso(s.created_at))
        if status == "published":
            progress = "published"
            pub = (db.query(PublicationRecord).filter(PublicationRecord.submission_id == s.id)
                   .order_by(PublicationRecord.created_at.desc()).first())
            stages["review"].update(state="done", at=_iso(reviewed.created_at if reviewed else s.approved_at))
            stages["approved"].update(state="done", at=_iso(s.approved_at))
            stages["published"].update(state="done", at=_iso(s.published_at or (pub.created_at if pub else None)))
            result = _figures(s)
        elif status == "approved":
            progress = "in_progress"
            stages["review"].update(state="done", at=_iso(reviewed.created_at if reviewed else s.approved_at))
            stages["approved"].update(state="done", at=_iso(s.approved_at))
            stages["published"]["state"] = "current"
        elif status in ("rejected", "returned_for_correction"):
            progress = "returned"
            stages["review"].update(state="returned", at=_iso(reviewed.created_at if reviewed else s.updated_at))
        else:
            progress = "in_progress"
            stages["review"]["state"] = "current"

    return {
        "polling_unit": _unit(pu),
        "progress": progress,              # none | in_progress | returned | published
        "stages": [stages[k] for k in STAGES],
        "result": result,                  # figures only once published
        "checked_at": datetime.now(timezone.utc).isoformat(),
    }
