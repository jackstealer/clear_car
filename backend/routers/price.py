"""Price checking router."""
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from database import get_db
from schemas.common import SuccessResponse
from services import price_service

router = APIRouter()


@router.get("/check", response_model=SuccessResponse)
def check_price(
    make: str = Query(...),
    model: str = Query(...),
    year: int = Query(..., ge=1950),
    mileage: int = Query(..., ge=0),
    fuel: str = Query(...),
    city: str = Query(...),
    asking_price: int = Query(None, gt=0),
    db: Session = Depends(get_db)
):
    """Check if price is fair."""
    if year > date.today().year:
        raise HTTPException(status_code=422, detail="year is in the future")
    return SuccessResponse(data=price_service.check_price(
        db=db,
        make=make,
        model=model,
        year=year,
        mileage=mileage,
        fuel_type=fuel,
        city=city,
        asking_price=asking_price
    ))
