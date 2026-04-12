import uuid
from datetime import datetime

from pydantic import BaseModel

from app.models.job import JobStatus
from app.schemas.stem import StemOut


class JobOut(BaseModel):
    id: uuid.UUID
    status: JobStatus
    model_name: str
    original_filename: str
    created_at: datetime
    completed_at: datetime | None = None
    error_message: str | None = None
    stems: list[StemOut] = []

    model_config = {"from_attributes": True}
