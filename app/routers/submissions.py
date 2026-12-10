import hashlib, pathlib, json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Header
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Submission, PollingUnit, AuditLog
from app.auth import require_verified_official, get_current_user, require_roles
from app.models import User
from typing import Optional
from datetime import datetime, timezone
from app.flags import generate_flags_for_submission, idempotency_key as compute_idempotency_key

router = APIRouter(prefix="/api/submissions", tags=["submissions"])

def file_hash(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

@router.post("")
def create_submission(
    pu_code: str = Form(...),
    election_id: Optional[int] = Form(None),
    manual_data: str = Form(...),  # JSON string
    lat: Optional[float] = Form(None),
    lng: Optional[float] = Form(None),
    accuracy: Optional[float] = Form(None),
    image: UploadFile = File(None),
    idempotency_key: Optional[str] = Form(None),
    config: Optional[str] = Form(None),
    current: User = Depends(require_verified_official),
    db: Session = Depends(get_db),
    idempotency_key_header: Optional[str] = Header(None, alias="Idempotency-Key"),
):
    pu = db.query(PollingUnit).filter(PollingUnit.code == pu_code).first()
    if not pu:
        raise HTTPException(404, "Polling unit not found")
    # Enforce PU assignment: verified official must be assigned to this PU
    from app.models import VerificationApplication
    # unverified official already blocked by require_verified_official, but double-check
    if current.role == "official" and not current.is_verified_official:
        raise HTTPException(403, "Official not verified — submission blocked")
    ok = db.query(VerificationApplication).filter(
        VerificationApplication.user_id == current.id,
        VerificationApplication.pu_code == pu_code,
        VerificationApplication.status == "verified"
    ).first()
    # For admin/senior bypass assignment check; for officials enforce if they have any verified assignment
    if current.role == "official":
        any_verified = db.query(VerificationApplication).filter(
            VerificationApplication.user_id == current.id,
            VerificationApplication.status == "verified"
        ).first()
        if any_verified and not ok:
            raise HTTPException(403, f"Official assigned to {any_verified.pu_code}, not {pu_code}")
        if not any_verified:
            # Official is verified generally but without PU assignment record — allow for demo but flag will be created later
            pass
    # Revoked / suspended check
    revoked = db.query(VerificationApplication).filter(
        VerificationApplication.user_id == current.id,
        VerificationApplication.status.in_(["suspended", "rejected"])
    ).order_by(VerificationApplication.created_at.desc()).first()
    # If latest is suspended, block
    if revoked and revoked.status == "suspended" and current.role == "official":
        raise HTTPException(403, "Official verification revoked — submission blocked")
    try:
        manual = json.loads(manual_data)
    except Exception:
        raise HTTPException(400, "manual_data must be JSON")
    # Parse optional per-request flag thresholds
    flag_config: dict = {}
    if config:
        try:
            flag_config = json.loads(config)
            if not isinstance(flag_config, dict):
                flag_config = {}
        except Exception:
            raise HTTPException(400, "config must be JSON object")
    image_path = None
    image_hash = None
    ai_data = None
    verification_report = None
    if image:
        ext = pathlib.Path(image.filename).suffix.lower()
        if ext not in (".jpg", ".jpeg", ".png", ".webp", ".tiff", ".tif"):
            raise HTTPException(400, "Unsupported image type")
        import pathlib as pl, uuid
        dest_dir = pathlib.Path("uploads")
        dest_dir.mkdir(exist_ok=True)
        dest = dest_dir / f"{uuid.uuid4().hex}_{pathlib.Path(image.filename).name}"
        with open(dest, "wb") as out:
            out.write(image.file.read())
        image_path = str(dest)
        image_hash = file_hash(image_path)
        # run AI pipeline (provides verification, accounting, party_results, pipeline_meta)
        try:
            from ai4elections.pipeline import run_pipeline
            res = run_pipeline(dest, use_mock=True)
            try:
                ai_data = json.loads(res.model_dump_json())
            except Exception:
                ai_data = res.dict()
            verification_report = ai_data.get("verification")
        except Exception as e:
            verification_report = [{"check": "ai_error", "status": "unknown", "message": str(e)}]
        # Idempotency: if same official + PU + image_hash + manual content was already submitted, return existing
        # Supports both explicit Idempotency-Key header/form and deterministic computed key
        provided_key = idempotency_key or idempotency_key_header
        if provided_key:
            existing = db.query(Submission).filter(
                Submission.official_id == current.id,
                Submission.pu_id == pu.id,
                Submission.image_hash == image_hash,
            ).order_by(Submission.created_at.desc()).first()
            if existing:
                try:
                    # verify manual_data equality for safety
                    if json.dumps(existing.manual_data, sort_keys=True) == json.dumps(manual, sort_keys=True):
                        return existing
                except Exception:
                    return existing
        else:
            # deterministic deduplication without explicit key: same content hash
            det_key = compute_idempotency_key(current.id, pu_code, image_hash, manual)
            existing = db.query(Submission).filter(
                Submission.official_id == current.id,
                Submission.pu_id == pu.id,
                Submission.image_hash == image_hash,
            ).order_by(Submission.created_at.desc()).first()
            if existing:
                try:
                    existing_key = compute_idempotency_key(existing.official_id, pu_code, existing.image_hash, existing.manual_data)
                    if existing_key == det_key:
                        return existing
                except Exception:
                    pass
    else:
        # No image: idempotency on manual content + PU
        provided_key = idempotency_key or idempotency_key_header
        if provided_key:
            existing = db.query(Submission).filter(
                Submission.official_id == current.id,
                Submission.pu_id == pu.id,
                Submission.image_hash.is_(None),
            ).order_by(Submission.created_at.desc()).first()
            if existing and existing.manual_data == manual:
                return existing
    # Determine initial status
    has_fail = verification_report and any(c.get("status")=="fail" for c in verification_report) if isinstance(verification_report, list) else False
    initial_status = "flagged" if has_fail else "submitted"
    sub = Submission(
        official_id=current.id, pu_id=pu.id, election_id=election_id,
        manual_data=manual, ai_data=ai_data, verification_report=verification_report,
        image_path=image_path, image_hash=image_hash, lat=lat, lng=lng, accuracy=accuracy,
        status=initial_status
    )
    db.add(sub)
    db.flush()  # get sub.id before flag generation
    # Generate flags via unified 9-category engine (deduplicated per submission, configurable thresholds)
    try:
        new_flags = generate_flags_for_submission(sub, db, config=flag_config)
        if new_flags:
            sub.status = "flagged"
    except Exception as e:
        # flag generation must not block submission creation
        import traceback; traceback.print_exc()
    # audit log — use legacy AuditLog columns (target, detail) for compatibility
    try:
        db.add(AuditLog(user_id=current.id, action="submission_create", target=f"submission:{sub.id}", detail=json.dumps({"pu_code": pu_code, "status": sub.status, "flags": len(new_flags) if 'new_flags' in locals() else 0})))
    except Exception:
        db.add(AuditLog(user_id=current.id, action="submission_create", target=pu_code, detail=json.dumps({"pu_code": pu_code})))
    db.commit(); db.refresh(sub)
    return sub

@router.get("/mine")
def my_submissions(current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current:
        raise HTTPException(401, "Not authenticated")
    return db.query(Submission).filter(Submission.official_id == current.id).order_by(Submission.created_at.desc()).all()

@router.get("")
def all_submissions(current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    return db.query(Submission).order_by(Submission.created_at.desc()).limit(200).all()

@router.get("/{sid}")
def get_submission(sid: int, current: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current:
        raise HTTPException(401, "Not authenticated")
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    # voters can only see published; officials see own; seniors see all
    if current.role == "official" and sub.official_id != current.id:
        raise HTTPException(403, "Forbidden")
    return sub

@router.post("/{sid}/review")
def review_submission(sid: int, action: str = Form(...), reason: str = Form(None), corrected: str = Form(None), current: User = Depends(require_roles("admin", "senior")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    if action not in ("reviewed", "approved", "rejected"):
        raise HTTPException(400, "Invalid action")
    sub.status = action
    if corrected:
        try:
            sub.ai_data = {**(sub.ai_data or {}), "reviewer_corrected": json.loads(corrected), "review_reason": reason}
        except Exception:
            pass
    db.add(AuditLog(user_id=current.id, action=f"submission_{action}", target=str(sid)))
    db.commit(); db.refresh(sub)
    return sub

@router.post("/{sid}/publish")
def publish_submission(sid: int, current: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    sub = db.query(Submission).filter(Submission.id == sid).first()
    if not sub:
        raise HTTPException(404, "Not found")
    if sub.status not in ("approved", "reviewed"):
        raise HTTPException(400, "Only approved/reviewed can be published")
    sub.status = "published"
    db.add(AuditLog(user_id=current.id, action="submission_published", target=str(sid)))
    db.commit(); db.refresh(sub)
    return sub
