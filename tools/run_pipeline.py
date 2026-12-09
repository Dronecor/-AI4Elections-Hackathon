"""CLI to run the Result Trail pipeline on local EC8A images.
Use mock mode when OCR engines are not installed — it pulls truth from
data/ec8a_samples/labels.json so the JSON shape and verification can still
be shown.  Real OCR path is auto-selected when PaddleOCR is present.
"""
import sys
from pathlib import Path

# Ensure src on path for direct python tools/run_pipeline.py calls
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai4elections.pipeline import run_pipeline, save_json

def main():
    import argparse
    ap = argparse.ArgumentParser(description="Result Trail — EC8A image to JSON")
    ap.add_argument("images", nargs="*", help="Image files (jpg/png). Default: all in data/ec8a_samples")
    ap.add_argument("--mock", action="store_true", help="Force mock from labels.json (no OCR install needed)")
    ap.add_argument("--out", default="outputs", help="Output dir for JSON results")
    ap.add_argument("--engine", choices=["paddle", "trocr", "mock"], default="mock")
    args = ap.parse_args()

    if not args.images:
        base = Path("data/ec8a_samples")
        args.images = sorted(str(p) for p in base.glob("*.jpg")) + sorted(str(p) for p in base.glob("*.png"))
        if not args.images:
            print("No images found in data/ec8a_samples")
            return 1

    outdir = Path(args.out)
    outdir.mkdir(parents=True, exist_ok=True)

    # Try to build a real engine unless forced mock
    engine = None
    use_mock = args.engine == "mock" or args.mock
    if not use_mock:
        try:
            from ai4elections.ocr import get_engine
            engine = get_engine(preferred=args.engine)
            print(f"OCR engine: {engine.name}")
        except Exception as e:
            print(f"Real OCR not available ({e}) — falling back to mock")
            use_mock = True

    for img in args.images:
        p = Path(img)
        if not p.exists():
            print(f"skip missing {p}")
            continue
        print(f"\n-> {p}")
        res = run_pipeline(p, ocr_engine=engine, use_mock=use_mock)
        dst = outdir / f"{p.stem}.json"
        save_json(res, dst)
        # Short summary
        print(f"  type={res.document_type} rows={len(res.party_results)} review={res.review.level} reasons={res.review.reasons}")
        for c in res.verification:
            if c.status != "pass":
                print(f"  check {c.check}: {c.status} — {c.message} exp={c.expected} act={c.actual}")
        print(f"  saved {dst}")

    print(f"\nDone. JSON in {outdir.resolve()}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
