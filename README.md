# #AI4Elections Hackathon — Result Trail

**Artificial Intelligence for Electoral Innovation, Integrity and Inclusion**

Fork of the organiser starter template, now a full integrated platform: **voter portal, official portal, senior/admin portal** sharing one FastAPI backend, one database and the Result Trail AI engine (EC8A digitisation and verification). Track 2 — Document intelligence, with Track 5 observability patterns reused.

> Institutional partners are named only with written permission. Winning does not mean approval for operational deployment.

---

## What Result Trail does

* **Voters:** find polling units by state, LGA, ward and code, see them on a Leaflet map, get directions, read FAQs and view only `published` results.
* **Officials:** register, get verified by a senior, then submit polling-unit results with manual party votes, EC8A photo, and geolocation. The photo goes to the AI engine which reads handwriting by row geometry, compares with manual entry, checks maths and flags for review.
* **Seniors and admins:** monitor submission progress, manage official verifications, inspect manual vs AI values with crops and confidence, approve or reject, and publish. Published results alone appear to voters. Every step is logged.

**Key rule:** every AI output and maths check is a flag for a human. The system never declares a winner and never calls a sheet fraud.

---

## Repository structure

```
data/
  synthetic/            # organiser starter tables (900 rows, no images)
  ec8a_samples/         # team EC8A JPEGs + labels.json/csv + _MANIFEST.md
src/ai4elections/
  preprocessing.py, layout.py, ocr.py, mapping.py, schemas.py, verification.py, anomaly.py, pipeline.py
  loaders.py, checks.py # organiser helpers (kept)
app/
  db.py, models.py, auth.py, seed.py, schemas_api.py
  routers/auth.py, polling_units.py, verification.py, submissions.py, public.py
  main.py               # FastAPI with 4 page routes and 14 API routes
  templates/base.html, voter.html, official.html, admin.html, map.html
tools/run_pipeline.py, tools/benchmark_ocr.py
notebooks/01..05 (organiser) + 06_result_trail_demo.ipynb (team)
tests/test_verification.py, test_pipeline_mock.py, test_portals.py
result_trail.db         # SQLite created on first run (gitignored in prod)
uploads/ outputs/       # local image and JSON store (gitignored except samples)
```

EC8A sheet map — header (state, LGA, RA, PU names and codes), accounting lines 1–8, party table (S/N, party, figures, words, agent), footer (total valid, officer cert, stamp, QR, date). Row geometry links party to its figure cell.

---

## Quick start — local

### 1. Environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
```

Current deps: `pandas`, `numpy`, `scikit-learn`, `matplotlib`, `jupyter`, `opencv-python`, `Pillow`, `pydantic`, `fastapi`, `uvicorn`, `python-multipart`, `imagehash`, `sqlalchemy`, `jinja2`, `python-jose`, `passlib`, `bcrypt`, `email-validator`, `aiofiles`. Heavy OCR (`paddlepaddle`, `paddleocr`, `torch`, `transformers`) stays commented until benchmarking.

### 2. Seed and run
```bash
python -c "from app.seed import seed; seed()"   # creates 900 polling units, 2 elections, FAQs, admin@resulttrail.ng / Admin123! and senior@resulttrail.ng / Senior123!
uvicorn app.main:app --port 8000 --reload
```

Open:

* `http://localhost:8000/` — voter finder, map, published results, FAQs
* `http://localhost:8000/map` — full monitoring map
* `http://localhost:8000/official` — official register, verification, submit with geolocation and EC8A upload
* `http://localhost:8000/admin` — senior dashboard, verification queue, submissions, human review, approve and publish

### 3. CLI engine (no portal needed)
```bash
python tools/run_pipeline.py --mock
python tools/run_pipeline.py data/ec8a_samples/unnamed.jpg --mock --out outputs
python tools/benchmark_ocr.py   # writes outputs/benchmark.json with CER/WER/mapping
```

### 4. Notebook
```bash
jupyter notebook notebooks/06_result_trail_demo.ipynb
```

### 5. Tests
```bash
pytest -q   # 12 passed: verification, pipeline mock, portal DB flows
```

---

## Portals and roles

| Portal | URL | Who | What | Guard |
|---|---|---|---|---|
| Voter | `/` and `/map` | anyone | search, map, directions, FAQs, published results | public |
| Official | `/official` | `official` role | register, apply for verification, submit EC8A with manual votes, geolocation and photo | `is_verified_official` must be true; PU is checked against verified `pu_code`; backend `require_verified_official` enforces it |
| Senior/Admin | `/admin` | `senior`, `admin` | pending verifications approve/reject, all submissions, review manual vs AI with checks, approve and publish | `require_roles("admin","senior")`; publish requires `admin` |

Demo logins: `admin@resulttrail.ng / Admin123!`, `senior@resulttrail.ng / Senior123!`. Register a new official at `/official` first.

---

## API surface

* `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
* `GET /api/polling-units`, `GET /api/polling-units/{code}`, `GET /api/polling-units/meta/states`, `GET /api/polling-units/meta/lgas`
* `POST /api/verification/apply`, `GET /api/verification/mine`, `GET /api/verification/pending`, `POST /api/verification/{id}/review`
* `POST /api/submissions` (multipart: `pu_code`, `manual_data` JSON, `image`, `lat/lng/accuracy`), `GET /api/submissions/mine`, `GET /api/submissions`, `GET /api/submissions/{id}`, `POST /api/submissions/{id}/review`, `POST /api/submissions/{id}/publish`
* `GET /api/public/results` (only `published`), `GET /api/public/faqs`, `GET /api/public/announcements`
* Legacy AI: `POST /api/results/upload` (file) and `GET /api/health`

See `app/routers/` and `docs/05_templates/API_REFERENCE_TEMPLATE.md`.

---

## Verification (in `src/ai4elections/verification.py`)

1. Party sum == total valid 2. Spoiled + rejected + total valid == total used 3. Unused + total used == issued 4. Accredited ≤ registered 5. Total used and valid ≤ accredited 6. Missing fields — each returns `pass/fail/unknown` with expected/actual.

---

## Deployment

Uploads need persistent storage. With SQLite for the demo, the DB file persists with the volume. For Render, mount a disk for `uploads` and `result_trail.db` and set `SECRET_KEY`. For Vercel, add Postgres and an S3 bucket and swap `DATABASE_URL`. Env template is `.env.example`. Do not commit `result_trail.db` or real official documents.

---

## Licences

Unless stated: code MIT, docs and synthetic data CC BY 4.0.

## Contact

Rise Networks — ai4elections.risenetworks.org
