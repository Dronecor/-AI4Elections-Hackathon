from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db import Base

def utcnow():
    return datetime.now(timezone.utc)

# ---------------------------------------------------------------------------
# 9-category flag taxonomy derived from verification.py verify() checks.
# These are the canonical categories; the Flag.category column accepts any
# string so anomaly/geofence/duplicate flags remain storable without migration.
# ---------------------------------------------------------------------------
FLAG_CATEGORIES = (
    "party_votes_equal_valid_votes",
    "ballot_accounting_total_used",
    "ballot_balance_issued",
    "accredited_le_registered",
    "used_le_accredited",
    "valid_le_accredited",
    "missing_registered",
    "missing_accredited",
    "missing_total_valid",
    # extended — produced by anomaly/checks helpers, kept queryable
    "duplicate_image_exact",
    "duplicate_image_near",
    "flag_accredited_gt_registered",
    "flag_sum_mismatch",
    "flag_round_numbers",
    "flag_duplicate_of_previous",
    "missing_polling_unit_field",
    "missing_accounting_field",
    "empty_party_table",
)

FLAG_SEVERITIES = ("info", "warning", "error", "critical", "high", "medium")
FLAG_STATUSES = ("open", "investigating", "resolved", "dismissed", "under_review")


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String)
    role = Column(String, nullable=False)  # official, senior, admin
    is_active = Column(Boolean, default=True)
    is_verified_official = Column(Boolean, default=False)
    created_at = Column(DateTime, default=utcnow)

    # backrefs
    flags_resolved = relationship("Flag", foreign_keys="Flag.resolved_by", back_populates="resolver")
    flags_assigned = relationship("Flag", foreign_keys="Flag.assigned_to", back_populates="assignee")


class PollingUnit(Base):
    __tablename__ = "polling_units"
    id = Column(Integer, primary_key=True, index=True)
    state = Column(String, index=True)
    lga = Column(String, index=True)
    ward = Column(String, index=True)
    name = Column(String)
    code = Column(String, unique=True, index=True)
    registered_voters = Column(Integer, default=0)
    lat = Column(Float)
    lng = Column(Float)


class Voter(Base):
    """Demo voter register for the polling-unit finder.

    Every record is made up (see app/seed_voters.py). The real register belongs to INEC and
    is personal data under the Nigeria Data Protection Act 2023; it is never loaded here.
    """
    __tablename__ = "voter_register"
    id = Column(Integer, primary_key=True, index=True)
    vin = Column(String(19), unique=True, index=True, nullable=False)   # Voter Identification Number on the PVC
    surname = Column(String, index=True, nullable=False)
    other_names = Column(String)
    dob = Column(String, index=True)            # YYYY-MM-DD
    state = Column(String, index=True)          # state of registration
    pu_id = Column(Integer, ForeignKey("polling_units.id"), nullable=False, index=True)


class Election(Base):
    __tablename__ = "elections"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    date = Column(String)


class VerificationApplication(Base):
    __tablename__ = "verification_applications"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    full_name = Column(String)
    id_number = Column(String)
    phone = Column(String)
    state = Column(String)
    lga = Column(String)
    ward = Column(String)
    pu_code = Column(String)
    election_ref = Column(String)
    status = Column(String, default="pending")  # pending, under_review, verified, rejected, suspended
    reason = Column(Text)
    created_at = Column(DateTime, default=utcnow)
    reviewed_at = Column(DateTime)
    reviewer_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", foreign_keys=[user_id])
    reviewer = relationship("User", foreign_keys=[reviewer_id])


class Submission(Base):
    __tablename__ = "submissions"
    id = Column(Integer, primary_key=True, index=True)
    official_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    pu_id = Column(Integer, ForeignKey("polling_units.id"), nullable=False)
    election_id = Column(Integer, ForeignKey("elections.id"))
    status = Column(String, default="submitted", index=True)  # draft, submitted, processing, flagged, reviewed, approved, published, pending_review, ready_for_verification, returned_for_correction
    manual_data = Column(JSON)
    ai_data = Column(JSON)
    verification_report = Column(JSON)
    image_path = Column(String)
    image_hash = Column(String, index=True)
    lat = Column(Float)
    lng = Column(Float)
    accuracy = Column(Float)
    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    approval_note = Column(Text, nullable=True)
    published_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    published_at = Column(DateTime, nullable=True)
    publication_note = Column(Text, nullable=True)
    review_note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
    official = relationship("User", foreign_keys=[official_id])
    pu = relationship("PollingUnit")
    election = relationship("Election")

    # relationships to new tables
    flags = relationship("Flag", back_populates="submission", cascade="all, delete-orphan")
    review_records = relationship("ReviewRecord", back_populates="submission", cascade="all, delete-orphan")
    publication_records = relationship("PublicationRecord", back_populates="submission", cascade="all, delete-orphan")


class Flag(Base):
    """Queryable flag for one failed/unknown verification check.

    One row per check that did not pass, persisted at submission creation
    so dashboards can filter by category / severity / state without
    parsing verification_report JSON. Supports both `category`/`flag_type` naming via aliases.
    """
    __tablename__ = "flags"
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False, index=True)
    # 9-category taxonomy + extended anomaly categories — dual columns for compatibility
    category = Column(String, nullable=True, index=True)
    flag_type = Column(String, nullable=True, index=True)
    severity = Column(String, nullable=False, default="warning", index=True)  # info, warning, error, critical, high, medium
    status = Column(String, nullable=False, default="open", index=True)  # open, investigating, resolved, dismissed, under_review
    # original check fields for audit
    check_name = Column(String, index=True)
    title = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    evidence = Column(JSON, nullable=True)
    field = Column(String, nullable=True, index=True)
    expected = Column(Text)  # JSON-serialised — legacy alias for expected_value
    actual = Column(Text)  # legacy alias for actual_value
    expected_value = Column(Text, nullable=True)
    actual_value = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    difference = Column(Text, nullable=True)
    message = Column(Text, nullable=True)
    detail = Column(JSON, nullable=True)  # extra evidence (e.g. hash, bbox) — legacy alias for evidence
    # resolution workflow
    resolved = Column(Boolean, default=False, index=True)
    resolved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolution_note = Column(Text, nullable=True)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    assigned_reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=utcnow, index=True)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)

    submission = relationship("Submission", back_populates="flags")
    resolver = relationship("User", foreign_keys=[resolved_by], back_populates="flags_resolved")
    assignee = relationship("User", foreign_keys=[assigned_to], back_populates="flags_assigned")

    __table_args__ = (
        Index("ix_flags_submission_category", "submission_id", "category"),
        Index("ix_flags_severity_status", "severity", "status"),
        Index("ix_flags_flag_type", "flag_type"),
    )


class ReviewRecord(Base):
    """Immutable history of every review/approval/rejection action."""
    __tablename__ = "review_records"
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    action = Column(String, nullable=True, index=True)  # legacy alias for decision
    decision = Column(String, nullable=True, index=True)  # reviewed, approved, rejected, under_review
    reason = Column(Text, nullable=True)
    comment = Column(Text, nullable=True)
    corrected_data = Column(JSON, nullable=True)
    previous_status = Column(String, nullable=True)
    new_status = Column(String, index=True, nullable=True)
    created_at = Column(DateTime, default=utcnow, index=True)

    submission = relationship("Submission", back_populates="review_records")
    reviewer = relationship("User", foreign_keys=[reviewer_id])


class PublicationRecord(Base):
    """Immutable history of publish / unpublish / republish actions."""
    __tablename__ = "publication_records"
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False, index=True)
    publisher_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    published_by = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    action = Column(String, nullable=True, index=True)  # legacy alias
    publication_status = Column(String, nullable=True, index=True)  # published, unpublished, republished
    detail = Column(Text, nullable=True)
    publication_note = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow, index=True)
    published_at = Column(DateTime, nullable=True, index=True)

    submission = relationship("Submission", back_populates="publication_records")
    publisher = relationship("User", foreign_keys=[publisher_id])


class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    action = Column(String, index=True)
    target = Column(String, index=True)
    target_id = Column(String, index=True)  # new: structured target id
    target_type = Column(String, index=True)  # new: submission, flag, user, etc
    entity_type = Column(String, index=True)  # compat alias for target_type
    entity_id = Column(String, index=True)  # compat alias for target_id
    previous_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)
    reason = Column(Text, nullable=True)
    detail = Column(Text)
    created_at = Column(DateTime, default=utcnow, index=True)

    user = relationship("User", foreign_keys=[user_id])


class AuditRecord(Base):
    """Extended audit trail with FK to submission/flag for dashboard queries.

    Kept as a separate table so existing audit_logs rows are preserved untouched.
    New code should write to both tables (or at least AuditRecord) for richer queries.
    AuditLog remains the legacy table; AuditRecord is the queryable replacement.
    """
    __tablename__ = "audit_records"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    action = Column(String, nullable=False, index=True)
    entity_type = Column(String, index=True)  # submission, flag, review, publication, user
    entity_id = Column(String, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id", ondelete="SET NULL"), nullable=True, index=True)
    flag_id = Column(Integer, ForeignKey("flags.id", ondelete="SET NULL"), nullable=True, index=True)
    detail = Column(Text)
    ip_address = Column(String, nullable=True)
    created_at = Column(DateTime, default=utcnow, index=True)

    user = relationship("User", foreign_keys=[user_id])
    submission = relationship("Submission", foreign_keys=[submission_id])
    flag = relationship("Flag", foreign_keys=[flag_id])

    __table_args__ = (
        Index("ix_audit_records_entity", "entity_type", "entity_id"),
        Index("ix_audit_records_action_created", "action", "created_at"),
    )


class Announcement(Base):
    __tablename__ = "announcements"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    body = Column(Text)
    created_at = Column(DateTime, default=utcnow)


class FAQ(Base):
    __tablename__ = "faqs"
    id = Column(Integer, primary_key=True, index=True)
    question = Column(String)
    answer = Column(Text)
