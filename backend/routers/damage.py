"""Damage analysis router."""
from fastapi import APIRouter, Depends, File, UploadFile
from typing import List
from rate_limit import rate_limit
from schemas.common import SuccessResponse
from services import damage_service
from services.photo_service import save_photos

router = APIRouter()


@router.post("/analyze", response_model=SuccessResponse, dependencies=[Depends(rate_limit)])
def analyze_damage(files: List[UploadFile] = File(...)):
    """Analyze vehicle photos for damage."""
    paths = save_photos(files)
    try:
        return SuccessResponse(data=damage_service.analyze_damage([str(p) for p in paths]))
    finally:
        for path in paths:
            path.unlink(missing_ok=True)
