"""Document layout and field localisation for EC8A.
Strategy: template + contour with relative coordinates when CV2 is present,
otherwise a proportion-based fallback that still yields testable boxes.
No trained YOLO is used here because 6 sheets cannot train one.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional, Any
import math

try:
    import cv2  # type: ignore
    HAS_CV2 = True
except Exception:
    HAS_CV2 = False

try:
    from PIL import Image  # type: ignore
    HAS_PIL = True
except Exception:
    HAS_PIL = False

import numpy as np
from .schemas import BoundingBox

@dataclass
class Region:
    name: str
    bbox: BoundingBox
    kind: str  # header | accounting | party_table | party_row | footer
    confidence: float = 1.0
    row_index: Optional[int] = None

# Relative layout for a typical EC8A portrait sheet (normalised 0..1).
# Calibrated from the four full sheets in data/ec8a_samples.
EC8A_RELATIVE = {
    "header": (0.05, 0.08, 0.90, 0.22),
    "accounting": (0.05, 0.28, 0.90, 0.16),
    "party_table": (0.05, 0.46, 0.90, 0.38),
    "footer": (0.05, 0.86, 0.90, 0.10),
}

def _rel_to_bbox(rel: Tuple[float,float,float,float], W:int, H:int) -> BoundingBox:
    rx, ry, rw, rh = rel
    return BoundingBox(x=int(rx*W), y=int(ry*H), w=int(rw*W), h=int(rh*H), page_w=W, page_h=H)

def _table_rows_from_contours(gray: np.ndarray, table_bbox: BoundingBox) -> List[BoundingBox]:
    """Find horizontal ruling lines near the party table and cut rows."""
    if not HAS_CV2:
        return []
    x, y, w, h = table_bbox.x, table_bbox.y, table_bbox.w, table_bbox.h
    roi = gray[y:y+h, x:x+w]
    # Threshold and detect horizontals
    _, bw = cv2.threshold(roi, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    # Horizontal kernel
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(20, w//12), 1))
    horiz = cv2.morphologyEx(bw, cv2.MORPH_OPEN, kernel)
    # Find contours of lines
    contours, _ = cv2.findContours(horiz, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    ys = []
    for c in contours:
        _, cy, cw, ch = cv2.boundingRect(c)
        if cw > w * 0.5 and ch < 8:
            ys.append(cy)
    ys = sorted(set(ys))
    if len(ys) < 4:
        return []
    ys = sorted(ys)
    boxes: List[BoundingBox] = []
    for i in range(len(ys)-1):
        ry = ys[i] + 2
        rh = ys[i+1] - ys[i] - 2
        if 8 < rh < h:
            boxes.append(BoundingBox(x=x, y=y+ry, w=w, h=rh, page_w=gray.shape[1], page_h=gray.shape[0]))
    # Fallback equal split if too few rows
    if len(boxes) < 6:
        # Assume 12-18 rows; split equally as fallback
        n = 16
        rh = h // (n+1)
        boxes = [BoundingBox(x=x, y=y+ (i+1)*rh, w=w, h=rh-2, page_w=gray.shape[1], page_h=gray.shape[0]) for i in range(n)]
    return boxes

def detect_layout(image: Any, gray: Optional[np.ndarray] = None) -> List[Region]:
    """Return regions for header, accounting block, party rows and footer."""
    # Resolve size
    if hasattr(image, "size"):
        W, H = image.size  # PIL
        if gray is None and HAS_PIL:
            # build gray from PIL
            import numpy as np
            arr = np.array(image)
            if HAS_CV2:
                g = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
            else:
                g = np.array(image.convert("L"))
        else:
            g = gray
    else:
        # ndarray
        H, W = image.shape[:2]
        if gray is None:
            if HAS_CV2 and image.ndim == 3:
                g = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                # simple mean
                g = np.mean(image, axis=2).astype(np.uint8) if image.ndim == 3 else image
        else:
            g = gray

    regions: List[Region] = []
    for name in ("header", "accounting", "party_table", "footer"):
        bbox = _rel_to_bbox(EC8A_RELATIVE[name], W, H)
        kind = name if name != "party_table" else "party_table"
        regions.append(Region(name=name, bbox=bbox, kind=kind, confidence=0.85))

    # Party rows
    party_table = next(r for r in regions if r.name == "party_table")
    row_boxes: List[BoundingBox] = []
    if HAS_CV2 and g is not None:
        try:
            row_boxes = _table_rows_from_contours(g, party_table.bbox)
        except Exception:
            row_boxes = []
    if not row_boxes:
        # Equal split fallback — 16 rows covers Oyo and Lagos sheets; Edo and blank differ
        x, y, w, h = party_table.bbox.x, party_table.bbox.y, party_table.bbox.w, party_table.bbox.h
        n = 18  # worst case (Edo/Lagos)
        rh = max(12, h // (n + 1))
        for i in range(n):
            row_boxes.append(BoundingBox(x=x, y=y + 10 + i*rh, w=w, h=rh-4, page_w=W, page_h=H))

    for i, b in enumerate(row_boxes):
        # Three columns inside each row: party name, figures, words
        # Proportions from sheets: party ~18%, figures ~20%, words ~35%
        regions.append(Region(name=f"party_row_{i+1}", bbox=b, kind="party_row", confidence=0.75, row_index=i))
    return regions

def row_columns(row_bbox: BoundingBox) -> Dict[str, BoundingBox]:
    """Split a party row into party/figures/words/agent column boxes."""
    x, y, w, h = row_bbox.x, row_bbox.y, row_bbox.w, row_bbox.h
    # Col splits tuned from sample sheets (fractions of row width)
    c_party = BoundingBox(x=x, y=y, w=int(w*0.20), h=h, page_w=row_bbox.page_w, page_h=row_bbox.page_h)
    c_figures = BoundingBox(x=x+int(w*0.22), y=y, w=int(w*0.18), h=h, page_w=row_bbox.page_w, page_h=row_bbox.page_h)
    c_words = BoundingBox(x=x+int(w*0.42), y=y, w=int(w*0.32), h=h, page_w=row_bbox.page_w, page_h=row_bbox.page_h)
    c_agent = BoundingBox(x=x+int(w*0.76), y=y, w=int(w*0.24), h=h, page_w=row_bbox.page_w, page_h=row_bbox.page_h)
    return {"party": c_party, "figures": c_figures, "words": c_words, "agent": c_agent}

def header_fields_bbox(W:int, H:int) -> Dict[str, BoundingBox]:
    hdr = _rel_to_bbox(EC8A_RELATIVE["header"], W, H)
    # Subfields inside header — coarse but stable
    return {
        "state": BoundingBox(x=hdr.x+int(hdr.w*0.15), y=hdr.y+int(hdr.h*0.10), w=int(hdr.w*0.55), h=int(hdr.h*0.18), page_w=W, page_h=H),
        "lga": BoundingBox(x=hdr.x+int(hdr.w*0.15), y=hdr.y+int(hdr.h*0.30), w=int(hdr.w*0.55), h=int(hdr.h*0.18), page_w=W, page_h=H),
        "ra": BoundingBox(x=hdr.x+int(hdr.w*0.15), y=hdr.y+int(hdr.h*0.50), w=int(hdr.w*0.55), h=int(hdr.h*0.18), page_w=W, page_h=H),
        "pu": BoundingBox(x=hdr.x+int(hdr.w*0.15), y=hdr.y+int(hdr.h*0.70), w=int(hdr.w*0.55), h=int(hdr.h*0.18), page_w=W, page_h=H),
    }

def accounting_fields_bbox(W:int, H:int) -> Dict[str, BoundingBox]:
    acc = _rel_to_bbox(EC8A_RELATIVE["accounting"], W, H)
    fields = ["registered", "accredited", "issued", "unused", "spoiled", "rejected", "total_valid", "total_used"]
    out: Dict[str, BoundingBox] = {}
    rh = acc.h // len(fields)
    for i, name in enumerate(fields):
        out[name] = BoundingBox(x=acc.x+int(acc.w*0.55), y=acc.y+i*rh, w=int(acc.w*0.40), h=rh-2, page_w=W, page_h=H)
    return out
