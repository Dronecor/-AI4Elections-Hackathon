"""Image ingestion and preprocessing for EC8A.
Uses Pillow as the base and OpenCV when present. Never over-process.
Exposes pure functions that are independently testable.
"""
from __future__ import annotations
from pathlib import Path
from dataclasses import dataclass
from typing import Tuple, Optional, Dict, Any
import io
import math

try:
    import cv2  # type: ignore
    HAS_CV2 = True
except Exception:
    HAS_CV2 = False

try:
    from PIL import Image, ImageOps, ImageEnhance, ExifTags  # type: ignore
    HAS_PIL = True
except Exception:
    HAS_PIL = False

import numpy as np

VALID_EXTS = {".jpg", ".jpeg", ".png", ".tiff", ".tif", ".bmp", ".webp"}

@dataclass
class PreprocessConfig:
    max_side: int = 2200  # keep detail but bound memory
    auto_orient: bool = True
    denoise: bool = True
    clahe: bool = True
    sharpen: bool = False

@dataclass
class PreprocessResult:
    image: Any  # PIL.Image or np.ndarray
    meta: Dict[str, Any]
    preview_path: Optional[Path] = None

def validate_image(path: Path) -> Dict[str, Any]:
    p = Path(path)
    if not p.exists():
        return {"ok": False, "reason": "file_not_found"}
    if p.suffix.lower() not in VALID_EXTS:
        return {"ok": False, "reason": f"unsupported_extension_{p.suffix}"}
    size = p.stat().st_size
    if size < 5_000:
        return {"ok": False, "reason": "file_too_small"}
    if size > 25_000_000:
        return {"ok": False, "reason": "file_too_large"}
    return {"ok": True, "bytes": size}

def _pil_auto_orient(im: "Image.Image") -> "Image.Image":
    try:
        return ImageOps.exif_transpose(im)
    except Exception:
        return im

def _pil_resize(im: "Image.Image", max_side: int) -> "Image.Image":
    w, h = im.size
    m = max(w, h)
    if m <= max_side:
        return im
    scale = max_side / m
    nw, nh = int(w * scale), int(h * scale)
    return im.resize((nw, nh), Image.LANCZOS)

def _estimate_skew_cv2(gray: "np.ndarray") -> float:
    # Lightweight skew estimate via Hough on edges
    if not HAS_CV2:
        return 0.0
    try:
        edges = cv2.Canny(gray, 50, 150, apertureSize=3)
        lines = cv2.HoughLinesP(edges, 1, math.pi / 180, threshold=150, minLineLength=200, maxLineGap=20)
        if lines is None:
            return 0.0
        angles = []
        for x1, y1, x2, y2 in lines[:, 0]:
            a = math.degrees(math.atan2(y2 - y1, x2 - x1))
            # keep near-horizontal
            if abs(a) < 20:
                angles.append(a)
            elif abs(a) > 70 and abs(a) < 110:
                angles.append(a - 90 if a > 0 else a + 90)
        if not angles:
            return 0.0
        angles.sort()
        mid = angles[len(angles)//2]
        return float(max(-3.0, min(3.0, mid)))
    except Exception:
        return 0.0

def preprocess(path: Path, cfg: PreprocessConfig = PreprocessConfig()) -> PreprocessResult:
    """Load and clean an EC8A image. Returns PIL image and meta."""
    if not HAS_PIL:
        raise RuntimeError("Pillow is required for preprocessing (pip install Pillow)")
    meta: Dict[str, Any] = {"source": str(path)}
    v = validate_image(path)
    meta["validation"] = v
    if not v["ok"]:
        raise ValueError(f"Invalid image: {v['reason']}")

    im = Image.open(path).convert("RGB")
    meta["orig_size"] = im.size
    if cfg.auto_orient:
        im = _pil_auto_orient(im)
        meta["oriented"] = True
    im = _pil_resize(im, cfg.max_side)
    meta["resized"] = im.size

    # Contrast and denoise — keep hand strokes
    if cfg.clahe and HAS_CV2:
        arr = np.array(im)
        # CLAHE on L channel in LAB
        try:
            lab = cv2.cvtColor(arr, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l2 = clahe.apply(l)
            lab2 = cv2.merge([l2, a, b])
            arr2 = cv2.cvtColor(lab2, cv2.COLOR_LAB2RGB)
            im = Image.fromarray(arr2)
            meta["clahe"] = True
        except Exception:
            meta["clahe"] = False
    elif cfg.clahe:
        # Pillow fallback: mild autocontrast
        im = ImageOps.autocontrast(im, cutoff=0.5)
        meta["autocontrast_fallback"] = True

    # Skew correction is optional and conservative (±3deg)
    angle = 0.0
    if HAS_CV2:
        try:
            gray = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2GRAY)
            angle = _estimate_skew_cv2(gray)
            meta["skew_angle"] = angle
            if abs(angle) > 0.3:
                im = im.rotate(-angle, resample=Image.BICUBIC, expand=False, fillcolor=(255,255,255))
                meta["deskewed"] = True
        except Exception:
            pass
    meta["has_cv2"] = HAS_CV2
    meta["cfg"] = cfg.__dict__
    return PreprocessResult(image=im, meta=meta)

def to_grayscale_array(im: "Image.Image") -> "np.ndarray":
    import numpy as np
    if HAS_CV2:
        arr = np.array(im)
        return cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
    return np.array(im.convert("L"))

def save_preview(im: "Image.Image", out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    im.save(out, quality=92)
    return out
