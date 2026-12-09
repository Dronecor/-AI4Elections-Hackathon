import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ai4elections.verification import verify

def check_names(checks):
    return {c.check: c for c in checks}

def test_party_sum_pass():
    rec = {"accounting": {"total_valid": 300}, "party_results": [{"votes": 125},{"votes": 88},{"votes": 87}]}
    c = check_names(verify(rec))
    assert c["party_votes_equal_valid_votes"].status == "pass"

def test_party_sum_fail():
    rec = {"accounting": {"total_valid": 300}, "party_results": [{"votes": 100},{"votes": 100}]}
    c = check_names(verify(rec))
    assert c["party_votes_equal_valid_votes"].status == "fail"
    assert c["party_votes_equal_valid_votes"].difference == -100

def test_accredited_gt_registered():
    rec = {"accounting": {"registered": 500, "accredited": 510}}
    c = check_names(verify(rec))
    assert c["accredited_le_registered"].status == "fail"

def test_ballot_balance():
    rec = {"accounting": {"issued": 600, "unused": 16, "total_used": 584, "spoiled": 0, "rejected": 0, "total_valid": 584}}
    c = check_names(verify(rec))
    assert c["ballot_balance_issued"].status == "pass"
    assert c["ballot_accounting_total_used"].status == "pass"

def test_missing_fields_unknown():
    rec = {"accounting": {}, "party_results": []}
    c = check_names(verify(rec))
    assert c["party_votes_equal_valid_votes"].status == "unknown"
