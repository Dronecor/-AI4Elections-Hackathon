"""Party-to-vote mapping using row geometry.
Each party row bbox is split into party/figures/words columns and read separately.
Mapping does not rely on OCR read order.
"""
from __future__ import annotations
from typing import List, Dict, Any, Optional
from pathlib import Path

from .layout import Region, row_columns
from .schemas import BoundingBox, PartyResult
from .ocr import OcrResult, normalise_party, parse_int

KNOWN_PARTIES = {"A","AA","AAC","ADC","ADP","APC","APGA","APM","APP","BP","LP","NNPP","NRM","PDP","PRP","SDP","YPP","ZLP"}

def map_party_rows(row_regions: List[Region], ocr_results: Dict[str, List[OcrResult]]) -> List[PartyResult]:
    """ocr_results keys: party, figures, words — each aligned by row index order."""
    party_ocrs = ocr_results.get("party", [])
    fig_ocrs = ocr_results.get("figures", [])
    words_ocrs = ocr_results.get("words", [])

    out: List[PartyResult] = []
    for idx, reg in enumerate(row_regions):
        # Row index aligned
        p_ocr = party_ocrs[idx] if idx < len(party_ocrs) else OcrResult(text="", confidence=0.0, engine="none", raw={})
        f_ocr = fig_ocrs[idx] if idx < len(fig_ocrs) else OcrResult(text="", confidence=0.0, engine="none", raw={})
        w_ocr = words_ocrs[idx] if idx < len(words_ocrs) else OcrResult(text="", confidence=0.0, engine="none", raw={})

        party_raw = p_ocr.text.strip()
        party_norm, party_conf_adj = normalise_party(party_raw)
        party_conf = round(min(1.0, (p_ocr.confidence * 0.8 + party_conf_adj * 0.2)), 3) if party_raw else 0.0
        # If raw empty, mark for review rather than guessing
        needs = False
        reasons = []
        if not party_raw:
            needs = True
            reasons.append("empty_party_text")
        elif party_norm not in KNOWN_PARTIES and party_conf < 0.65:
            needs = True
            reasons.append("uncertain_party")

        votes, vote_conf_adj = parse_int(f_ocr.text)
        vote_conf = round(min(1.0, (f_ocr.confidence * 0.85 + vote_conf_adj * 0.15)), 3) if f_ocr.text.strip() else 0.0
        if f_ocr.text.strip() == "" or votes is None:
            # Dash or blank means zero with low confidence
            if f_ocr.text.strip() in {"-", "—", ""}:
                votes = 0
                vote_conf = 0.60
            else:
                needs = True
                reasons.append("unreadable_votes")

        # Cross-check figures vs words length hint (cheap)
        if votes is not None and w_ocr.text:
            w = w_ocr.text.upper()
            if votes == 0 and "ZERO" not in w:
                # mismatch
                needs = True
                reasons.append("figures_words_mismatch_zero")

        cols = row_columns(reg.bbox)
        pr = PartyResult(
            s_n=idx+1,
            party_name_raw=party_raw or None,
            party_name_normalised=party_norm,
            party_confidence=party_conf,
            votes_raw=f_ocr.text,
            votes=votes,
            vote_confidence=vote_conf,
            bbox_party=cols["party"],
            bbox_votes_figures=cols["figures"],
            bbox_votes_words=cols["words"],
            needs_review=needs or vote_conf < 0.60 or party_conf < 0.55,
            review_reason="; ".join(reasons) if reasons else None,
        )
        # Keep only rows where party looks like a known code or confidence > 0.4
        # Blank template rows will be filtered by caller
        out.append(pr)
    return out

def filter_empty_rows(results: List[PartyResult], min_party_conf: float = 0.40) -> List[PartyResult]:
    kept = []
    for r in results:
        if r.party_name_raw and r.party_name_raw.strip():
            if (r.party_name_normalised in KNOWN_PARTIES) or (r.party_confidence or 0) >= min_party_conf:
                kept.append(r)
            elif len(results) < 4:
                kept.append(r)
        elif r.votes is not None and r.votes != 0:
            # Votes present but party unreadable — keep as needs_review
            r.needs_review = True
            kept.append(r)
    # If blank template, nothing kept is fine
    return kept
