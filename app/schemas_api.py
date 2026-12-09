from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

class RegisterIn(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    phone: Optional[str] = None
    role: str = "official"  # official, senior, admin

class LoginIn(BaseModel):
    email: EmailStr
    password: str

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserOut(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    is_verified_official: bool
    class Config:
        from_attributes = True

class VerificationIn(BaseModel):
    full_name: str
    id_number: str
    phone: str
    state: str
    lga: str
    ward: str
    pu_code: str
    election_ref: Optional[str] = None

class SubmissionIn(BaseModel):
    pu_code: str
    election_id: Optional[int] = None
    manual_data: Dict[str, Any]  # {party: votes, valid, rejected, ...}
    lat: Optional[float] = None
    lng: Optional[float] = None
    accuracy: Optional[float] = None

class PollingUnitOut(BaseModel):
    id: int
    state: str
    lga: str
    ward: str
    name: str
    code: str
    lat: Optional[float]
    lng: Optional[float]
    class Config:
        from_attributes = True
