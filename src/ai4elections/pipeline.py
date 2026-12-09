"""End-to-end pipeline: EC8A image → meta → OCR → mapping → JSON → verification.
Each stage is independently testable and returns the same JSON shape so
the frontend can always render raw, normalised and review data.
"""
from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, Optional, List
import time
import json

from .preprocessing import preprocess, PreprocessConfig, to_grayscale_array
from .layout import detect_layout, row_columns, header_fields_bbox, accounting_fields_bbox
from .schemas import EC8AResult, PollingUnit, FieldReading, BoundingBox, PartyResult, ReviewItem
from .verification import verify, needs_human_review
from .anomaly import check_missing_fields
from .mapping import map_party_rows, filter_empty_rows

try:
    from PIL import Image  # type: ignore
    HAS_PIL = True
except Exception:
    HAS_PIL = False

def _bbox_to_dict(b: BoundingBox) -> Dict[str, Any]:
    return {"x": b.x, "y": b.y, "w": b.w, "h": b.h}

def run_pipeline(
    image_path: Path,
    ocr_engine: Optional[Any] = None,
    use_mock: bool = False,
) -> EC8AResult:
    t0 = time.time()
    image_path = Path(image_path)
    stem = image_path.stem

    # 1. Preprocess
    cfg = PreprocessConfig()
    prep = preprocess(image_path, cfg)
    im = prep.image
    meta = prep.meta
    W, H = im.size if hasattr(im, "size") else (meta.get("resized", [0,0]))
    if isinstance(W, tuple):
        W, H = W

    # 2. Layout
    gray = to_grayscale_array(im)
    regions = detect_layout(im, gray)
    # Split rows
    row_regs = [r for r in regions if r.kind == "party_row"]

    # 3. OCR — crops
    # Build crops for party, figures, words per row
    ocr_results: Dict[str, List[Any]] = {"party": [], "figures": [], "words": []}
    use_mock_flag = False
    if use_mock or ocr_engine is None:
        # Mock mode: pull from labels.json for bundled samples
        from .ocr import mock_ocr_from_labels, OcrResult
        sample = mock_ocr_from_labels(image_path.name)
        # Synthesize per-row OCR from labelled truth when no engine
        pr = sample.get("party_results", [])
        # If sample is accounting-only or blank, just fill empty
        if pr:
            for r in pr:
                ocr_results["party"].append(OcrResult(text=r.get("party",""), confidence=0.96, engine="mock", raw=r))
                ocr_results["figures"].append(OcrResult(text=str(r.get("votes_figures","")), confidence=0.95, engine="mock", raw=r))
                ocr_results["words"].append(OcrResult(text=r.get("votes_words",""), confidence=0.90, engine="mock", raw=r))
            # Pad to match detected rows
            while len(ocr_results["party"]) < len(row_regs):
                ocr_results["party"].append(OcrResult(text="", confidence=0.0, engine="mock", raw={}))
                ocr_results["figures"].append(OcrResult(text="", confidence=0.0, engine="mock", raw={}))
                ocr_results["words"].append(OcrResult(text="", confidence=0.0, engine="mock", raw={}))
            use_mock_flag = True
            sample_meta = sample
        else:
            # No party truth — keep empty to test empty/template path
            from .ocr import OcrResult as _OcrResult
            ocr_results = {"party": [_OcrResult(text="", confidence=0.0, engine="mock", raw={}) for _ in row_regs],
                           "figures": [_OcrResult(text="", confidence=0.0, engine="mock", raw={}) for _ in row_regs],
                           "words": [_OcrResult(text="", confidence=0.0, engine="mock", raw={}) for _ in row_regs]}
            sample_meta = sample
            use_mock_flag = True
    else:
        # Real engine: crop and read
        from .ocr import OcrResult  # type: ignore
        pil_crops_p, pil_crops_f, pil_crops_w = [], [], []
        for r in row_regs:
            cols = row_columns(r.bbox)
            for key, col in [("party", cols["party"]), ("figures", cols["figures"]), ("words", cols["words"])]:
                # clamp
                x1 = max(0, col.x); y1 = max(0, col.y)
                x2 = min(W, col.x+col.w); y2 = min(H, col.y+col.h)
                if x2 <= x1 or y2 <= y1:
                    crop = Image.new("RGB", (60, 20), (255,255,255))
                else:
                    crop = im.crop((x1, y1, x2, y2))
                if key == "party":
                    pil_crops_p.append(crop)
                elif key == "figures":
                    pil_crops_f.append(crop)
                else:
                    pil_crops_w.append(crop)
        ocr_results["party"] = ocr_engine.read_crops(pil_crops_p)
        ocr_results["figures"] = ocr_engine.read_crops(pil_crops_f)
        ocr_results["words"] = ocr_engine.read_crops(pil_crops_w)
        sample_meta = {}

    # 4. Mapping
    party_results = map_party_rows(row_regs, ocr_results)
    party_results = filter_empty_rows(party_results)

    # 5. Accounting and header — mock or OCR
    pu = PollingUnit()
    accounting: Dict[str, FieldReading] = {}
    # Field names for verification map
    field_keys = ["registered", "accredited", "issued", "unused", "spoiled", "rejected", "total_valid", "total_used"]
    if use_mock_flag and sample_meta:
        f = sample_meta.get("fields", {})
        # Map sample keys to accounting slots
        mapping = {"registered_voters": "registered", "accredited_voters": "accredited", "ballot_papers_issued": "issued",
                   "unused_ballot_papers": "unused", "spoiled_ballot_papers": "spoiled", "rejected_ballots": "rejected",
                   "rejected_votes": "rejected", "total_valid_votes": "total_valid", "total_used_ballot_papers": "total_used"}
        for k, v in f.items():
            slot = mapping.get(k, k)
            if slot in field_keys or slot in mapping.values():
                accounting[slot] = FieldReading(field_name=slot, raw_text=str(v), normalised=v, confidence=0.92, needs_review=False)
        pu.state = sample_meta.get("state")
        pu.lga = sample_meta.get("lga")
        pu.registration_area = sample_meta.get("registration_area")
        pu.polling_unit_name = sample_meta.get("polling_unit")
        pu.state_code = sample_meta.get("code_state")
        pu.lga_code = sample_meta.get("code_lga")
        pu.ra_code = sample_meta.get("code_ra")
        pu.pu_code = sample_meta.get("code_pu")
        pu.serial = sample_meta.get("serial")
    else:
        # Minimal stub — header OCR would go here with full-page engine
        for k in field_keys:
            accounting[k] = FieldReading(field_name=k, raw_text=None, normalised=None, confidence=None, needs_review=True)

    # 6. Structured result
    # Document type heuristic: if EC60 marker or >30 parties
    doc_type = "EC8A"
    if use_mock_flag and sample_meta.get("form_type") == "EC 60(E)":
        doc_type = "EC60"
    elif len(party_results) > 30:
        doc_type = "EC60"

    # 7. Verification
    verif_input = {
        "accounting": {k: {"normalised": v.normalised} for k, v in accounting.items()},
        "party_results": [{"votes": p.votes} for p in party_results],
    }
    checks = verify(verif_input)
    anomalies = check_missing_fields({"polling_unit": pu.model_dump() if hasattr(pu, "model_dump") else pu.__dict__, "accounting": verif_input["accounting"], "party_results": verif_input["party_results"]})

    low_conf = sum(1 for p in party_results if p.needs_review)
    review_needed = needs_human_review(checks, low_conf) or any(p.needs_review for p in party_results) or doc_type != "EC8A"
    reasons = []
    for c in checks:
        if c.status == "fail":
            reasons.append(c.check)
    for p in party_results:
        if p.needs_review and p.review_reason:
            reasons.append(f"row_{p.s_n}_{p.review_reason}")
    if doc_type == "EC60":
        reasons.append("not_ec8a")

    result = EC8AResult(
        document_type=doc_type,  # type: ignore
        source_image=str(image_path),
        polling_unit=pu,
        accounting=accounting,
        party_results=party_results,
        verification=checks,
        anomalies=anomalies,
        review=ReviewItem(level="needs_review" if review_needed else "ok", reasons=reasons),
        pipeline_meta={
            "preprocess": meta,
            "layout_regions": len(regions),
            "party_rows_detected": len(row_regs),
            "party_rows_kept": len(party_results),
            "engine": ocr_results["party"][0].engine if ocr_results["party"] else "none",
            "use_mock": use_mock_flag,
            "elapsed_ms": int((time.time()-t0)*1000),
        },
    )
    return result

def save_json(result: EC8AResult, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    # Pydantic v2
    try:
        txt = result.model_dump_json(indent=2)
    except Exception:
        txt = result.json(indent=2)  # type: ignore
    out.write_text(txt, encoding="utf-8")
    return out
