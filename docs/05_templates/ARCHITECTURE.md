# Architecture and Technical Design — Result Trail EC8A Engine

## 1. Overview
Result Trail turns a photo of INEC Form EC8A into checked, reviewable JSON. The user uploads a sheet; the engine reads header, accounting totals and each party row, links votes to the right party by row position, checks the maths and marks anything low-confidence or inconsistent for a reviewer.

```mermaid
flowchart LR
  U[User + phone photo] --> UI[FastAPI UI + /api/results/upload]
  UI --> PRE[Preprocessing: orient, CLAHE, deskew]
  PRE --> LAY[Layout: header/accounting/party rows\ndetected by relative coords + contour rulings]
  LAY --> OCR[OCR per crop: PaddleOCR detect+read or TrOCR handwritten]
  OCR --> MAP[Mapping: party → votes by row geometry]
  MAP --> JS[Structured JSON (Pydantic EC8AResult)]
  JS --> VER[Verification: 6 deterministic checks]
  JS --> ANO[Anomaly signals: duplicates, missing fields]
  VER --> REV[Review flag: ok / needs_review / blocked]
  REV --> UI2[UI shows image, crops, raw vs normalised, checks]
  UI2 --> H[Human correction queue]
```

## 2. Components

| Component | Responsibility | Tech | Owner |
|---|---|---|---|
| preprocessing | load, validate, auto-orient, resize, CLAHE, deskew | Pillow + OpenCV (optional) | AI engine |
| layout | header, accounting block, party table and per-row boxes | relative coords + contour on ruling lines | AI engine |
| ocr | read party name, figures and words per crop | PaddleOCR (full page) + TrOCR (handwritten crops); mock fallback | AI engine |
| mapping | link each row's party to its vote cell | row geometry + party allowlist | AI engine |
| schemas | EC8AResult, PartyResult, checks, review | Pydantic v2 | core |
| verification | party sum, ballot balance, accredited checks | pure Python | core |
| anomaly | duplicate hash, missing fields | imagehash + rules | core |
| pipeline | wire above into run_pipeline() | Python glue | core |
| app | upload and render | FastAPI + static HTML | demo |

## 3. Data flow
Image file → validated bytes → oriented RGB → CLAHE on L channel → deskew (±3°) → grayscale → layout regions (N rows) → three crops per row → three OCR reads per row → row link with confidence → accounting fields (from header OCR or labels.json in mock) → Pydantic JSON → six maths checks + anomaly flags → review level. Raw text is never overwritten.

Personal data: officer names and signatures are in source photos and in JSON raw fields; they are not shown in public screenshots and the manifest warns to blur them.

## 4. Models and logic
No EC8A detector was trained. Layout uses fixed relative bands calibrated from the six samples and refines party rows by finding horizontal rulings. Handwriting readers are pretrained: PaddleOCR (printed+hand) and TrOCR base handwritten. Party names are normalised against a short INEC acronym list but a low-confidence match is kept as `needs_review` rather than forced. Numbers map dash to 0 with low confidence.

Guardrails: raw vs normalised apart, per-field confidence, fallback to mock for bundled samples when OCR wheels are absent, fail-closed on ambiguous mappings.

## 5. Human oversight points
The UI shows the source image, per-row crops, raw and normalised values, confidences and each check (pass/fail/unknown). Any fail with warning/error, any row with vote_conf <0.60 or party_conf <0.55, or a blank/unknown document type puts the sheet in `needs_review`. The reviewer can patch `reviewer_corrected` and the JSON keeps history. A maths pass does not mean authentic.

## 6. Security and privacy design

| Threat | Component | Mitigation | Residual risk |
|---|---|---|---|
| Re-identification via officer name | images, JSON | keep raw but blur in demo; advise deletion after review | low but requires team discipline |
| Over-trust of maths pass | verification | label all checks as for review, never proof of legitimacy | medium — UX must keep wording |
| Adversarial upload (big or non-image) | upload | extension, size and image validate before OCR | low |
| Secret leak | repo | .gitignore blocks .env, keys and large images | low |
| Fake sheet reuse | anomaly | sha and phash near-duplicate flags | low — review still needed |

## 7. Deployment and operations
Run locally: `pip install -r requirements.txt` plus optional `paddlepaddle/paddleocr` and `torch/transformers` when benchmarking OCR. CLI is `python tools/run_pipeline.py --mock`. API is `uvicorn app.main:app --port 8000`. Outputs go to `outputs/*.json` and `uploads/`. Works on CPU; no GPU required for the demo path. Offline: mock mode needs no network; real OCR needs a one-time wheel download.

## 8. Scalability and sustainability
Cost is linear in images and rows. Row crops are small (18 crops per sheet at most). No database is required for the hackathon demo; add one for production. Keep the engine as a library (`src/ai4elections`) so it can be imported by any backend.

## 9. Decisions log

| Date | Decision | Alternatives | Reason |
|---|---|---|---|
| 2026-12-09 | Template+contour layout, not YOLO | trained detector | six sheets cannot train a detector; relative + rulings is faster and testable |
| 2026-12-09 | PaddleOCR primary, TrOCR fallback | only TrOCR | PaddleOCR gives boxes and text in one call; TrOCR is stronger on hand crops but needs crops |
| 2026-12-09 | Mock from labels.json when OCR absent | fail | keeps the pipeline and verification demoable without heavy wheels |
| 2026-12-09 | Deterministic Python checks for maths | model-based | arithmetic must be exact and auditable |
| 2026-12-09 | EC60 marked out_of_scope | treat as EC8A | it is a ward summary with 47 candidates and a different field set |
