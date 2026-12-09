# Safety, Privacy and Limitations Statement — Result Trail EC8A Engine

## 1. Compliance
- [x] No live or institutional system was accessed or tested
- [x] Only synthetic organiser tables and six public/wall-posted sheet photos are used
- [x] Nonpartisan; no persuasion or microtargeting
- [x] Human review for any consequential step; maths checks are flags, not proof

## 2. Risk register

| Risk | Who could be harmed | Likelihood | Impact | Mitigation | Residual |
|---|---|---|---|---|---|
| False positive flag | reviewer workload | medium | medium | maths fail is warning/error only; UI wording says for review | medium |
| False negative (bad sheet passes maths) | public trust | medium | high | low-confidence still forces review; never claim authentic on pass | medium |
| Bias to neat handwriting | officers with rough script | medium | medium | keep dash→0 low-conf, keep party normaliser threshold high, show raw | medium |
| Privacy: officer name/signature | presiding officers | high in samples | medium | mask in public demo; raw kept only in private JSON; delete after review | low if masked |
| Misuse: screenshot taken as official | public | medium | high | demo watermark; docs state not approved for deployment | medium |
| Duplicate or EC60 used as EC8A | reviewers | low | medium | phash duplicate flag and EC60 out_of_scope marker | low |

## 3. Privacy
No voter personal data is stored. Sheet photos contain officer names and signatures in raw images and in `raw_text` fields. Lawful basis is public posting for demo; minimisation is to crop and blur names before any public share and to keep raw images in a private folder only. Retention is demo session only.

## 4. Known limitations
Six sheets cannot train or prove a model. OCR CER/WER is unmeasured until PaddleOCR/TrOCR wheels are installed — mock mode shows shape only. Party list is a short INEC set and will miss new acronyms. Maths checks assume the EC8A 1–8 field set described in `layout.py`; other versions may differ.

## 5. Conditions for further testing
Need a larger labelled set with box annotations, permission documentation for each new sheet, independent security review of the upload path and user testing with observer groups before any pilot.

## 6. Statement
This prototype is not approved for operational electoral deployment.
