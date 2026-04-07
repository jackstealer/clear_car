"""Vehicle history router."""
from fastapi import APIRouter, HTTPException
from schemas.common import SuccessResponse
from services import rto_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/history/{vehicle_number}", response_model=SuccessResponse)
async def get_vehicle_history(vehicle_number: str):
    """Get vehicle history from RTO."""
    try:
        vehicle_number = vehicle_number.upper()
        history = await rto_service.fetch_vehicle_history(vehicle_number)
        return SuccessResponse(data=history)
    except Exception as e:
        logger.error(f"Error fetching vehicle history: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch vehicle history")
