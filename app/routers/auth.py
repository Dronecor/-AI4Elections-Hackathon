from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import User, AuditLog
from app.schemas_api import RegisterIn, LoginIn, TokenOut, UserOut
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from datetime import datetime, timezone

router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=UserOut)
def register(data: RegisterIn, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already registered")
    if data.role not in ("official", "senior", "admin"):
        data.role = "official"
    u = User(email=data.email, password_hash=hash_password(data.password), full_name=data.full_name, phone=data.phone, role=data.role)
    db.add(u); db.commit(); db.refresh(u)
    db.add(AuditLog(user_id=u.id, action="register", target=u.email)); db.commit()
    return u

@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, db: Session = Depends(get_db)):
    u = db.query(User).filter(User.email == data.email).first()
    if not u or not verify_password(data.password, u.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not u.is_active:
        raise HTTPException(403, "Account disabled")
    token = create_access_token({"sub": u.email, "role": u.role})
    db.add(AuditLog(user_id=u.id, action="login", target=u.email)); db.commit()
    return {"access_token": token, "token_type": "bearer"}

@router.get("/me", response_model=UserOut)
def me(current: User = Depends(get_current_user)):
    if not current:
        raise HTTPException(401, "Not authenticated")
    return current
