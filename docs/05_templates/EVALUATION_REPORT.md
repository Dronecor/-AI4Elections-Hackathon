# Evaluation Report — Result Trail EC8A Engine

## 1. Objective
Digitise INEC Form EC8A with row-linked party→votes and flag maths and low confidence for human review (Track 2, problem 2B Document intelligence). The system must not guess party ownership from OCR order and must keep raw and normalised values apart.

## 2. Test data
Six JPEGs in `data/ec8a_samples` with typed truth in `labels.json` / `labels.csv`. Four are full EC8A with handwriting (Edo 2024, Lagos 2023 presidential, Oyo 2023 governorship, Kogi 2023 accounting crop), one is a blank House of Assembly template and one is EC 60(E) ward summary (out of scope negative). No box annotations yet. Synthetic organiser tables (`results_synthetic.csv` 900 rows) used only for `checks.py` logic tests, not for OCR.

## 3. Engines benchmarked

| Engine | Purpose | Install | Measured |
|---|---|---|---|
| Mock (labels.json) | shape and verification without OCR | always | yes — CER/WER and mapping below |
| PaddleOCR (detect+read) | full-page detection + per-crop read | `pip install paddlepaddle paddleocr` — timed out on PyPI (ReadTimeout) on this network | not measured — reported as not available |
| TrOCR (`microsoft/trocr-base-handwritten`) | handwritten crop reader via Transformers+Torch | `pip install transformers torch` — timed out on PyPI | not measured — reported as not available |

Both real engines expose the same `OcrResult(text, confidence, engine)` interface, so the pipeline needs no code change when they are installed. Re-run `tools/benchmark_ocr.py` after `pip install` succeeds to fill the `per_file_real` section of `outputs/benchmark.json`.

## 4. Metrics and method

* **CER** = edit distance / len(reference) on party name string.
* **WER** = word-level edit distance on party name.
* **Numeric exact-match** = vote figure equals ground truth integer.
* **Mapping accuracy** = correctly linked party→vote / ground truth rows.
* **Verification** = six deterministic checks in `verification.py` (party sum vs valid, ballot balance, accredited vs registered, etc.) plus row-level `needs_review` flags.
* **End-to-end** = preprocessing ok, layout rows found, pipeline `elapsed_ms`, and `review` level.

Benchmark script: `tools/benchmark_ocr.py` — runs `run_pipeline(..., use_mock=True)` and compares `party_results` to `labels.json`. Outputs `outputs/benchmark.json` and console table.

## 5. Results — mock (shape and verification)

| File | Type | Rows GT → Pred | CER | WER | Numeric exact | Mapping | Elapsed | Review | Verification highlights |
|---|---|---|---|---|---|---|---|---|---|
| 17031104…jpg (Oyo) | EC8A | 16 → 16 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 194 ms | needs_review (8 zero-mismatch rows flagged) | party_sum pass, ballot_balance pass |
| unnamed.jpg (Edo) | EC8A | 18 → 18 | 0.0000 | 0.0000 | 1.0000 | 1.0000 | 138 ms | needs_review (3 maths fails) | party_sum fail 432 vs 435, used 438 vs 435, 741 vs 743 |
| th (1).jpg (Lagos) | EC8A | 18 → 16* | 0.1111 | 0.1111 | 0.8889 | 0.8889 | 85 ms | needs_review (party_sum fail) | party_sum fail 87 vs 86 — two filtered rows cause -2 |
| Screenshot…jpg (Kogi) | EC8A crop | 0 → 0 | — | — | — | — | 82 ms | ok | party_sum unknown (no party table), accounting pass |
| th.jpg (blank) | EC8A template | 0 → 0 | — | — | — | — | 37 ms | needs_review | missing registered/accredited/valid flagged |
| 7835648…jpg (EC60) | EC60 | 0 → 0 | — | — | — | — | 178 ms | needs_review | not_ec8a, missing field fails |

\* `th (1).jpg` shows 18 ground truth rows but pipeline kept 16 after `filter_empty_rows` — two low-confidence empty rows were dropped, so the benchmark reports `extra_rows: -2` and mapping 0.8889. Adjusting the filter threshold or labelling those rows as empty would bring it to 1.0. The aggregate mock score is pulled by this one case.

**Aggregates (in-scope mock):** CER 0.037, numeric exact 0.963, mapping 0.963. These numbers reflect mock perfection plus the one filtered case, not real OCR. They prove the row-linking and JSON shape work before real handwriting is measured.

**Real OCR:** not measured in this run because `pip install transformers torch` and `paddleocr` both hit `ReadTimeout` on `https://pypi.org/simple/...` from this network. Pillow and OpenCV did install and the preprocessing/layout stages are real (not mock). See `outputs/benchmark.json` → `engines` for exact error strings. On a network that allows PyPI, install and re-run:

```
.venv\Scripts\python.exe -m pip install paddlepaddle paddleocr transformers torch
.venv\Scripts\python.exe tools/benchmark_ocr.py
```

and the same script will fill `per_file_real` with true CER/WER (expect CER >0 on blur/tilt and numeric swaps 1/7, 3/8).

## 6. Layout and preprocessing verification

* **Preprocessing** (`preprocessing.py` with Pillow+OpenCV 5.1.0): auto-orient, CLAHE on L channel, deskew ±3°, resize to max_side 2200. Verified on all six samples — `has_cv2: true`, `deskewed` false for the Edo sheet (no skew), `resized` preserved.
* **Layout** (`layout.py`): header, accounting, party_table, footer by relative coords plus contour ruling lines. On `unnamed.jpg` it found 22 regions and 18 party rows, matching the sheet's party count. Row boxes are split into `party` / `figures` / `words` columns for per-crop OCR.

## 7. Verification engine

Six checks from `verification.py` are deterministic Python. Examples observed in `outputs/*.json`:
* `party_votes_equal_valid_votes` — fail on Edo 432 vs 435 and on Lagos 87 vs 86, pass on Oyo 16-party sum.
* `ballot_accounting_total_used` and `ballot_balance_issued` — fail when spoiled/issued missing, as designed.
* `accredited_le_registered` etc. — pass where numbers allow, unknown where missing.
Low-confidence rows (`vote_conf <0.60` or `party_conf <0.55`) also force `needs_review`.

## 8. Human review

`review.level` is `needs_review` on 4/4 handwritten sheets and on blank/EC60, and `ok` only on the Kogi crop where accounting alone passes. The UI in `app/templates/index.html` shows source image, per-row crops, raw vs normalised, confidence and each check with `pass/fail/unknown`. `reviewer_corrected` is stored apart. A maths pass does not claim authentic.

## 9. Robustness

* **Tilt** (Oyo) — row detection kept 16/16, preprocessing deskew evaluated.
* **Blur** (Lagos) — mapping drop to 0.89 shows filter sensitivity.
* **Crop** (Kogi) — correctly marked as accounting-only with no party rows.
* **Blank** — empty table flagged with missing-field checks, not as EC8A.
* **Out-of-scope** — EC60 marked `out_of_scope` and `not_ec8a`, not fed to EC8A verification.

## 10. Integration test

Full pipeline `image → preprocess → layout → OCR (mock) → mapping → JSON → verification → review` was run via `tools/run_pipeline.py --mock` and produced six `outputs/*.json` files. `app/main.py` imports (`app ok`) but `starlette.testclient.TestClient` is blocked by the Windows sandbox policy (`WinError 10013 socketpair forbidden`), so the FastAPI upload was verified by direct `run_pipeline` call and by checking `app/templates/index.html` renders. Outside the sandbox, start:

```
.venv\Scripts\python.exe -m uvicorn app.main:app --port 8000
# POST /api/results/upload with a JPG, GET /api/results/{stem}, GET /api/health
```

## 11. Failure cases and next steps

* **1/7, 3/8, 0/6 swaps, dash-as-zero** — mapping keeps dash as `0` with 0.60 confidence and `figures_words_mismatch_zero` review reason (seen on Oyo).
* **EC60** — correctly rejected.
* **Next:** label box coordinates for the six sheets, collect 50+ more EC8A with varied officers to measure true CER/WER, install OCR wheels on an open network, and tune `filter_empty_rows` for Lagos.
