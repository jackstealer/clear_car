"""File upload router."""
from fastapi import APIRouter, Depends, File, UploadFile
from typing import List
from rate_limit import rate_limit
from schemas.common import SuccessResponse
from services.photo_service import save_photos

router = APIRouter()


@router.post("/photos", response_model=SuccessResponse, dependencies=[Depends(rate_limit)])
def upload_photos(files: List[UploadFile] = File(...)):
    """Upload vehicle photos. The returned names are accepted by /report/create."""
    return SuccessResponse(
        data={"photo_urls": [f"/uploads/{path.name}" for path in save_photos(files)]}
    )
