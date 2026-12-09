from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.db import get_db
from app.models import PollingUnit
from typing import Optional

router = APIRouter(prefix="/api/polling-units", tags=["polling_units"])

@router.get("")
def list_units(state: Optional[str] = None, lga: Optional[str] = None, ward: Optional[str] = None, q: Optional[str] = None, limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(PollingUnit)
    if state:
        query = query.filter(PollingUnit.state == state)
    if lga:
        query = query.filter(PollingUnit.lga == lga)
    if ward:
        query = query.filter(PollingUnit.ward == ward)
    if q:
        like = f"%{q}%"
        query = query.filter((PollingUnit.code.ilike(like)) | (PollingUnit.name.ilike(like)) | (PollingUnit.ward.ilike(like)))
    return query.limit(limit).all()

@router.get("/{code}")
def get_unit(code: str, db: Session = Depends(get_db)):
    pu = db.query(PollingUnit).filter(PollingUnit.code == code).first()
    if not pu:
        from fastapi import HTTPException
        raise HTTPException(404, "Polling unit not found")
    return pu

@router.get("/meta/states")
def states(db: Session = Depends(get_db)):
    return [r[0] for r in db.query(PollingUnit.state).distinct().all()]

@router.get("/meta/lgas")
def lgas(state: str, db: Session = Depends(get_db)):
    return [r[0] for r in db.query(PollingUnit.lga).filter(PollingUnit.state == state).distinct().all()]
