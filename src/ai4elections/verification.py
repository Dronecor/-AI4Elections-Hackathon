"""Deterministic EC8A verification — no ML, pure arithmetic.
Matches the field names on the actual EC8A version used (1..8 accounting block).
Each check returns pass/fail/unknown with expected/actual/difference.
"""
from __future__ import annotations
from typing import Dict, Any, List, Optional
from .schemas import VerificationCheck

def _int(v) -> Optional[int]:
    if v is None:
        return None
    try:
        if isinstance(v, str):
            v = v.replace(",", "").strip()
        return int(v)
    except Exception:
        return None

def verify(record: Dict[str, Any]) -> List[VerificationCheck]:
    """record holds accounting fields and party_results.
    Expected keys in accounting: registered, accredited, issued, unused, spoiled, rejected, total_valid, total_used
    and party_results is list of {party, votes}
    """
    acc = record.get("accounting", {}) or {}
    # Unwrap FieldReading style dicts if present
    def gv(k):
        v = acc.get(k)
        if isinstance(v, dict):
            return v.get("normalised", v.get("votes", v.get("value")))
        return v
    parties = record.get("party_results", []) or []
    votes = []
    for p in parties:
        if isinstance(p, dict):
            vv = p.get("votes", p.get("normalised"))
            vv = _int(vv)
            if vv is not None:
                votes.append(vv)

    checks: List[VerificationCheck] = []

    registered = _int(gv("registered"))
    accredited = _int(gv("accredited"))
    issued = _int(gv("issued"))
    unused = _int(gv("unused"))
    spoiled = _int(gv("spoiled"))
    rejected = _int(gv("rejected"))
    total_valid = _int(gv("total_valid"))
    total_used = _int(gv("total_used"))

    party_sum = sum(votes) if votes else None

    def add(name, expected, actual, msg, sev="warning"):
        if expected is None or actual is None:
            checks.append(VerificationCheck(check=name, status="unknown", expected=expected, actual=actual, difference=None, message=msg + " (missing value)", severity="info"))
        elif expected == actual:
            checks.append(VerificationCheck(check=name, status="pass", expected=expected, actual=actual, difference=0, message=msg, severity="info"))
        else:
            checks.append(VerificationCheck(check=name, status="fail", expected=expected, actual=actual, difference=actual-expected, message=msg, severity=sev))

    # 1. Party sum vs total valid
    add("party_votes_equal_valid_votes", total_valid, party_sum,
        "Sum of party votes should equal total valid votes.", sev="error")

    # 2. Valid + rejected = total used minus spoiled? On EC8A total_used = spoiled + rejected + total_valid
    if spoiled is not None and rejected is not None and total_valid is not None and total_used is not None:
        expected_used = (spoiled or 0) + (rejected or 0) + (total_valid or 0)
        add("ballot_accounting_total_used", expected_used, total_used,
            "Total used should equal spoiled + rejected + total valid.", sev="error")
    else:
        checks.append(VerificationCheck(check="ballot_accounting_total_used", status="unknown", expected=None, actual=total_used, message="Need spoiled, rejected, valid and used to check.", severity="info"))

    # 3. Unused + used == issued
    if issued is not None and unused is not None and total_used is not None:
        add("ballot_balance_issued", issued, (unused or 0) + (total_used or 0),
            "Unused + used should equal ballot papers issued.", sev="warning")
    else:
        checks.append(VerificationCheck(check="ballot_balance_issued", status="unknown", expected=issued, actual=None, message="Need issued, unused and used.", severity="info"))

    # 4. Accredited <= registered
    if registered is not None and accredited is not None:
        if accredited <= registered:
            checks.append(VerificationCheck(check="accredited_le_registered", status="pass", expected=f"<= {registered}", actual=accredited, difference=0, message="Accredited does not exceed registered.", severity="info"))
        else:
            checks.append(VerificationCheck(check="accredited_le_registered", status="fail", expected=f"<= {registered}", actual=accredited, difference=accredited-registered, message="Accredited exceeds registered — flag for review.", severity="error"))
    else:
        checks.append(VerificationCheck(check="accredited_le_registered", status="unknown", expected=registered, actual=accredited, message="Missing registered or accredited.", severity="info"))

    # 5. Total used / valid vs accredited
    if accredited is not None and total_used is not None:
        if total_used <= accredited:
            checks.append(VerificationCheck(check="used_le_accredited", status="pass", expected=f"<= {accredited}", actual=total_used, difference=0, message="Total used does not exceed accredited.", severity="info"))
        else:
            checks.append(VerificationCheck(check="used_le_accredited", status="fail", expected=f"<= {accredited}", actual=total_used, difference=total_used-accredited, message="Total used exceeds accredited — flag for review.", severity="error"))
    if accredited is not None and total_valid is not None:
        if total_valid <= accredited:
            checks.append(VerificationCheck(check="valid_le_accredited", status="pass", expected=f"<= {accredited}", actual=total_valid, difference=0, message="Total valid does not exceed accredited.", severity="info"))
        else:
            checks.append(VerificationCheck(check="valid_le_accredited", status="fail", expected=f"<= {accredited}", actual=total_valid, difference=total_valid-accredited, message="Total valid exceeds accredited — flag for review.", severity="error"))

    # 6. Missing fields
    for k in ("registered", "accredited", "total_valid"):
        if gv(k) is None:
            checks.append(VerificationCheck(check=f"missing_{k}", status="fail", expected="present", actual=None, message=f"Missing {k}.", severity="warning"))

    return checks

def needs_human_review(checks: List[VerificationCheck], low_conf_fields: int = 0) -> bool:
    return any(c.status == "fail" and c.severity in ("warning", "error") for c in checks) or low_conf_fields > 0
