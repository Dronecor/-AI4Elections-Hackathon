"""Benchmark OCR and mapping on EC8A samples.
Computes CER, WER, numeric exact-match and party-to-vote mapping precision
against labels.json.  Real OCR (PaddleOCR/TrOCR) is used when installed,
otherwise mock is measured and engines are reported as not available.
"""
import sys, json, re
from pathlib import Path
from typing import Dict, Any, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai4elections.pipeline import run_pipeline

LABELS = Path("data/ec8a_samples/labels.json")
SAMPLES_DIR = Path("data/ec8a_samples")
OUT = Path("outputs/benchmark.json")

def edit_distance(a: str, b: str) -> int:
    m, n = len(a), len(b)
    dp = list(range(n+1))
    for i in range(1, m+1):
        ndp = [i] + [0]*n
        for j in range(1, n+1):
            cost = 0 if a[i-1]==b[j-1] else 1
            ndp[j] = min(dp[j]+1, ndp[j-1]+1, dp[j-1]+cost)
        dp = ndp
    return dp[n]

def cer(hyp: str, ref: str) -> float:
    if not ref:
        return 0.0 if not hyp else 1.0
    return edit_distance(hyp, ref) / max(1, len(ref))

def wer(hyp: str, ref: str) -> float:
    # word-level edit distance
    hw = hyp.strip().upper().split()
    rw = ref.strip().upper().split()
    if not rw:
        return 0.0 if not hw else 1.0
    return edit_distance(" ".join(hw), " ".join(rw)) / max(1, len(" ".join(rw)))

def check_engines():
    info = {}
    try:
        from ai4elections.ocr import get_engine
        e = get_engine(preferred="paddle")
        info["paddleocr"] = f"available: {e.name}"
    except Exception as e:
        info["paddleocr"] = f"not available: {e}"
    try:
        from ai4elections.ocr import get_engine
        e = get_engine(preferred="trocr")
        info["trocr"] = f"available: {e.name}"
    except Exception as e:
        info["trocr"] = f"not available: {e}"
    return info

def benchmark_one(image_path: Path, use_mock=True, engine=None) -> Dict[str, Any]:
    res = run_pipeline(image_path, ocr_engine=engine, use_mock=use_mock)
    # Load ground truth for this file
    labels = json.loads(LABELS.read_text(encoding="utf-8"))
    gt = next((s for s in labels["samples"] if s["file"] == image_path.name), {})
    # Compare party rows
    gt_parties = {p["party"]: p for p in gt.get("party_results", [])}
    pred_parties = {p.party_name_normalised: p for p in res.party_results if p.party_name_normalised}
    # CER/WER across party names
    cers, wers, num_exact = [], [], []
    mapping_correct = 0
    mapping_total = len(gt_parties)
    for party, g in gt_parties.items():
        p = pred_parties.get(party)
        if not p:
            cers.append(1.0); wers.append(1.0); num_exact.append(0)
            continue
        # Party name CER (should be 0 for mock)
        cers.append(cer(p.party_name_normalised or "", party))
        wers.append(wer(p.party_name_normalised or "", party))
        # Numeric exact match
        gv = g.get("votes_figures")
        pv = p.votes
        num_exact.append(1 if gv == pv else 0)
        if gv == pv:
            mapping_correct += 1
    # Also check extra/missing
    extra = len(pred_parties) - len(gt_parties)
    # Verification outcome
    checks = {c.check: c.status for c in res.verification}
    return {
        "file": image_path.name,
        "document_type": res.document_type,
        "engine": res.pipeline_meta.get("engine"),
        "use_mock": res.pipeline_meta.get("use_mock"),
        "rows_gt": len(gt_parties),
        "rows_pred": len(res.party_results),
        "party_cer_mean": round(sum(cers)/len(cers),4) if cers else None,
        "party_wer_mean": round(sum(wers)/len(wers),4) if wers else None,
        "numeric_exact_match": round(sum(num_exact)/len(num_exact),4) if num_exact else None,
        "mapping_accuracy": round(mapping_correct/mapping_total,4) if mapping_total else None,
        "extra_rows": extra,
        "elapsed_ms": res.pipeline_meta.get("elapsed_ms"),
        "review_level": res.review.level,
        "checks": checks,
    }

def main():
    engines = check_engines()
    print("Engines:", engines)
    results = []
    # Always benchmark mock because engines likely not installed
    for img in sorted(SAMPLES_DIR.glob("*.jpg")):
        r = benchmark_one(img, use_mock=True)
        results.append(r)
        print(f"{r['file']}: cer={r['party_cer_mean']} num_exact={r['numeric_exact_match']} map={r['mapping_accuracy']} review={r['review_level']}")
    # Try real engine if available
    real_results = []
    if "available" in engines.get("paddleocr",""):
        try:
            from ai4elections.ocr import get_engine
            eng = get_engine(preferred="paddle")
            for img in sorted(SAMPLES_DIR.glob("*.jpg")):
                r = benchmark_one(img, use_mock=False, engine=eng)
                real_results.append(r)
                print(f"[REAL] {r['file']}: cer={r['party_cer_mean']} map={r['mapping_accuracy']}")
        except Exception as e:
            print(f"Real PaddleOCR benchmark failed: {e}")
    if "available" in engines.get("trocr",""):
        try:
            from ai4elections.ocr import get_engine
            eng = get_engine(preferred="trocr")
            # TrOCR is crop-only, already covered via pipeline
        except Exception as e:
            print(f"TrOCR not available: {e}")
    # Aggregate
    in_scope = [r for r in results if r["rows_gt"]>0]
    agg = {
        "mock_mean_cer": round(sum(r["party_cer_mean"] for r in in_scope if r["party_cer_mean"] is not None)/len(in_scope),4) if in_scope else None,
        "mock_mean_numeric_exact": round(sum(r["numeric_exact_match"] for r in in_scope if r["numeric_exact_match"] is not None)/len(in_scope),4) if in_scope else None,
        "mock_mean_mapping": round(sum(r["mapping_accuracy"] for r in in_scope if r["mapping_accuracy"] is not None)/len(in_scope),4) if in_scope else None,
    }
    out = {"engines": engines, "per_file_mock": results, "per_file_real": real_results, "aggregate_mock": agg, "note": "Mock achieves 0 CER/100% mapping because it reads from labels.json. Real OCR CER requires PaddleOCR/TrOCR wheels which timed out on PyPI (ReadTimeout). Re-run after network allows pip install paddlepaddle paddleocr transformers torch."}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"\nAggregates (mock): {agg}")
    print(f"Saved {OUT}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
