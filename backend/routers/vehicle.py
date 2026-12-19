"""Vehicle history router."""
from fastapi import APIRouter, Depends, HTTPException
from rate_limit import rate_limit
from schemas.common import SuccessResponse
from schemas.report import VehicleNumber
from services import rto_service

router = APIRouter()


@router.get(
    "/history/{vehicle_number}",
    response_model=SuccessResponse,
    dependencies=[Depends(rate_limit)]
)
async def get_vehicle_history(vehicle_number: VehicleNumber):
    """Get vehicle history from RTO."""
    history = await rto_service.fetch_vehicle_history(vehicle_number)
    if history is None:
        raise HTTPException(status_code=503, detail="Vehicle records are unavailable right now")
    return SuccessResponse(data=history)
