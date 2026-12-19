"""Result Trail — integrated platform.
One backend, three portals: voter, official, senior/admin, sharing DB, auth, polling units and AI engine.
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.db import init_db
from app.routers import auth as auth_router
from app.routers import polling_units as pu_router
from app.routers import verification as verif_router
from app.routers import submissions as sub_router
from app.routers import public as public_router
from app.routers import flags as flags_router
from app.routers import admin_results as admin_results_router
from app.routers import voters as voters_router
from app.models import User
from app.auth import get_current_user

import pathlib

# Init DB and seed
init_db()
try:
    from app.seed import seed
    seed()
except Exception as e:
    print(f"Seed skipped: {e}")

app = FastAPI(title="Result Trail — Integrated Platform", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
# Compress text responses: the translation dictionary and CSS shrink to about a quarter
app.add_middleware(GZipMiddleware, minimum_size=1024)

# Ensure static dirs exist before mount (Render starts from empty disk)
for _d in ("uploads", "outputs"):
    Path(_d).mkdir(parents=True, exist_ok=True)

# Templates and static
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
# check_dir=False lets the service start even if the disk is not yet mounted
app.mount("/uploads", StaticFiles(directory="uploads", check_dir=False), name="uploads")
app.mount("/outputs", StaticFiles(directory="outputs", check_dir=False), name="outputs")
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")

# Routers
app.include_router(auth_router.router)
app.include_router(pu_router.router)
app.include_router(verif_router.router)
app.include_router(sub_router.router)
app.include_router(public_router.router)
app.include_router(flags_router.router)
app.include_router(admin_results_router.router)
app.include_router(voters_router.router)

# Legacy AI demo endpoint kept at /api/results/upload (from earlier)
from ai4elections.pipeline import run_pipeline
from fastapi import UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import shutil, uuid
UPLOAD_DIR = Path("uploads"); UPLOAD_DIR.mkdir(exist_ok=True)
OUTPUT_DIR = Path("outputs"); OUTPUT_DIR.mkdir(exist_ok=True)
_ocr_engine = None; _use_mock = True
try:
    from ai4elections.ocr import get_engine
    _ocr_engine = get_engine(preferred="paddle"); _use_mock = False
except Exception:
    pass

@app.post("/api/results/upload")
async def legacy_upload(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(400, "missing filename")
    ext = Path(file.filename).suffix.lower()
    if ext not in {".jpg",".jpeg",".png",".tiff",".tif",".bmp",".webp"}:
        raise HTTPException(400, f"unsupported {ext}")
    dst = UPLOAD_DIR / f"{uuid.uuid4().hex}_{Path(file.filename).name}"
    with open(dst, "wb") as out:
        shutil.copyfileobj(file.file, out)
    res = run_pipeline(dst, ocr_engine=_ocr_engine, use_mock=_use_mock)
    try:
        j = res.model_dump()
    except Exception:
        j = res.dict()  # type: ignore
    (OUTPUT_DIR / f"{dst.stem}.json").write_text(res.model_dump_json(indent=2) if hasattr(res,"model_dump_json") else res.json(indent=2), encoding="utf-8")
    return JSONResponse(j)

@app.get("/api/results/{stem}")
def get_result(stem: str):
    p = OUTPUT_DIR / f"{stem}.json"
    if not p.exists():
        raise HTTPException(404, "not found")
    import json
    return JSONResponse(json.loads(p.read_text(encoding="utf-8")))

@app.get("/api/health")
def health():
    return {"status": "ok", "mock": _use_mock, "engine": getattr(_ocr_engine, "name", "none")}

# Portal pages — use keyword form compatible with Starlette 0.27 and 0.40+
@app.get("/", response_class=HTMLResponse)
def voter_page(request: Request):
    return templates.TemplateResponse(request=request, name="voter.html", context={"request": request})

@app.get("/track/{code}", response_class=HTMLResponse)
def track_page(code: str, request: Request):
    return templates.TemplateResponse(request=request, name="track.html", context={"request": request, "code": code})

@app.get("/official", response_class=HTMLResponse)
def official_page(request: Request):
    return templates.TemplateResponse(request=request, name="official.html", context={"request": request})

@app.get("/admin", response_class=HTMLResponse)
def admin_page(request: Request):
    return templates.TemplateResponse(request=request, name="admin.html", context={"request": request})

@app.get("/map", response_class=HTMLResponse)
def map_page(request: Request):
    return templates.TemplateResponse(request=request, name="map.html", context={"request": request})

@app.get("/results/{result_id}", response_class=HTMLResponse)
def result_detail_page(result_id: int, request: Request):
    return templates.TemplateResponse(request=request, name="result_detail.html", context={"request": request, "result_id": result_id})

@app.get("/public/results/{result_id}", response_class=HTMLResponse)
def public_result_detail_page(result_id: int, request: Request):
    return templates.TemplateResponse(request=request, name="result_detail.html", context={"request": request, "result_id": result_id})

@app.get("/api/me")
def me(user = Depends(get_current_user)):
    if not user:
        return {"authenticated": False}
    return {"authenticated": True, "email": user.email, "role": user.role, "verified": user.is_verified_official}
