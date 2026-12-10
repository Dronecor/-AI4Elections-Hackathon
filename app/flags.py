"""Flag generation engine — 9 neutral categories, wired to DB.

Delegates core logic to src/ai4elections/flags (pure functions) and persists
as app.models.Flag rows. Preserves neutral language and severity mapping,
supports configurable thresholds, deduplication and idempotency.

Categories:
  manual_vs_ai_mismatch, low_ocr_confidence, mathematical_inconsistency,
  missing_info, duplicate_submission, location_discrepancy,
  unverified_official, polling_unit_mismatch, poor_image_quality
"""
from __future__ import annotations
import hashlib
import json
import math
import pathlib
from typing import Any, Dict, List, Optional, Set

from sqlalchemy.orm import Session

# Configurable thresholds — override via generate_flags_for_submission config dict
OCR_CONFIDENCE_THRESHOLD = 0.65
OCR_LOW_COUNT_THRESHOLD = 1
LOCATION_THRESHOLD_METERS = 500
LOW_IMAGE_THRESHOLD_BYTES = 30000
IMAGE_MIN_SHORT_SIDE = 800
IMAGE_BLUR_VARIANCE_THRESHOLD = 80.0
MANUAL_AI_TOLERANCE = 0

SEVERITY_MAP = {
    "manual_vs_ai_mismatch": "warning",
    "low_ocr_confidence": "warning",
    "mathematical_inconsistency": "error",
    "missing_info": "warning",
    "missing_information": "warning",
    "duplicate_submission": "warning",
    "location_discrepancy": "warning",
    "unverified_official": "warning",
    "polling_unit_mismatch": "warning",
    "poor_image_quality": "warning",
}

TITLES = {
    "manual_vs_ai_mismatch": "Observed difference — manual vs extracted values",
    "low_ocr_confidence": "Low extraction confidence — requires review",
    "mathematical_inconsistency": "Observed inconsistency in arithmetic checks — requires review",
    "missing_info": "One or more expected fields were not found — requires review",
    "missing_information": "One or more expected fields were not found — requires review",
    "duplicate_submission": "An image with the same fingerprint was previously submitted — requires review",
    "location_discrepancy": "Reported location differs from the registered polling-unit location — requires review",
    "unverified_official": "Submission from an account pending official verification — requires review",
    "polling_unit_mismatch": "Polling-unit identifier in the extracted header differs from the submitted identifier — requires review",
    "poor_image_quality": "Image quality is below the recommended threshold — requires review",
}


def haversine_m(lat1, lon1, lat2, lon2):
    R = 6371000
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi/2)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2)**2
    return R * 2 * math.asin(math.sqrt(a))


def idempotency_key(official_id, pu_code: str, image_hash: Optional[str], manual_data: Any) -> str:
    try:
        manual_str = json.dumps(manual_data, sort_keys=True, ensure_ascii=False)
    except Exception:
        manual_str = str(manual_data)
    raw = f"{official_id}|{pu_code}|{image_hash or ''}|{manual_str}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _flag_exists(db: Session, submission_id: int, category: str, check_name: Optional[str] = None) -> bool:
    from app.models import Flag
    from sqlalchemy import or_
    q = db.query(Flag).filter(Flag.submission_id == submission_id, or_(Flag.category == category, Flag.flag_type == category))
    if check_name is not None:
        q = q.filter(or_(Flag.check_name == check_name, Flag.field == check_name))
    existing = q.filter(Flag.status.in_(["open", "investigating", "under_review"])).first()
    return existing is not None


def _create_flag(db: Session, submission_id: int, category: str, severity: str, title: str, description: str,
                 evidence: dict = None, check_name: str = None, expected=None, actual=None, confidence: float = None):
    from app.models import Flag
    # Deduplicate by category + check_name (field) for open/investigating/under_review
    if _flag_exists(db, submission_id, category, check_name):
        return None
    exp_str = json.dumps(expected) if expected is not None and not isinstance(expected, str) else (str(expected) if expected is not None else None)
    act_str = json.dumps(actual) if actual is not None and not isinstance(actual, str) else (str(actual) if actual is not None else None)
    flag = Flag(
        submission_id=submission_id,
        category=category,
        flag_type=category,
        severity=severity,
        status="open",
        check_name=check_name or category,
        title=title,
        description=description,
        evidence=evidence or {},
        detail=evidence or {},
        field=check_name or category,
        expected=exp_str,
        actual=act_str,
        expected_value=exp_str,
        actual_value=act_str,
        confidence=confidence,
        difference=None,
        message=description,  # neutral language
        resolved=False,
    )
    db.add(flag)
    return flag


def _estimate_blur_variance(image_path: Optional[str]) -> Optional[float]:
    if not image_path:
        return None
    p = pathlib.Path(image_path)
    if not p.exists():
        return None
    try:
        import cv2
        img = cv2.imread(str(p), cv2.IMREAD_GRAYSCALE)
        if img is None:
            return None
        return float(cv2.Laplacian(img, cv2.CV_64F).var())
    except Exception:
        return None


def generate_flags_for_submission(submission, db: Session, config: Dict[str, Any] = None) -> List:
    """Generate all 9 categories of flags for a submission. Returns list of new Flag ORM objects (not yet committed)."""
    config = config or {}
    ocr_threshold = config.get("ocr_threshold", config.get("ocr_confidence_threshold", OCR_CONFIDENCE_THRESHOLD))
    loc_threshold = config.get("location_threshold", config.get("location_threshold_meters", LOCATION_THRESHOLD_METERS))
    low_bytes_threshold = config.get("low_image_threshold_bytes", LOW_IMAGE_THRESHOLD_BYTES)
    min_short_side = config.get("image_min_short_side", IMAGE_MIN_SHORT_SIDE)
    blur_threshold = config.get("image_blur_variance_threshold", IMAGE_BLUR_VARIANCE_THRESHOLD)
    manual_ai_tol = config.get("manual_ai_vote_tolerance", MANUAL_AI_TOLERANCE)

    created = []

    manual = submission.manual_data or {}
    ai_data = submission.ai_data or {}
    verif = submission.verification_report or []
    # verif may be under ai_data verification
    if not verif and isinstance(ai_data, dict):
        verif = ai_data.get("verification") or []
    image_hash = submission.image_hash
    lat, lng = submission.lat, submission.lng
    acc = submission.accuracy

    from app.models import PollingUnit, User, VerificationApplication
    pu = db.query(PollingUnit).filter(PollingUnit.id == submission.pu_id).first()
    official = db.query(User).filter(User.id == submission.official_id).first()

    # ---------- A. manual vs AI mismatch ----------
    try:
        manual_parties: Dict[str, int] = {}
        if isinstance(manual, dict):
            raw = manual.get("parties") or manual.get("party_results") or manual
            if isinstance(raw, dict):
                for k, v in raw.items():
                    if k.lower() in ("pu_code", "election_id", "accounting", "registered", "accredited", "total_valid", "rejected", "notes"):
                        continue
                    try:
                        txt = str(v).replace(",", "").strip()
                        if txt == "":
                            continue
                        manual_parties[str(k).strip().upper()] = int(txt)
                    except Exception:
                        continue
            elif isinstance(raw, list):
                for p in raw:
                    if isinstance(p, dict):
                        name = str(p.get("party") or p.get("name") or p.get("party_name_normalised") or "").upper().strip()
                        votes = p.get("votes") if p.get("votes") is not None else p.get("value")
                        if name:
                            try:
                                manual_parties[name] = int(str(votes).replace(",", "").strip()) if votes is not None else None
                            except Exception:
                                pass
        ai_parties: Dict[str, Dict] = {}
        if isinstance(ai_data, dict):
            pr = ai_data.get("party_results") or []
            for r in pr:
                if isinstance(r, dict):
                    name = str(r.get("party_name_normalised") or r.get("party_name_raw") or r.get("party") or "").upper().strip()
                    votes = r.get("votes")
                    conf = r.get("vote_confidence") or r.get("party_confidence")
                    if name:
                        ai_parties[name] = {"votes": votes, "confidence": conf}
        all_keys = set(list(manual_parties.keys()) + list(ai_parties.keys()))
        for party in sorted(all_keys):
            mv = manual_parties.get(party)
            ainfo = ai_parties.get(party, {})
            av = ainfo.get("votes")
            aconf = ainfo.get("confidence")
            if mv is not None and av is not None:
                try:
                    if abs(int(mv) - int(av)) > manual_ai_tol:
                        f = _create_flag(db, submission.id, "manual_vs_ai_mismatch", SEVERITY_MAP["manual_vs_ai_mismatch"],
                            TITLES["manual_vs_ai_mismatch"],
                            f"Observed difference for {party}: submitted {mv} differs from extracted {av} — requires review.",
                            evidence={"party": party, "manual": mv, "ai": av, "confidence": aconf},
                            check_name=f"manual_vs_ai:{party}", expected=mv, actual=av, confidence=aconf)
                        if f: created.append(f)
                except Exception:
                    pass
            elif party in manual_parties and party not in ai_parties:
                f = _create_flag(db, submission.id, "manual_vs_ai_mismatch", "warning",
                    TITLES["manual_vs_ai_mismatch"],
                    f"Party {party} present in submitted data but not in extracted data — requires review.",
                    evidence={"party": party, "manual": mv, "ai": None},
                    check_name=f"manual_vs_ai:{party}", expected=mv, actual=None)
                if f: created.append(f)
            elif party in ai_parties and party not in manual_parties:
                f = _create_flag(db, submission.id, "manual_vs_ai_mismatch", "warning",
                    TITLES["manual_vs_ai_mismatch"],
                    f"Party {party} present in extracted data but not in submitted data — requires review.",
                    evidence={"party": party, "manual": None, "ai": av},
                    check_name=f"manual_vs_ai:{party}", expected=None, actual=av)
                if f: created.append(f)
        # also compare accounting fields
        if isinstance(manual, dict) and isinstance(ai_data, dict):
            acc_ai = ai_data.get("accounting", {})
            for acc_key in ("total_valid", "registered", "accredited", "rejected", "total_used", "issued"):
                mv = manual.get(acc_key)
                if mv is None:
                    nested = manual.get("accounting", {})
                    if isinstance(nested, dict):
                        mv = nested.get(acc_key)
                av = None
                if isinstance(acc_ai, dict) and acc_key in acc_ai:
                    av_raw = acc_ai[acc_key]
                    av = av_raw.get("normalised") if isinstance(av_raw, dict) else av_raw
                if mv is not None and av is not None:
                    try:
                        mvi = int(str(mv).replace(",", "").strip())
                        avi = int(str(av).replace(",", "").strip())
                        if abs(mvi - avi) > manual_ai_tol:
                            f = _create_flag(db, submission.id, "manual_vs_ai_mismatch", "warning",
                                TITLES["manual_vs_ai_mismatch"],
                                f"Observed difference for {acc_key}: submitted {mvi} differs from extracted {avi} — requires review.",
                                evidence={"field": acc_key, "manual": mvi, "ai": avi},
                                check_name=f"manual_vs_ai:{acc_key}", expected=mvi, actual=avi)
                            if f: created.append(f)
                    except Exception:
                        pass
    except Exception:
        pass

    # ---------- B. low OCR confidence ----------
    try:
        if isinstance(ai_data, dict):
            pr = ai_data.get("party_results") or []
            for r in pr:
                if isinstance(r, dict):
                    party_name = r.get("party_name_normalised") or r.get("party_name_raw") or r.get("party") or str(r.get("s_n", "unknown"))
                    for ck, label in [("party_confidence", "party name"), ("vote_confidence", "vote count")]:
                        conf = r.get(ck)
                        if conf is not None:
                            try:
                                if float(conf) < float(ocr_threshold):
                                    f = _create_flag(db, submission.id, "low_ocr_confidence", SEVERITY_MAP["low_ocr_confidence"],
                                        TITLES["low_ocr_confidence"],
                                        f"Low confidence for {label} of '{party_name}' ({float(conf):.2f} below {float(ocr_threshold):.2f}) — requires review.",
                                        evidence={"party": party_name, "confidence": conf, "field": label},
                                        check_name=f"ocr:{party_name}:{ck}", expected=f">={ocr_threshold}", actual=conf, confidence=conf)
                                    if f: created.append(f)
                            except Exception:
                                pass
            acc_fields = ai_data.get("accounting") or {}
            if isinstance(acc_fields, dict):
                for k, v in acc_fields.items():
                    if isinstance(v, dict):
                        conf = v.get("confidence")
                        if conf is not None:
                            try:
                                if float(conf) < float(ocr_threshold):
                                    f = _create_flag(db, submission.id, "low_ocr_confidence", "warning",
                                        TITLES["low_ocr_confidence"],
                                        f"Low confidence for accounting field '{k}' ({float(conf):.2f}) — requires review.",
                                        evidence={"field": k, "confidence": conf},
                                        check_name=f"ocr:accounting:{k}", expected=f">={ocr_threshold}", actual=conf, confidence=conf)
                                    if f: created.append(f)
                            except Exception:
                                pass
    except Exception:
        pass

    # ---------- C. mathematical inconsistency ----------
    try:
        for c in verif:
            if isinstance(c, dict) and c.get("status") == "fail":
                check = c.get("check", "unknown")
                exp = c.get("expected")
                act = c.get("actual")
                msg = c.get("message", "")
                sev = "error" if c.get("severity") in ("error",) else SEVERITY_MAP["mathematical_inconsistency"]
                if "accredited" in check and "registered" in check:
                    sev = "error"
                # use neutral wrapper
                f = _create_flag(db, submission.id, "mathematical_inconsistency", sev,
                    TITLES["mathematical_inconsistency"],
                    f"Check '{check}' observed inconsistency: {msg} Expected {exp}, observed {act} — requires review.",
                    evidence={"check": check, "expected": exp, "actual": act, "difference": c.get("difference"), "message": msg},
                    check_name=check, expected=exp, actual=act)
                if f: created.append(f)
    except Exception:
        pass

    # ---------- D. missing info ----------
    try:
        # manual missing parties
        parties_present = False
        if isinstance(manual, dict):
            parties_present = bool(manual.get("parties") or manual.get("party_results"))
            if isinstance(parties_present, bool) and not parties_present:
                # also check if dict has party-like keys
                party_keys = [k for k in manual.keys() if k.upper() in ("APC","PDP","LP","NNPP","APGA","SDP","ADC","AAC","PRP","YPP","ZLP","APM","APP","BP","ADP","NRM","AA")]
                if party_keys:
                    parties_present = True
        if not parties_present:
            # only flag if manual is completely empty of parties
            has_any_party_key = False
            if isinstance(manual, dict):
                for k in manual.keys():
                    if len(k) <= 5 and k.isupper():
                        has_any_party_key = True
            if not has_any_party_key:
                f = _create_flag(db, submission.id, "missing_info", SEVERITY_MAP["missing_info"],
                    TITLES["missing_info"],
                    "Required field is missing or not extracted: party results — requires review.",
                    evidence={"field": "party_results", "manual": manual},
                    check_name="missing:party_results", expected="present", actual="missing")
                if f: created.append(f)
        # AI empty when manual present
        if isinstance(ai_data, dict):
            if not ai_data.get("party_results"):
                if isinstance(manual, dict) and (manual.get("parties") or any(k.upper() in ("APC","PDP") for k in manual.keys())):
                    f = _create_flag(db, submission.id, "missing_info", "warning",
                        TITLES["missing_info"],
                        "Extracted data contains no party results — field not extracted or unreadable — requires review.",
                        evidence={"ai_party_results": None},
                        check_name="missing:ai_party_results", expected="present", actual="missing")
                    if f: created.append(f)
            # anomalies with missing
            for a in ai_data.get("anomalies") or []:
                if isinstance(a, dict) and a.get("flag", "").startswith("missing"):
                    f = _create_flag(db, submission.id, "missing_info", "warning",
                        TITLES["missing_info"],
                        f"Missing field: {a.get('message','')} — requires review.",
                        evidence=a, check_name=a.get("flag","missing"))
                    if f: created.append(f)
        # verification missing_* checks
        for c in verif:
            if isinstance(c, dict) and c.get("check","").startswith("missing_") and c.get("status") == "fail":
                f = _create_flag(db, submission.id, "missing_info", "warning",
                    TITLES["missing_info"],
                    f"{c.get('message','Missing field')} — requires review.",
                    evidence=c, check_name=c.get("check"), expected=c.get("expected"), actual=c.get("actual"))
                if f: created.append(f)
    except Exception:
        pass

    # ---------- E. duplicate submission via image hash ----------
    try:
        if image_hash:
            from app.models import Submission
            dup = db.query(Submission).filter(Submission.image_hash == image_hash, Submission.id != submission.id).first()
            if dup:
                f = _create_flag(db, submission.id, "duplicate_submission", SEVERITY_MAP["duplicate_submission"],
                    TITLES["duplicate_submission"],
                    f"An image with the same fingerprint as submission #{dup.id} was previously submitted — requires review.",
                    evidence={"duplicate_of": dup.id, "hash_prefix": image_hash[:16]},
                    check_name="duplicate:image_hash", expected="unique", actual=image_hash[:16])
                if f: created.append(f)
    except Exception:
        pass

    # ---------- F. location discrepancy ----------
    try:
        if lat is not None and lng is not None and pu and pu.lat is not None and pu.lng is not None:
            dist = haversine_m(float(lat), float(lng), float(pu.lat), float(pu.lng))
            effective_threshold = float(loc_threshold)
            if acc is not None:
                try:
                    effective_threshold = max(float(loc_threshold), float(acc) * 2)
                except Exception:
                    pass
            if dist > effective_threshold:
                sev = "error" if dist > 2000 else "warning"
                f = _create_flag(db, submission.id, "location_discrepancy", sev,
                    TITLES["location_discrepancy"],
                    f"Reported location {dist:.0f} m from registered polling-unit location (threshold {effective_threshold:.0f} m) — requires review.",
                    evidence={"submission_lat": lat, "submission_lng": lng, "pu_lat": pu.lat, "pu_lng": pu.lng, "distance_m": round(dist), "threshold": effective_threshold, "accuracy": acc},
                    check_name="location:distance", expected=f"within {effective_threshold:.0f}m", actual=f"{dist:.0f}m")
                if f: created.append(f)
    except Exception:
        pass

    # ---------- G. unverified official ----------
    try:
        if official and official.role == "official" and not official.is_verified_official:
            f = _create_flag(db, submission.id, "unverified_official", SEVERITY_MAP["unverified_official"],
                TITLES["unverified_official"],
                f"Submission by account pending official verification ({official.email}) — requires review.",
                evidence={"official_id": official.id, "email": official.email, "verified": official.is_verified_official},
                check_name="official_verification", expected="verified", actual="unverified")
            if f: created.append(f)
    except Exception:
        pass

    # ---------- H. polling-unit mismatch ----------
    try:
        if official and pu:
            app_rec = db.query(VerificationApplication).filter(
                VerificationApplication.user_id == official.id,
                VerificationApplication.pu_code == pu.code,
                VerificationApplication.status == "verified"
            ).first()
            if not app_rec and official.role == "official":
                any_verified = db.query(VerificationApplication).filter(
                    VerificationApplication.user_id == official.id,
                    VerificationApplication.status == "verified"
                ).first()
                if any_verified and any_verified.pu_code != pu.code:
                    f = _create_flag(db, submission.id, "polling_unit_mismatch", SEVERITY_MAP["polling_unit_mismatch"],
                        TITLES["polling_unit_mismatch"],
                        f"Official assigned to {any_verified.pu_code} submitted for {pu.code} — requires review.",
                        evidence={"assigned": any_verified.pu_code, "submitted": pu.code},
                        check_name="pu_mismatch", expected=any_verified.pu_code, actual=pu.code)
                    if f: created.append(f)
                elif not any_verified and official.is_verified_official:
                    # verified official without PU binding — not flagged as mismatch, but note
                    pass
            # also compare extracted PU code vs submitted PU code
            if isinstance(ai_data, dict):
                pu_ai = ai_data.get("polling_unit") or {}
                ai_pu_code = pu_ai.get("pu_code") or pu_ai.get("code") or ai_data.get("pu_code")
                if ai_pu_code and str(ai_pu_code).strip().upper() != str(pu.code).strip().upper():
                    f = _create_flag(db, submission.id, "polling_unit_mismatch", "warning",
                        TITLES["polling_unit_mismatch"],
                        f"Polling-unit identifier in extracted header ({ai_pu_code}) differs from submitted ({pu.code}) — requires review.",
                        evidence={"submitted": pu.code, "extracted": ai_pu_code},
                        check_name="pu_header_mismatch", expected=pu.code, actual=ai_pu_code)
                    if f: created.append(f)
    except Exception:
        pass

    # ---------- I. poor image quality ----------
    try:
        if not submission.image_path:
            f = _create_flag(db, submission.id, "poor_image_quality", "warning",
                TITLES["poor_image_quality"],
                "No EC8A image uploaded — image quality cannot be verified — requires review.",
                evidence={"image_path": None},
                check_name="image:missing", expected="image", actual="missing")
            if f: created.append(f)
        else:
            p = pathlib.Path(submission.image_path)
            if p.exists():
                try:
                    size = p.stat().st_size
                    if size < int(low_bytes_threshold):
                        f = _create_flag(db, submission.id, "poor_image_quality", "warning",
                            TITLES["poor_image_quality"],
                            f"Image file small ({size} bytes) — may be incomplete or low quality — requires review.",
                            evidence={"bytes": size, "threshold": low_bytes_threshold},
                            check_name="image:size", expected=f">{low_bytes_threshold} bytes", actual=size)
                        if f: created.append(f)
                    # short side check via PIL if available
                    try:
                        from PIL import Image
                        with Image.open(p) as im:
                            w, h = im.size
                            short = min(w, h)
                            if short < int(min_short_side):
                                f = _create_flag(db, submission.id, "poor_image_quality", "warning",
                                    TITLES["poor_image_quality"],
                                    f"Image resolution low ({w}x{h}, short side {short} px below {min_short_side} px) — requires review.",
                                    evidence={"width": w, "height": h, "short_side": short},
                                    check_name="image:resolution", expected=f">={min_short_side}px", actual=short)
                                if f: created.append(f)
                    except Exception:
                        pass
                    # blur variance
                    blur = _estimate_blur_variance(submission.image_path)
                    if blur is not None and blur < float(blur_threshold):
                        f = _create_flag(db, submission.id, "poor_image_quality", "warning",
                            TITLES["poor_image_quality"],
                            f"Image appears blurred (variance {blur:.1f} below {blur_threshold:.1f}) — requires review.",
                            evidence={"blur_variance": blur, "threshold": blur_threshold},
                            check_name="image:blur", expected=f">={blur_threshold}", actual=blur)
                        if f: created.append(f)
                except Exception:
                    pass
            # pipeline validation flag
            if isinstance(ai_data, dict):
                meta = ai_data.get("pipeline_meta", {}) or {}
                val = meta.get("validation", {})
                if isinstance(val, dict) and val.get("ok") is False:
                    f = _create_flag(db, submission.id, "poor_image_quality", "warning",
                        TITLES["poor_image_quality"],
                        f"Image failed validation: {val.get('reason')} — requires review.",
                        evidence={"meta": meta},
                        check_name="image:validation", expected="ok", actual=val.get("reason"))
                    if f: created.append(f)
    except Exception:
        pass

    return created
