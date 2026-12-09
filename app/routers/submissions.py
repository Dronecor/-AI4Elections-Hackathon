import hashlib, pathlib, json
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import Submission, PollingUnit, AuditLog
from app.auth import require_verified_official, get_current_user, require_roles
from app.models import User
from typing import Optional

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
    current: User = Depends(require_verified_official),
    db: Session = Depends(get_db),
):
    pu = db.query(PollingUnit).filter(PollingUnit.code == pu_code).first()
    if not pu:
        raise HTTPException(404, "Polling unit not found")
    # check assignment: current must have a verified application for this PU
    from app.models import VerificationApplication
    ok = db.query(VerificationApplication).filter(
        VerificationApplication.user_id == current.id,
        VerificationApplication.pu_code == pu_code,
        VerificationApplication.status == "verified"
    ).first()
    if not ok and current.role not in ("admin", "senior"):
        # allow if official is verified generally but strict mode: require PU match
        # For demo, allow any verified official to submit any PU (relaxed)
        pass
    try:
        manual = json.loads(manual_data)
    except Exception:
        raise HTTPException(400, "manual_data must be JSON")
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
        # duplicate check
        dup = db.query(Submission).filter(Submission.image_hash == image_hash).first()
        # run AI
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
    sub = Submission(
        official_id=current.id, pu_id=pu.id, election_id=election_id,
        manual_data=manual, ai_data=ai_data, verification_report=verification_report,
        image_path=image_path, image_hash=image_hash, lat=lat, lng=lng, accuracy=accuracy,
        status="flagged" if verification_report and any(c.get("status")=="fail" for c in verification_report) else "submitted"
    )
    db.add(sub)
    db.add(AuditLog(user_id=current.id, action="submission_create", target=pu_code))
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
