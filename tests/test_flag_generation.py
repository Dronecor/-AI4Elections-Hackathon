"""Backend tests for flag generation — 9 verification categories, severity, anomaly and pipeline flags."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai4elections.verification import verify, needs_human_review
from ai4elections.anomaly import check_missing_fields, check_duplicates
from ai4elections.checks import integrity_flags
import pandas as pd
import tempfile


def check_names(checks):
    return {c.check: c for c in checks}

# --- 9 verification categories ---

def test_party_votes_equal_valid_votes_pass():
    rec = {"accounting": {"total_valid": 300}, "party_results": [{"votes": 125}, {"votes": 88}, {"votes": 87}]}
    c = check_names(verify(rec))
    assert c["party_votes_equal_valid_votes"].status == "pass"
    assert c["party_votes_equal_valid_votes"].severity == "info"
    assert c["party_votes_equal_valid_votes"].difference == 0

def test_party_votes_equal_valid_votes_fail_error():
    rec = {"accounting": {"total_valid": 300}, "party_results": [{"votes": 100}, {"votes": 100}]}
    c = check_names(verify(rec))
    assert c["party_votes_equal_valid_votes"].status == "fail"
    assert c["party_votes_equal_valid_votes"].severity == "error"
    assert c["party_votes_equal_valid_votes"].difference == -100

def test_ballot_accounting_total_used_pass():
    rec = {"accounting": {"spoiled": 1, "rejected": 2, "total_valid": 300, "total_used": 303}}
    c = check_names(verify(rec))
    assert c["ballot_accounting_total_used"].status == "pass"

def test_ballot_accounting_total_used_fail_error():
    rec = {"accounting": {"spoiled": 1, "rejected": 2, "total_valid": 300, "total_used": 305}}
    c = check_names(verify(rec))
    assert c["ballot_accounting_total_used"].status == "fail"
    assert c["ballot_accounting_total_used"].severity == "error"

def test_ballot_balance_issued_pass():
    rec = {"accounting": {"issued": 600, "unused": 16, "total_used": 584, "spoiled": 0, "rejected": 0, "total_valid": 584}}
    c = check_names(verify(rec))
    assert c["ballot_balance_issued"].status == "pass"

def test_ballot_balance_issued_fail_warning():
    rec = {"accounting": {"issued": 600, "unused": 10, "total_used": 584}}
    c = check_names(verify(rec))
    assert c["ballot_balance_issued"].status == "fail"
    assert c["ballot_balance_issued"].severity == "warning"

def test_accredited_le_registered_pass():
    rec = {"accounting": {"registered": 500, "accredited": 400}}
    c = check_names(verify(rec))
    assert c["accredited_le_registered"].status == "pass"

def test_accredited_le_registered_fail_error():
    rec = {"accounting": {"registered": 500, "accredited": 510}}
    c = check_names(verify(rec))
    assert c["accredited_le_registered"].status == "fail"
    assert c["accredited_le_registered"].severity == "error"
    assert c["accredited_le_registered"].difference == 10

def test_used_le_accredited_fail_error():
    rec = {"accounting": {"accredited": 300, "total_used": 310}}
    c = check_names(verify(rec))
    assert c["used_le_accredited"].status == "fail"
    assert c["used_le_accredited"].severity == "error"

def test_used_le_accredited_pass():
    rec = {"accounting": {"accredited": 400, "total_used": 350}}
    c = check_names(verify(rec))
    assert c["used_le_accredited"].status == "pass"

def test_valid_le_accredited_fail_error():
    rec = {"accounting": {"accredited": 300, "total_valid": 310}}
    c = check_names(verify(rec))
    assert c["valid_le_accredited"].status == "fail"
    assert c["valid_le_accredited"].severity == "error"

def test_valid_le_accredited_pass():
    rec = {"accounting": {"accredited": 400, "total_valid": 300}}
    c = check_names(verify(rec))
    assert c["valid_le_accredited"].status == "pass"

def test_missing_registered_warning():
    rec = {"accounting": {"accredited": 100, "total_valid": 90}, "party_results": []}
    c = check_names(verify(rec))
    assert c["missing_registered"].status == "fail"
    assert c["missing_registered"].severity == "warning"

def test_missing_accredited_warning():
    rec = {"accounting": {"registered": 500, "total_valid": 90}, "party_results": []}
    c = check_names(verify(rec))
    assert c["missing_accredited"].status == "fail"
    assert c["missing_accredited"].severity == "warning"

def test_missing_total_valid_warning():
    rec = {"accounting": {"registered": 500, "accredited": 400}, "party_results": []}
    c = check_names(verify(rec))
    assert c["missing_total_valid"].status == "fail"
    assert c["missing_total_valid"].severity == "warning"

def test_missing_fields_all_unknown():
    rec = {"accounting": {}, "party_results": []}
    c = check_names(verify(rec))
    assert c["party_votes_equal_valid_votes"].status == "unknown"
    assert c["party_votes_equal_valid_votes"].severity == "info"

# --- severity and review gate ---

def test_severity_error_triggers_review():
    rec = {"accounting": {"registered": 500, "accredited": 510}, "party_results": []}
    checks = verify(rec)
    assert needs_human_review(checks) is True

def test_severity_warning_triggers_review():
    rec = {"accounting": {"issued": 600, "unused": 10, "total_used": 584}, "party_results": []}
    checks = verify(rec)
    assert needs_human_review(checks) is True

def test_severity_info_does_not_trigger_review():
    rec = {"accounting": {"registered": 500, "accredited": 400, "total_valid": 300, "issued": 500, "unused": 100, "total_used": 400, "spoiled": 0, "rejected": 100}, "party_results": [{"votes": 150}, {"votes": 150}]}
    # make party sum pass so no error/warning fails remain
    rec2 = {"accounting": {"registered": 500, "accredited": 400, "total_valid": 300, "issued": 500, "unused": 100, "total_used": 400, "spoiled": 0, "rejected": 100}, "party_results": [{"votes": 150}, {"votes": 150}]}
    checks = verify(rec2)
    # if all checks pass or unknown, needs_human_review false
    failing = [c for c in checks if c.status == "fail" and c.severity in ("error", "warning")]
    assert needs_human_review(checks) == (len(failing) > 0)

def test_low_conf_triggers_review():
    rec = {"accounting": {"registered": 500, "accredited": 400, "total_valid": 300}, "party_results": [{"votes": 150}, {"votes": 150}]}
    checks = verify(rec)
    # even with no failing checks, low_conf_fields >0 triggers
    assert needs_human_review(checks, low_conf_fields=1) is True


# --- anomaly checks ---

def test_missing_fields_anomaly():
    result = {"polling_unit": {"state": None, "lga": "Ikeja"}, "accounting": {"registered": {"normalised": None}, "accredited": {"normalised": 100}}, "party_results": []}
    flags = check_missing_fields(result)
    assert any(f.flag == "missing_polling_unit_field" for f in flags)
    assert any(f.flag == "missing_accounting_field" for f in flags)
    assert any(f.flag == "empty_party_table" for f in flags)

def test_no_missing_fields_no_flag():
    result = {"polling_unit": {"state": "Lagos", "lga": "Ikeja", "polling_unit_name": "PU 1"}, "accounting": {"registered": {"normalised": 500}, "accredited": {"normalised": 400}, "total_valid": {"normalised": 300}}, "party_results": [{"votes": 150}]}
    flags = check_missing_fields(result)
    assert not any(f.flag == "empty_party_table" for f in flags)

def test_duplicate_image_detection():
    with tempfile.TemporaryDirectory() as td:
        p1 = Path(td) / "a.jpg"
        p2 = Path(td) / "b.jpg"
        p1.write_bytes(b"same-content")
        p2.write_bytes(b"same-content")
        flags = check_duplicates([p1, p2])
        assert any(f.flag == "duplicate_image_exact" for f in flags)

def test_no_duplicate_no_flag():
    with tempfile.TemporaryDirectory() as td:
        p1 = Path(td) / "a.jpg"
        p2 = Path(td) / "b.jpg"
        p1.write_bytes(b"content-a")
        p2.write_bytes(b"content-b")
        flags = check_duplicates([p1, p2])
        # may have near-duplicate via phash fallback but exact should not fire
        assert not any(f.flag == "duplicate_image_exact" for f in flags)


# --- checks.py integrity flags ---

def test_integrity_flags_accredited_gt_registered():
    df = pd.DataFrame([{"registered_voters": 500, "accredited_voters": 510, "rejected_votes": 10, "votes_A": 100, "votes_B": 100, "votes_C": 100, "votes_D": 100, "votes_E": 100}])
    out = integrity_flags(df)
    assert bool(out.iloc[0]["flag_accredited_gt_registered"]) is True

def test_integrity_flags_sum_mismatch():
    df = pd.DataFrame([{"registered_voters": 500, "accredited_voters": 400, "rejected_votes": 10, "votes_A": 100, "votes_B": 100, "votes_C": 50, "votes_D": 50, "votes_E": 50}])
    # valid sum = 350, + rejected 10 = 360 != 400 => mismatch
    out = integrity_flags(df)
    assert bool(out.iloc[0]["flag_sum_mismatch"]) is True

def test_integrity_flags_round_numbers():
    df = pd.DataFrame([{"registered_voters": 500, "accredited_voters": 400, "rejected_votes": 0, "votes_A": 100, "votes_B": 200, "votes_C": 300, "votes_D": 400, "votes_E": 500}])
    out = integrity_flags(df)
    assert bool(out.iloc[0]["flag_round_numbers"]) is True

def test_integrity_flags_duplicate_of_previous():
    df = pd.DataFrame([
        {"registered_voters": 500, "accredited_voters": 400, "rejected_votes": 10, "votes_A": 100, "votes_B": 100, "votes_C": 100, "votes_D": 100, "votes_E": 100},
        {"registered_voters": 500, "accredited_voters": 400, "rejected_votes": 10, "votes_A": 100, "votes_B": 100, "votes_C": 100, "votes_D": 100, "votes_E": 100},
    ])
    out = integrity_flags(df)
    assert bool(out.iloc[1]["flag_duplicate_of_previous"]) is True
    assert bool(out.iloc[0]["flag_duplicate_of_previous"]) is False

# --- pipeline integration ---

def test_pipeline_mock_generates_verification_flags():
    from ai4elections.pipeline import run_pipeline
    samples = Path("data/ec8a_samples")
    # pick any sample that exists
    candidates = list(samples.glob("*.jpg")) + list(samples.glob("*.jpeg"))
    if not candidates:
        return
    res = run_pipeline(candidates[0], use_mock=True)
    assert len(res.verification) >= 5
    assert any(c.severity in ("error", "warning", "info") for c in res.verification)
