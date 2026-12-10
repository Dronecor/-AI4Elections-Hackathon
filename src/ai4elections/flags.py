"""Flag generation engine — 9 neutral categories.

Categories (stable ids):
  1. manual_vs_ai_mismatch
  2. low_ocr_confidence
  3. mathematical_inconsistency
  4. missing_info
  5. duplicate_submission
  6. location_discrepancy
  7. unverified_official
  8. polling_unit_mismatch
  9. poor_image_quality

All messages use neutral language ("requires review", "observed discrepancy")
and never assert wrongdoing. Severity is informational: info / warning / error.
Thresholds are configurable via FlagsConfig. Deduplication is server-side by
flag fingerprint, and idempotency is via a deterministic submission key.
"""
from __future__ import annotations
import hashlib
import json
import math
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Tuple, Set
from pathlib import Path
from enum import Enum


class FlagCategory(str, Enum):
    manual_vs_ai_mismatch = "manual_vs_ai_mismatch"
    low_ocr_confidence = "low_ocr_confidence"
    mathematical_inconsistency = "mathematical_inconsistency"
    missing_info = "missing_info"
    duplicate_submission = "duplicate_submission"
    location_discrepancy = "location_discrepancy"
    unverified_official = "unverified_official"
    polling_unit_mismatch = "polling_unit_mismatch"
    poor_image_quality = "poor_image_quality"


# Stable severity per category (can be overridden per-flag by check result).
CATEGORY_SEVERITY: Dict[str, str] = {
    FlagCategory.manual_vs_ai_mismatch.value: "warning",
    FlagCategory.low_ocr_confidence.value: "warning",
    FlagCategory.mathematical_inconsistency.value: "error",  # downgraded to warning for unknowns
    FlagCategory.missing_info.value: "warning",
    FlagCategory.duplicate_submission.value: "warning",
    FlagCategory.location_discrepancy.value: "warning",
    FlagCategory.unverified_official.value: "warning",
    FlagCategory.polling_unit_mismatch.value: "warning",
    FlagCategory.poor_image_quality.value: "warning",
}

# Neutral message templates per category.
CATEGORY_MESSAGE: Dict[str, str] = {
    FlagCategory.manual_vs_ai_mismatch.value: "Observed difference between submitted values and extracted values — requires review.",
    FlagCategory.low_ocr_confidence.value: "One or more extracted fields have low confidence — requires review.",
    FlagCategory.mathematical_inconsistency.value: "Observed inconsistency in arithmetic checks — requires review.",
    FlagCategory.missing_info.value: "One or more expected fields were not found — requires review.",
    FlagCategory.duplicate_submission.value: "An image with the same fingerprint was previously submitted — requires review.",
    FlagCategory.location_discrepancy.value: "Reported location differs from the registered polling-unit location — requires review.",
    FlagCategory.unverified_official.value: "Submission from an account pending official verification — requires review.",
    FlagCategory.polling_unit_mismatch.value: "Polling-unit identifier in the extracted header differs from the submitted identifier — requires review.",
    FlagCategory.poor_image_quality.value: "Image quality is below the recommended threshold — requires review.",
}


@dataclass
class FlagsConfig:
    """Configurable thresholds. All can be passed as kwargs to generate_flags."""
    ocr_confidence_threshold: float = 0.65
    ocr_low_count_threshold: int = 1  # how many low fields triggers flag
    location_max_distance_km: float = 0.5  # PU radius; beyond this -> flag
    location_accuracy_threshold_m: float = 500.0  # if GPS accuracy worse than this also flag
    image_min_short_side: int = 800  # px
    image_min_bytes: int = 30_000
    image_blur_variance_threshold: float = 80.0  # Laplacian variance below is blurry
    manual_ai_vote_tolerance: int = 0  # exact match by default
    dedup_enabled: bool = True
    idempotency_enabled: bool = True


@dataclass
class Flag:
    category: str
    severity: str  # info | warning | error
    message: str
    detail: Dict[str, Any] = field(default_factory=dict)
    fingerprint: str = ""  # deduplication key, computed on creation

    def __post_init__(self):
        if not self.fingerprint:
            # deterministic fingerprint from category + sorted detail
            payload = json.dumps({"c": self.category, "d": self.detail}, sort_keys=True, ensure_ascii=False)
            self.fingerprint = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]

    def to_dict(self) -> Dict[str, Any]:
        return {"category": self.category, "severity": self.severity, "message": self.message, "detail": self.detail, "fingerprint": self.fingerprint}


# ---------------- helpers ----------------

def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0088
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    return r * c


def idempotency_key(official_id: Any, pu_code: str, image_hash: Optional[str], manual_data: Any) -> str:
    """Deterministic key for deduplication/idempotency of a submission attempt."""
    try:
        manual_str = json.dumps(manual_data, sort_keys=True, ensure_ascii=False)
    except Exception:
        manual_str = str(manual_data)
    raw = f"{official_id}|{pu_code}|{image_hash or ''}|{manual_str}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


# ---------------- per-category detectors ----------------

def _flag_manual_vs_ai_mismatch(manual_data: Any, ai_data: Any, cfg: FlagsConfig) -> List[Flag]:
    if not manual_data or not ai_data:
        return []
    # manual_data is dict like {party: votes} or nested; ai_data is EC8AResult dict
    # Extract party votes from both sides when available.
    manual_parties: Dict[str, int] = {}
    if isinstance(manual_data, dict):
        # Could be flat party->votes or under key 'parties' / 'party_results'
        if "party_results" in manual_data:
            for p in manual_data.get("party_results") or []:
                if isinstance(p, dict):
                    name = p.get("party") or p.get("party_name_normalised") or p.get("party_name_raw") or str(p.get("s_n", ""))
                    v = p.get("votes")
                    try:
                        if name and v is not None:
                            manual_parties[str(name).strip().upper()] = int(str(v).replace(",", "").strip())
                    except Exception:
                        continue
        else:
            for k, v in manual_data.items():
                if k.lower() in ("pu_code", "election_id", "valid", "rejected", "notes", "lga", "ward", "state"):
                    continue
                try:
                    # only compare numeric vote-like entries
                    iv = int(str(v).replace(",", "").strip())
                    manual_parties[str(k).strip().upper()] = iv
                except Exception:
                    continue
    ai_parties: Dict[str, int] = {}
    if isinstance(ai_data, dict):
        for p in ai_data.get("party_results") or []:
            if isinstance(p, dict):
                name = p.get("party_name_normalised") or p.get("party_name_raw") or p.get("party") or ""
                v = p.get("votes")
                if name and v is not None:
                    try:
                        ai_parties[str(name).strip().upper()] = int(v)
                    except Exception:
                        continue
    if not manual_parties or not ai_parties:
        return []
    mismatches = []
    all_keys = set(manual_parties.keys()) | set(ai_parties.keys())
    for k in sorted(all_keys):
        mv = manual_parties.get(k)
        av = ai_parties.get(k)
        if mv is None or av is None:
            mismatches.append({"party": k, "manual": mv, "ai": av, "note": "present on one side only"})
        elif abs(mv - av) > cfg.manual_ai_vote_tolerance:
            mismatches.append({"party": k, "manual": mv, "ai": av, "diff": av - mv})
    # also compare accounting fields when both present
    for acc_key in ("total_valid", "registered", "accredited", "rejected", "total_used"):
        mv = None
        av = None
        if isinstance(manual_data, dict):
            mv_raw = manual_data.get(acc_key)
            if isinstance(mv_raw, dict):
                mv = mv_raw.get("normalised", mv_raw.get("value", mv_raw.get("votes")))
            else:
                mv = mv_raw
            try:
                mv = int(str(mv).replace(",", "").strip()) if mv is not None else None
            except Exception:
                mv = None
        if isinstance(ai_data, dict):
            acc = ai_data.get("accounting", {})
            if isinstance(acc, dict) and acc_key in acc:
                av_raw = acc[acc_key]
                if isinstance(av_raw, dict):
                    av = av_raw.get("normalised", av_raw.get("value"))
                else:
                    av = av_raw
                try:
                    av = int(str(av).replace(",", "").strip()) if av is not None else None
                except Exception:
                    av = None
        if mv is not None and av is not None and abs(mv - av) > cfg.manual_ai_vote_tolerance:
            mismatches.append({"field": acc_key, "manual": mv, "ai": av, "diff": av - mv})
    if mismatches:
        return [Flag(
            category=FlagCategory.manual_vs_ai_mismatch.value,
            severity=CATEGORY_SEVERITY[FlagCategory.manual_vs_ai_mismatch.value],
            message=CATEGORY_MESSAGE[FlagCategory.manual_vs_ai_mismatch.value],
            detail={"mismatches": mismatches[:10], "total_mismatches": len(mismatches)},
        )]
    return []


def _flag_low_ocr_confidence(ai_data: Any, cfg: FlagsConfig) -> List[Flag]:
    if not isinstance(ai_data, dict):
        return []
    low_fields = []
    # accounting confidences
    for k, v in (ai_data.get("accounting") or {}).items():
        if isinstance(v, dict):
            conf = v.get("confidence")
            if conf is not None and conf < cfg.ocr_confidence_threshold:
                low_fields.append({"field": k, "confidence": conf})
    # party confidences
    for p in ai_data.get("party_results") or []:
        if isinstance(p, dict):
            for ck in ("vote_confidence", "party_confidence", "confidence"):
                c = p.get(ck)
                if c is not None and c < cfg.ocr_confidence_threshold:
                    low_fields.append({"party": p.get("party_name_normalised") or p.get("party_name_raw") or p.get("s_n"), "confidence": c, "kind": ck})
                    break
            if p.get("needs_review"):
                # also surface reason even if confidence not low
                if not any(lf.get("party") == (p.get("party_name_normalised") or p.get("party_name_raw")) for lf in low_fields):
                    pass
    if len(low_fields) >= cfg.ocr_low_count_threshold:
        return [Flag(
            category=FlagCategory.low_ocr_confidence.value,
            severity=CATEGORY_SEVERITY[FlagCategory.low_ocr_confidence.value],
            message=CATEGORY_MESSAGE[FlagCategory.low_ocr_confidence.value],
            detail={"low_fields": low_fields[:10], "count": len(low_fields), "threshold": cfg.ocr_confidence_threshold},
        )]
    return []


def _flag_mathematical_inconsistency(ai_data: Any, cfg: FlagsConfig) -> List[Flag]:
    if not isinstance(ai_data, dict):
        return []
    checks = ai_data.get("verification") or ai_data.get("verification_report") or []
    # verification may be list of VerificationCheck dicts
    fails = [c for c in checks if isinstance(c, dict) and c.get("status") == "fail"]
    unknowns = [c for c in checks if isinstance(c, dict) and c.get("status") == "unknown"]
    if not fails and not unknowns:
        return []
    # prefer fails; unknowns are lower severity
    has_error = any(c.get("severity") == "error" for c in fails)
    severity = "error" if has_error else "warning"
    # neutral detail: list check names without asserting cause
    detail_checks = []
    for c in fails + unknowns:
        detail_checks.append({"check": c.get("check"), "status": c.get("status"), "severity": c.get("severity"), "expected": c.get("expected"), "actual": c.get("actual"), "difference": c.get("difference")})
    return [Flag(
        category=FlagCategory.mathematical_inconsistency.value,
        severity=severity,
        message=CATEGORY_MESSAGE[FlagCategory.mathematical_inconsistency.value],
        detail={"checks": detail_checks, "fail_count": len(fails), "unknown_count": len(unknowns)},
    )]


def _flag_missing_info(manual_data: Any, ai_data: Any, cfg: FlagsConfig) -> List[Flag]:
    missing: List[Dict[str, Any]] = []
    # from ai_data anomalies
    if isinstance(ai_data, dict):
        for a in ai_data.get("anomalies") or []:
            if isinstance(a, dict) and a.get("flag", "").startswith("missing"):
                missing.append({"source": "anomaly", "flag": a.get("flag"), "message": a.get("message")})
        # verification missing_* checks that failed
        for c in ai_data.get("verification") or []:
            if isinstance(c, dict) and c.get("check", "").startswith("missing_") and c.get("status") == "fail":
                missing.append({"source": "verification", "check": c.get("check"), "message": c.get("message")})
        # explicit missing polling unit fields
        pu = ai_data.get("polling_unit") or {}
        for k in ("state", "lga", "polling_unit_name", "pu_code"):
            if not pu.get(k):
                # avoid double-count if already in anomalies
                if not any(m.get("flag") == "missing_polling_unit_field" for m in missing):
                    pass
        # empty party table
        if not ai_data.get("party_results"):
            missing.append({"source": "extraction", "field": "party_results", "note": "no party results extracted"})
    # from manual_data missing keys considered required
    if isinstance(manual_data, dict):
        for k in ("registered", "accredited", "total_valid"):
            # manual_data may store under different keys; check presence loosely
            if k not in manual_data and f"{k}_voters" not in manual_data:
                # only flag if ai also missing? keep conservative
                pass
    if missing:
        return [Flag(
            category=FlagCategory.missing_info.value,
            severity=CATEGORY_SEVERITY[FlagCategory.missing_info.value],
            message=CATEGORY_MESSAGE[FlagCategory.missing_info.value],
            detail={"items": missing[:10], "count": len(missing)},
        )]
    return []


def _flag_duplicate_submission(image_hash: Optional[str], existing_hashes: Optional[Set[str]], is_duplicate: bool = False) -> List[Flag]:
    if not image_hash:
        return []
    dup = is_duplicate or (existing_hashes is not None and image_hash in existing_hashes)
    if dup:
        return [Flag(
            category=FlagCategory.duplicate_submission.value,
            severity=CATEGORY_SEVERITY[FlagCategory.duplicate_submission.value],
            message=CATEGORY_MESSAGE[FlagCategory.duplicate_submission.value],
            detail={"image_hash": image_hash[:16] + "…", "full_hash_present": True},
        )]
    return []


def _flag_location_discrepancy(lat: Optional[float], lng: Optional[float], accuracy: Optional[float],
                               pu_lat: Optional[float], pu_lng: Optional[float], cfg: FlagsConfig) -> List[Flag]:
    if lat is None or lng is None or pu_lat is None or pu_lng is None:
        return []
    try:
        dist_km = _haversine_km(float(lat), float(lng), float(pu_lat), float(pu_lng))
    except Exception:
        return []
    acc_m = float(accuracy) if accuracy is not None else None
    triggered = False
    reason = ""
    if dist_km > cfg.location_max_distance_km:
        triggered = True
        reason = f"distance {dist_km:.2f} km exceeds {cfg.location_max_distance_km} km"
    elif acc_m is not None and acc_m > cfg.location_accuracy_threshold_m:
        triggered = True
        reason = f"accuracy {acc_m:.0f} m exceeds {cfg.location_accuracy_threshold_m:.0f} m"
    if triggered:
        return [Flag(
            category=FlagCategory.location_discrepancy.value,
            severity=CATEGORY_SEVERITY[FlagCategory.location_discrepancy.value],
            message=CATEGORY_MESSAGE[FlagCategory.location_discrepancy.value],
            detail={"distance_km": round(dist_km, 3), "accuracy_m": acc_m, "reason": reason,
                    "submitted": {"lat": lat, "lng": lng}, "registered": {"lat": pu_lat, "lng": pu_lng}},
        )]
    return []


def _flag_unverified_official(user: Any, cfg: FlagsConfig) -> List[Flag]:
    # user may be dict or ORM User
    is_verified = None
    role = None
    if isinstance(user, dict):
        is_verified = user.get("is_verified_official")
        role = user.get("role")
    else:
        is_verified = getattr(user, "is_verified_official", None)
        role = getattr(user, "role", None)
    if role == "official" and not is_verified:
        return [Flag(
            category=FlagCategory.unverified_official.value,
            severity=CATEGORY_SEVERITY[FlagCategory.unverified_official.value],
            message=CATEGORY_MESSAGE[FlagCategory.unverified_official.value],
            detail={"role": role, "is_verified_official": bool(is_verified)},
        )]
    return []


def _flag_polling_unit_mismatch(submitted_pu_code: Optional[str], ai_data: Any, cfg: FlagsConfig) -> List[Flag]:
    if not submitted_pu_code:
        return []
    ai_pu_code = None
    if isinstance(ai_data, dict):
        pu = ai_data.get("polling_unit") or {}
        ai_pu_code = pu.get("pu_code") or pu.get("code") or ai_data.get("pu_code")
        # also check accounting meta? fallback to extracted field
        if not ai_pu_code:
            # try pipeline_meta or header
            ai_pu_code = (ai_data.get("pipeline_meta") or {}).get("pu_code")
    if ai_pu_code and str(ai_pu_code).strip().upper() != str(submitted_pu_code).strip().upper():
        return [Flag(
            category=FlagCategory.polling_unit_mismatch.value,
            severity=CATEGORY_SEVERITY[FlagCategory.polling_unit_mismatch.value],
            message=CATEGORY_MESSAGE[FlagCategory.polling_unit_mismatch.value],
            detail={"submitted": submitted_pu_code, "extracted": ai_pu_code},
        )]
    return []


def _estimate_blur_variance(image_path: Optional[str]) -> Optional[float]:
    if not image_path:
        return None
    p = Path(image_path)
    if not p.exists():
        return None
    try:
        import cv2  # type: ignore
        import numpy as np  # type: ignore
        img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
        if img is None:
            return None
        # Laplacian variance — higher is sharper
        return float(cv2.Laplacian(img, cv2.CV_64F).var())
    except Exception:
        return None


def _flag_poor_image_quality(image_path: Optional[str], preprocess_meta: Optional[Dict[str, Any]],
                             ai_data: Any, cfg: FlagsConfig) -> List[Flag]:
    reasons: List[str] = []
    detail: Dict[str, Any] = {}
    # From preprocess meta if available
    meta = preprocess_meta or {}
    # validation
    validation = meta.get("validation", {})
    if validation.get("reason"):
        reasons.append(f"validation: {validation['reason']}")
        detail["validation"] = validation
    # size checks
    orig = meta.get("orig_size")
    resized = meta.get("resized")
    short_side = None
    if resized and isinstance(resized, (list, tuple)) and len(resized) == 2:
        short_side = min(resized[0], resized[1])
        detail["resized"] = resized
    elif orig and isinstance(orig, (list, tuple)) and len(orig) == 2:
        short_side = min(orig[0], orig[1])
        detail["orig_size"] = orig
    if short_side is not None and short_side < cfg.image_min_short_side:
        reasons.append(f"short side {short_side} px below {cfg.image_min_short_side} px")
        detail["short_side"] = short_side
    # bytes
    b = validation.get("bytes")
    if b is not None and b < cfg.image_min_bytes:
        reasons.append(f"file size {b} bytes below {cfg.image_min_bytes} bytes")
        detail["bytes"] = b
    # blur variance
    blur = _estimate_blur_variance(image_path)
    if blur is not None:
        detail["blur_variance"] = round(blur, 2)
        if blur < cfg.image_blur_variance_threshold:
            reasons.append(f"blur variance {blur:.1f} below {cfg.image_blur_variance_threshold:.1f}")
    # also infer from ai_data pipeline_meta elapsed or flag
    if not reasons and isinstance(ai_data, dict):
        # if pipeline used mock due to unreadable image, surface as quality
        pm = ai_data.get("pipeline_meta") or {}
        if pm.get("engine") == "none" and not ai_data.get("party_results"):
            # empty extraction may imply poor quality
            pass
    if reasons:
        detail["reasons"] = reasons
        return [Flag(
            category=FlagCategory.poor_image_quality.value,
            severity=CATEGORY_SEVERITY[FlagCategory.poor_image_quality.value],
            message=CATEGORY_MESSAGE[FlagCategory.poor_image_quality.value],
            detail=detail,
        )]
    return []


# ---------------- public entry point ----------------

def generate_flags(
    *,
    manual_data: Any = None,
    ai_data: Any = None,
    image_hash: Optional[str] = None,
    image_path: Optional[str] = None,
    preprocess_meta: Optional[Dict[str, Any]] = None,
    submitted_pu_code: Optional[str] = None,
    pu_lat: Optional[float] = None,
    pu_lng: Optional[float] = None,
    reported_lat: Optional[float] = None,
    reported_lng: Optional[float] = None,
    reported_accuracy: Optional[float] = None,
    user: Any = None,
    existing_image_hashes: Optional[Set[str]] = None,
    is_duplicate_hash: bool = False,
    config: Optional[FlagsConfig] = None,
    **overrides: Any,
) -> List[Flag]:
    """Generate all applicable flags for one submission attempt.

    Thresholds are taken from *config* with any *overrides* applied.
    Returns deduplicated list (by fingerprint). Caller is responsible for
    idempotency gating via idempotency_key() before creating a new submission.
    """
    cfg = config or FlagsConfig()
    # apply overrides for configurable thresholds
    for k, v in overrides.items():
        if hasattr(cfg, k):
            setattr(cfg, k, v)

    flags: List[Flag] = []
    flags.extend(_flag_manual_vs_ai_mismatch(manual_data, ai_data, cfg))
    flags.extend(_flag_low_ocr_confidence(ai_data, cfg))
    flags.extend(_flag_mathematical_inconsistency(ai_data, cfg))
    flags.extend(_flag_missing_info(manual_data, ai_data, cfg))
    flags.extend(_flag_duplicate_submission(image_hash, existing_image_hashes, is_duplicate=is_duplicate_hash))
    flags.extend(_flag_location_discrepancy(reported_lat, reported_lng, reported_accuracy, pu_lat, pu_lng, cfg))
    flags.extend(_flag_unverified_official(user, cfg))
    flags.extend(_flag_polling_unit_mismatch(submitted_pu_code, ai_data, cfg))
    flags.extend(_flag_poor_image_quality(image_path, preprocess_meta, ai_data, cfg))

    if cfg.dedup_enabled:
        seen: Dict[str, Flag] = {}
        for f in flags:
            if f.fingerprint not in seen:
                seen[f.fingerprint] = f
        flags = list(seen.values())

    # stable order by category name for determinism / idempotency
    flags.sort(key=lambda f: f.category)
    return flags


def flags_to_report(flags: List[Flag]) -> List[Dict[str, Any]]:
    """Serialize flags for storage in submission.verification_report or API."""
    return [f.to_dict() for f in flags]


def severity_rank(severity: str) -> int:
    return {"info": 0, "warning": 1, "error": 2}.get(severity, 1)


def highest_severity(flags: List[Flag]) -> Optional[str]:
    if not flags:
        return None
    return max((f.severity for f in flags), key=lambda s: severity_rank(s))


def needs_review_from_flags(flags: List[Flag]) -> bool:
    return any(f.severity in ("warning", "error") for f in flags)
