import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.stem import StemType


class StemOut(BaseModel):
    id: uuid.UUID
    stem_type: StemType
    created_at: datetime

    model_config = {"from_attributes": True}
