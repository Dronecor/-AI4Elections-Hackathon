"""OCR wrappers for EC8A.
Primary: PaddleOCR detection+recognition (CPU, boxes and text).
Fallback: TrOCR via transformers for cropped cells when PaddleOCR missing.
All wrappers preserve raw text and per-field confidence and never silently correct.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Dict, Any, List, Tuple
from pathlib import Path
import re

@dataclass
class OcrResult:
    text: str
    confidence: float
    engine: str
    raw: Dict[str, Any]

NUM_RE = re.compile(r"[0-9]+")
PARTY_CANON = {
    "A": "A", "AA": "AA", "AAC": "AAC", "ADC": "ADC", "ADP": "ADP", "APC": "APC",
    "APGA": "APGA", "APM": "APM", "APP": "APP", "BP": "BP", "LP": "LP",
    "NNPP": "NNPP", "NRM": "NRM", "PDP": "PDP", "PRP": "PRP", "SDP": "SDP",
    "YPP": "YPP", "ZLP": "ZLP", "NNP": "NNPP", "APC ": "APC",
}

def normalise_party(raw: str) -> Tuple[Optional[str], float]:
    if raw is None:
        return None, 0.0
    t = raw.strip().upper().replace(".", "").replace(",", "").strip()
    if not t:
        return None, 0.0
    # Direct hit
    if t in PARTY_CANON:
        return PARTY_CANON[t], 0.98
    # Edit-distance one fallback but low confidence (drawn, not forced)
    best, bd = None, 99
    for k in PARTY_CANON:
        # simple distance
        d = _edit_distance(t, k)
        if d < bd:
            best, bd = PARTY_CANON[k], d
    if bd == 1 and len(t) >= 2:
        return best, 0.55
    return t, 0.45

def _edit_distance(a: str, b: str) -> int:
    m, n = len(a), len(b)
    dp = list(range(n+1))
    for i in range(1, m+1):
        ndp = [i] + [0]*n
        for j in range(1, n+1):
            cost = 0 if a[i-1]==b[j-1] else 1
            ndp[j] = min(dp[j]+1, ndp[j-1]+1, dp[j-1]+cost)
        dp = ndp
    return dp[n]

def parse_int(raw: str) -> Tuple[Optional[int], float]:
    if raw is None:
        return None, 0.0
    t = raw.strip().replace(",", "").replace(" ", "")
    # Keep only digits; handwritten often has dash for zero → treat - as 0
    if t in {"-", "—", "–", "—", ""}:
        return 0, 0.60
    m = NUM_RE.search(t)
    if not m:
        return None, 0.35
    try:
        v = int(m.group(0))
        return v, 0.90 if m.group(0) == t else 0.70
    except Exception:
        return None, 0.35

class OcrEngine:
    name: str = "base"

    def read_crops(self, crops) -> List[OcrResult]:
        raise NotImplementedError

    def read_image(self, image) -> List[Dict[str, Any]]:
        raise NotImplementedError

class PaddleOcrEngine(OcrEngine):
    name = "paddleocr"
    def __init__(self, lang: str = "en", use_angle_cls: bool = True):
        try:
            from paddleocr import PaddleOCR  # type: ignore
        except Exception as e:
            raise RuntimeError(f"PaddleOCR not installed: {e}. pip install paddleocr paddlepaddle")
        self.ocr = PaddleOCR(use_angle_cls=use_angle_cls, lang=lang, show_log=False)

    def read_crops(self, crops):
        out = []
        for im in crops:
            res = self.ocr.ocr(im, cls=True)
            if not res or not res[0]:
                out.append(OcrResult(text="", confidence=0.0, engine=self.name, raw={}))
                continue
            # res[0] is list of [box, (text, conf)]
            texts = [(t, float(c)) for _, (t, c) in res[0]]
            # Join with space; confidence as min (worst char dominates review flag)
            txt = " ".join(t for t,_ in texts)
            conf = min(c for _,c in texts) if texts else 0.0
            out.append(OcrResult(text=txt, confidence=conf, engine=self.name, raw={"lines": texts}))
        return out

    def read_image(self, image):
        # image is path or ndarray
        res = self.ocr.ocr(image, cls=True)
        flat = []
        if res and res[0]:
            for box, (txt, conf) in res[0]:
                flat.append({"box": box, "text": txt, "confidence": float(conf)})
        return flat

class TrOcrEngine(OcrEngine):
    name = "trocr"
    def __init__(self, model: str = "microsoft/trocr-base-handwritten"):
        try:
            from transformers import TrOCRProcessor, VisionEncoderDecoderModel  # type: ignore
            from PIL import Image  # type: ignore
            import torch  # type: ignore
        except Exception as e:
            raise RuntimeError(f"TrOCR deps missing: {e}. pip install transformers torch Pillow")
        from transformers import TrOCRProcessor, VisionEncoderDecoderModel
        self.processor = TrOCRProcessor.from_pretrained(model)
        self.model = VisionEncoderDecoderModel.from_pretrained(model)
        import torch
        self.torch = torch
        self.model.eval()

    def read_crops(self, crops):
        out = []
        for im in crops:
            # im is PIL image
            pixel_values = self.processor(images=im, return_tensors="pt").pixel_values
            with self.torch.no_grad():
                ids = self.model.generate(pixel_values, max_length=24)
            text = self.processor.batch_decode(ids, skip_special_tokens=True)[0].strip()
            # TrOCR gives no per-token confidence in generate; use 0.6 as pending and rely on verification
            out.append(OcrResult(text=text, confidence=0.60, engine=self.name, raw={"model": "trocr-base-handwritten"}))
        return out

    def read_image(self, image):
        raise NotImplementedError("TrOCR is crop-only; use PaddleOCR for full-page detection")

def get_engine(preferred: str = "paddle") -> OcrEngine:
    if preferred == "paddle":
        try:
            return PaddleOcrEngine()
        except Exception:
            try:
                return TrOcrEngine()
            except Exception as e:
                raise RuntimeError(f"No OCR engine available: {e}")
    if preferred == "trocr":
        return TrOcrEngine()
    return PaddleOcrEngine()

def mock_ocr_from_labels(file_stem: str) -> Dict[str, Any]:
    """Fallback when no OCR libs are installed: returns labelled truth for demo.
    Use only when engines are unavailable and for the bundled six samples.
    """
    import json
    from pathlib import Path
    p = Path("data/ec8a_samples/labels.json")
    if not p.exists():
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    for s in data["samples"]:
        if s["file"] == file_stem or Path(s["file"]).stem == Path(file_stem).stem:
            return s
    return {}
