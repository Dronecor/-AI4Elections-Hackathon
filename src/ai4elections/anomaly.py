"""Rule-based anomaly signals — no fraud claims.
Signals are for human review only.
"""
from __future__ import annotations
from typing import List, Dict, Any
from pathlib import Path
import hashlib

from .schemas import AnomalyFlag

def image_hash(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()

def perceptual_hash(path: Path) -> str:
    try:
        import imagehash  # type: ignore
        from PIL import Image  # type: ignore
        im = Image.open(path).convert("L").resize((32,32))
        return str(imagehash.phash(im))
    except Exception:
        # Fallback to short sha
        return image_hash(path)[:16]

def check_duplicates(paths: List[Path]) -> List[AnomalyFlag]:
    seen = {}
    flags: List[AnomalyFlag] = []
    for p in paths:
        h = image_hash(p)
        if h in seen:
            flags.append(AnomalyFlag(flag="duplicate_image_exact", message=f"{p.name} duplicates {seen[h]}", severity="warning", evidence={"hash": h}))
        else:
            seen[h] = p.name
    # Near-duplicate via phash
    ph = {}
    for p in paths:
        h = perceptual_hash(p)
        if h in ph:
            flags.append(AnomalyFlag(flag="duplicate_image_near", message=f"{p.name} near-duplicates {ph[h]}", severity="warning", evidence={"phash": h}))
        else:
            ph[h] = p.name
    return flags

def check_missing_fields(ec8a_result: Dict[str, Any]) -> List[AnomalyFlag]:
    flags: List[AnomalyFlag] = []
    pu = ec8a_result.get("polling_unit", {})
    for k in ("state", "lga", "polling_unit_name"):
        if not pu.get(k):
            flags.append(AnomalyFlag(flag="missing_polling_unit_field", message=f"Missing {k}", severity="warning"))
    acc = ec8a_result.get("accounting", {})
    for k in ("registered", "accredited", "total_valid"):
        v = acc.get(k)
        val = v.get("normalised") if isinstance(v, dict) else v
        if val is None:
            flags.append(AnomalyFlag(flag="missing_accounting_field", message=f"Missing {k}", severity="warning"))
    # Empty party table
    if not ec8a_result.get("party_results"):
        flags.append(AnomalyFlag(flag="empty_party_table", message="No party results extracted", severity="warning"))
    return flags
