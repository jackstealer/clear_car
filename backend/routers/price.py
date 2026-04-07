"""Price checking router."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from schemas.common import SuccessResponse
from services import price_service
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/check", response_model=SuccessResponse)
async def check_price(
    make: str = Query(...),
    model: str = Query(...),
    year: int = Query(...),
    mileage: int = Query(...),
    fuel: str = Query(...),
    city: str = Query(...),
    asking_price: int = Query(None),
    db: Session = Depends(get_db)
):
    """Check if price is fair."""
    try:
        result = await price_service.check_price(
            db=db,
            make=make,
            model=model,
            year=year,
            mileage=mileage,
            fuel_type=fuel,
            city=city,
            asking_price=asking_price
        )
        return SuccessResponse(data=result)
    except Exception as e:
        logger.error(f"Error checking price: {e}")
        raise HTTPException(status_code=500, detail="Failed to check price")
