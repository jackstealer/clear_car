"""Negotiation script router."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from database import get_db
from schemas.common import SuccessResponse
from models.report import Report
from services import negotiate_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


class NegotiateRequest(BaseModel):
    report_id: str


@router.post("/generate", response_model=SuccessResponse)
async def generate_negotiation(
    request: NegotiateRequest,
    db: Session = Depends(get_db)
):
    """Generate negotiation script from report."""
    try:
        report = db.query(Report).filter(Report.id == request.report_id).first()
        
        if not report:
            raise HTTPException(status_code=404, detail="Report not found")
        
        if report.status != 'completed':
            raise HTTPException(status_code=400, detail="Report not completed yet")
        
        # Extract vehicle info
        rto_data = report.rto_data or {}
        vehicle_info = {
            'make': rto_data.get('make', 'Unknown'),
            'model': rto_data.get('model', 'Unknown'),
            'year': rto_data.get('year', 2020)
        }
        
        # Generate script
        result = await negotiate_service.generate_negotiation_script(
            vehicle_info=vehicle_info,
            rto_data=report.rto_data or {},
            damage_data=report.damage_data or {},
            price_data=report.price_data or {},
            maintenance_data=report.maintenance_data or {}
        )
        
        return SuccessResponse(data=result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating negotiation: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate negotiation")
