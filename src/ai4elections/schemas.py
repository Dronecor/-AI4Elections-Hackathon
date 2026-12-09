"""Pydantic schemas for Result Trail EC8A pipeline.
Preserves raw OCR and normalised values separately, as required by the brief.
"""
from __future__ import annotations
from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel, Field

class BoundingBox(BaseModel):
    x: int = Field(..., description="Left in pixels")
    y: int = Field(..., description="Top in pixels")
    w: int = Field(..., description="Width in pixels")
    h: int = Field(..., description="Height in pixels")
    page_w: Optional[int] = None
    page_h: Optional[int] = None

class FieldReading(BaseModel):
    """One extracted field with provenance."""
    field_name: str
    raw_text: Optional[str] = Field(None, description="Raw OCR, never silently corrected")
    normalised: Optional[Any] = Field(None, description="Parsed value after normalisation")
    confidence: Optional[float] = Field(None, ge=0, le=1)
    bbox: Optional[BoundingBox] = None
    reviewer_corrected: Optional[Any] = None
    needs_review: bool = False

class PartyResult(BaseModel):
    s_n: Optional[int] = None
    party_name_raw: Optional[str] = None
    party_name_normalised: Optional[str] = None
    party_confidence: Optional[float] = Field(None, ge=0, le=1)
    votes_raw: Optional[str] = None
    votes: Optional[int] = None
    vote_confidence: Optional[float] = Field(None, ge=0, le=1)
    bbox_party: Optional[BoundingBox] = None
    bbox_votes_figures: Optional[BoundingBox] = None
    bbox_votes_words: Optional[BoundingBox] = None
    needs_review: bool = False
    review_reason: Optional[str] = None

class PollingUnit(BaseModel):
    state: Optional[str] = None
    lga: Optional[str] = None
    registration_area: Optional[str] = None
    polling_unit_name: Optional[str] = None
    state_code: Optional[str] = None
    lga_code: Optional[str] = None
    ra_code: Optional[str] = None
    pu_code: Optional[str] = None
    serial: Optional[str] = None

class VerificationCheck(BaseModel):
    check: str
    status: Literal["pass", "fail", "unknown"] = "unknown"
    expected: Optional[Any] = None
    actual: Optional[Any] = None
    difference: Optional[Any] = None
    message: str = ""
    severity: Literal["info", "warning", "error"] = "warning"

class AnomalyFlag(BaseModel):
    flag: str
    message: str
    severity: Literal["info", "warning"] = "warning"
    evidence: Optional[Dict[str, Any]] = None

class ReviewItem(BaseModel):
    level: Literal["ok", "needs_review", "blocked"] = "ok"
    reasons: List[str] = Field(default_factory=list)

class EC8AResult(BaseModel):
    document_type: Literal["EC8A", "EC60", "UNKNOWN"] = "EC8A"
    source_image: str
    polling_unit: PollingUnit = Field(default_factory=PollingUnit)
    accounting: Dict[str, FieldReading] = Field(default_factory=dict)
    party_results: List[PartyResult] = Field(default_factory=list)
    verification: List[VerificationCheck] = Field(default_factory=list)
    anomalies: List[AnomalyFlag] = Field(default_factory=list)
    review: ReviewItem = Field(default_factory=ReviewItem)
    pipeline_meta: Dict[str, Any] = Field(default_factory=dict)
