"""Report schemas."""
import re
from typing import Annotated, List, Optional
from pydantic import BaseModel, BeforeValidator, Field

# State series (MH02AB1234, DL1CAB1234) and Bharat series (22BH1234AA)
VEHICLE_NUMBER_PATTERN = (
    r'^(?:[A-Z]{2}[0-9]{1,2}[A-Z]{1,3}[0-9]{4}|[0-9]{2}BH[0-9]{4}[A-Z]{1,2})$'
)

VehicleNumber = Annotated[
    str,
    BeforeValidator(lambda v: re.sub(r'[\s-]', '', v).upper() if isinstance(v, str) else v),
    Field(pattern=VEHICLE_NUMBER_PATTERN),
]

# Only names handed out by the upload endpoint, so a request cannot read other files
PhotoUrl = Annotated[str, Field(pattern=r'^/uploads/[0-9a-f-]{36}\.(?:jpg|png|webp)$')]


class ReportCreate(BaseModel):
    """Request to create a new report."""
    vehicle_number: VehicleNumber
    asking_price: Optional[int] = Field(default=None, ge=10_000, le=1_000_000_000)
    photo_urls: List[PhotoUrl] = Field(default_factory=list, max_length=6)
