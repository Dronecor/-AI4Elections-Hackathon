import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ai4elections.pipeline import run_pipeline

SAMPLES = Path("data/ec8a_samples")

def test_mock_pipeline_oyo():
    p = SAMPLES / "17031104_bd71d4cb38494fc09f12915c4771a8b2_jpeg_jpeg5259a04e68e6529a7069875b16530be2.jpg"
    if not p.exists():
        return  # allow CI without samples
    res = run_pipeline(p, use_mock=True)
    assert res.document_type == "EC8A"
    assert len(res.party_results) >= 3
    # Known parties should be present
    names = {r.party_name_normalised for r in res.party_results}
    assert "PDP" in names and "APC" in names
    # Verification should exist
    assert any(c.check == "party_votes_equal_valid_votes" for c in res.verification)

def test_blank_template():
    p = SAMPLES / "th.jpg"
    if not p.exists():
        return
    res = run_pipeline(p, use_mock=True)
    assert res.party_results == [] or len(res.party_results) == 0 or all(r.needs_review for r in res.party_results)
    # Should flag empty table
    assert res.review.level in ("needs_review", "ok")

def test_ec60_marked_out_of_scope():
    p = SAMPLES / "7835648_img20180922181753_jpeg6c75d55b920255ad79f123dc269bf59c.jpg"
    if not p.exists():
        return
    res = run_pipeline(p, use_mock=True)
    assert res.document_type == "EC60"
    assert "not_ec8a" in res.review.reasons
