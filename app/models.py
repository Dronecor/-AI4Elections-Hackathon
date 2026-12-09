from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db import Base

def utcnow():
    return datetime.now(timezone.utc)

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
    status = Column(String, default="submitted")  # draft, submitted, processing, flagged, reviewed, approved, published
    manual_data = Column(JSON)
    ai_data = Column(JSON)
    verification_report = Column(JSON)
    image_path = Column(String)
    image_hash = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    accuracy = Column(Float)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
    official = relationship("User", foreign_keys=[official_id])
    pu = relationship("PollingUnit")
    election = relationship("Election")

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

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    action = Column(String)
    target = Column(String)
    detail = Column(Text)
    created_at = Column(DateTime, default=utcnow)
