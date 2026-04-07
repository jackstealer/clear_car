"""Damage analysis router."""
from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import List
from schemas.common import SuccessResponse
from services import damage_service
from pathlib import Path
import shutil
import uuid
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/analyze", response_model=SuccessResponse)
async def analyze_damage(files: List[UploadFile] = File(...)):
    """Analyze vehicle photos for damage."""
    try:
        if len(files) > 6:
            raise HTTPException(status_code=400, detail="Maximum 6 photos allowed")
        
        # Save uploaded files temporarily
        temp_paths = []
        upload_dir = Path("uploads/temp")
        upload_dir.mkdir(parents=True, exist_ok=True)
        
        for file in files:
            file_path = upload_dir / f"{uuid.uuid4()}_{file.filename}"
            with file_path.open("wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            temp_paths.append(str(file_path))
        
        # Analyze damage
        result = await damage_service.analyze_damage(temp_paths)
        
        # Cleanup temp files
        for path in temp_paths:
            Path(path).unlink(missing_ok=True)
        
        return SuccessResponse(data=result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error analyzing damage: {e}")
        raise HTTPException(status_code=500, detail="Failed to analyze damage")
