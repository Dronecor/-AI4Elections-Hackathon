# Evaluation Report: Result Trail — EC8A Engine (fill after OCR wheels installed)

1. **Objective:** digitise EC8A with row-linked party→votes and flag maths and low confidence for review (Track 2 2B).

2. **Test data:** six JPEGs in `data/ec8a_samples` with `labels.json` truth (four handwritten, one crop, one blank, one EC60 negative). Synthetic organiser tables used only for check logic, not for OCR training. State split: Edo, Lagos, Oyo, Kogi.

3. **Baselines:** mock mode (no OCR, reads from labels.json) shows the JSON and maths shape; PaddleOCR and TrOCR are scored against the same six after install.

4. **Results:** report per sample — preprocessing ok, rows found, party precision/recall, vote exact match, party_sum vs valid pass/fail with expected/actual. Use the JSON in `outputs/*.json` after `python tools/run_pipeline.py`.

5. **Human-in-the-loop:** count of `needs_review` rows per sheet and per 1,000 fields; reviewer correction path in the UI.

6. **Robustness:** tilt (Oyo), blur (Lagos), crop (Kogi), blank (template) and out-of-scope (EC60).

7. **Usability:** at least two observers walk through upload → review → correction; note time and wording.

8. **Failure cases:** list where 1/7 or 3/8 or dash→0 fails and what was tried.

9. **Reproducibility:** `pip install -r requirements.txt`, `python tools/run_pipeline.py --mock`, or `uvicorn app.main:app`. State whether `--mock` or real OCR was used.

10. **Next steps:** larger labelled set with boxes before any pilot.
