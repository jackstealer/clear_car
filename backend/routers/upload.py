"""File upload router."""
from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import List
from schemas.common import SuccessResponse
from pathlib import Path
import shutil
import uuid
from config import settings
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/photos", response_model=SuccessResponse)
async def upload_photos(files: List[UploadFile] = File(...)):
    """Upload vehicle photos."""
    try:
        if len(files) > settings.MAX_PHOTOS_PER_REPORT:
            raise HTTPException(
                status_code=400,
                detail=f"Maximum {settings.MAX_PHOTOS_PER_REPORT} photos allowed"
            )
        
        upload_dir = Path(settings.UPLOAD_DIR)
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        uploaded_urls = []
        
        for file in files:
            # Validate file type
            if not file.content_type.startswith('image/'):
                raise HTTPException(status_code=400, detail="Only image files allowed")
            
            # Generate unique filename
            file_ext = Path(file.filename).suffix
            unique_filename = f"{uuid.uuid4()}{file_ext}"
            file_path = upload_dir / unique_filename
            
            # Save file
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            # Return relative path (in production, would be S3 URL)
            uploaded_urls.append(f"/uploads/{unique_filename}")
        
        return SuccessResponse(data={"photo_urls": uploaded_urls})
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading photos: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload photos")
