# Model / System Card: Result Trail — EC8A Engine

## Summary
EC8A sheet to structured JSON: clean, find header/accounting/party rows, OCR crops, link party→votes by row, validate maths, flag review. Two OCR paths: PaddleOCR (detect+read, CPU) and TrOCR handwritten (crop reader). Deterministic Python checks for arithmetic. Mock mode uses `labels.json` for the six bundled samples when OCR libs are not installed.

## Intended use
Observer and review teams digitising polling-unit results for human checking. Outputs are flags and JSON for a review queue. Out of scope: declaring winners, fraud proof, auto-publishing.

## Training and data
No EC8A detector was trained because six sheets cannot train one. Layout uses relative coordinates + contour ruling lines. Handwriting readers are off-the-shelf pretrained weights (PaddleOCR en and microsoft/trocr-base-handwritten). Synthetic organiser data (`results_synthetic.csv` 900 rows) was used only to test the check functions, not OCR. Real sheet data: six JPEGs in `data/ec8a_samples` with hand labels in `labels.json` (four handwritten full sheets, one crop, one blank, one EC60 negative sample). No personal voter data is stored.

## Evaluation
Evaluation on the six samples in mock mode covers JSON shape, row linking and maths checks, not true OCR accuracy. OCR CER/WER and mapping precision must be measured after PaddleOCR is installed and the sheets are re-run. See `tests/test_pipeline_mock.py`.

| Slice | n | Note |
|---|---|---|
| Full EC8A handwritten (Edo, Lagos, Oyo) | 3 | Row count and party names checked; maths on known totals |
| Cropped header only | 1 | Accounting only; party table missing is flagged |
| Blank template | 1 | No rows kept; empty table flagged |
| EC60 negative | 1 | Marked out_of_scope |

Leakage: mock reads from `labels.json`, so end-to-end mock is not a measure of OCR. Report real OCR scores separately once engines run.

## Error analysis
Typical fails: 1/7 swap, 3/8 swap, dash-as-zero, blurred stamp over words, tilt. Party list normaliser keeps low confidence as review rather than guessing.

## Fairness and bias
Handwriting varies by officer; vertical phone shots tilt. The six samples cover only three states and one blank, so coverage is thin.

## Uncertainty and abstention
Per field confidence from OCR (PaddleOCR box conf, TrOCR 0.60 placeholder) plus mapping conf. Thresholds: vote_conf <0.60 or party_conf <0.55 → needs_review. Any maths fail → needs_review.

## Human oversight
UI shows image, crops, raw, normalised, confidence and checks. Reviewer can correct votes and party; corrected value is stored apart. History is kept in JSON. System never auto-approves.

## Ethical and legal
Only synthetic or public/wall-posted sheets are used. Officer names visible in source images are not displayed in public screenshots. Nonpartisan, no persuasion, no live system access.

## Maintenance
Pin deps in `requirements.txt`. Log engine name and `use_mock` in `pipeline_meta`. Retrain or fine-tune only when a larger labelled set exists.
