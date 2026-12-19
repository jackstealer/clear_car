"""Negotiation script router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from rate_limit import rate_limit
from schemas.common import SuccessResponse
from models.report import Report
from services import negotiate_service

router = APIRouter()


class NegotiateRequest(BaseModel):
    report_id: str


@router.post("/generate", response_model=SuccessResponse, dependencies=[Depends(rate_limit)])
async def generate_negotiation(
    request: NegotiateRequest,
    db: Session = Depends(get_db)
):
    """Generate negotiation script from report."""
    report = db.query(Report).filter(Report.id == request.report_id).first()

    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if report.status != 'completed':
        raise HTTPException(status_code=400, detail="Report not completed yet")

    return SuccessResponse(data=await negotiate_service.generate_negotiation_script(
        rto_data=report.rto_data or {},
        damage_data=report.damage_data or {},
        price_data=report.price_data or {},
        maintenance_data=report.maintenance_data or {}
    ))
