"""Validation and storage of uploaded vehicle photos."""
from io import BytesIO
from pathlib import Path
import time
from typing import List
import uuid
from fastapi import HTTPException, UploadFile
from PIL import Image
from config import settings

_EXTENSIONS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}

# Photos are deleted once their report is done; this catches uploads that never got a report
_ABANDONED_AFTER_SECONDS = 24 * 60 * 60


def save_photos(files: List[UploadFile]) -> List[Path]:
    """Validate every photo, then store them under generated names."""
    if len(files) > settings.MAX_PHOTOS_PER_REPORT:
        raise HTTPException(
            status_code=400,
            detail=f"Maximum {settings.MAX_PHOTOS_PER_REPORT} photos allowed"
        )

    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    photos = []
    for file in files:
        content = file.file.read(max_bytes + 1)
        if len(content) > max_bytes:
            raise HTTPException(
                status_code=413,
                detail=f"Each photo must be under {settings.MAX_FILE_SIZE_MB} MB"
            )
        # The client's filename and content type are untrusted: go by the bytes
        try:
            with Image.open(BytesIO(content), formats=list(_EXTENSIONS)) as image:
                extension = _EXTENSIONS[image.format]
                image.verify()
        except Exception:
            raise HTTPException(status_code=400, detail="Only JPEG, PNG or WebP images allowed")
        photos.append((content, extension))

    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    _delete_abandoned(upload_dir)
    paths = []
    for content, extension in photos:
        path = upload_dir / f"{uuid.uuid4()}.{extension}"
        path.write_bytes(content)
        paths.append(path)
    return paths


def _delete_abandoned(upload_dir: Path) -> None:
    cutoff = time.time() - _ABANDONED_AFTER_SECONDS
    for path in upload_dir.iterdir():
        # Only files this module wrote: UPLOAD_DIR may hold others
        if path.suffix.lstrip(".") not in _EXTENSIONS.values() or not _is_uuid(path.stem):
            continue
        try:
            if path.stat().st_mtime < cutoff:
                path.unlink()
        except FileNotFoundError:
            pass  # another request or the worker deleted it first


def _is_uuid(value: str) -> bool:
    try:
        return str(uuid.UUID(value)) == value
    except ValueError:
        return False
