import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.config import settings
from app.core.deps import get_db
from app.models.job import DEMUCS_MODELS, Job, JobStatus
from app.schemas.job import JobOut
from app.worker.tasks import separate_stems

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post("", response_model=JobOut, status_code=201)
async def create_job(
    file: UploadFile,
    model_name: str = Form(default="htdemucs"),
    db: AsyncSession = Depends(get_db),
):
    if model_name not in DEMUCS_MODELS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid model. Must be one of: {', '.join(DEMUCS_MODELS)}",
        )

    storage_dir = Path(settings.storage_path) / "uploads"
    storage_dir.mkdir(parents=True, exist_ok=True)

    job_id = uuid.uuid4()
    file_ext = Path(file.filename or "audio.wav").suffix
    file_path = storage_dir / f"{job_id}{file_ext}"

    content = await file.read()
    file_path.write_bytes(content)

    job = Job(
        id=job_id,
        model_name=model_name,
        original_filename=file.filename or "audio.wav",
        input_file_path=str(file_path),
    )
    db.add(job)
    await db.commit()

    # Re-fetch with eager-loaded stems to avoid async lazy-load error
    result = await db.execute(
        select(Job).where(Job.id == job_id).options(selectinload(Job.stems))
    )
    job = result.scalar_one()

    separate_stems.delay(str(job_id))

    return job


@router.get("/{job_id}", response_model=JobOut)
async def get_job(job_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Job).where(Job.id == job_id).options(selectinload(Job.stems))
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.get("/{job_id}/events")
async def job_events(job_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    import asyncio
    import json

    async def event_stream():
        while True:
            result = await db.execute(select(Job).where(Job.id == job_id))
            job = result.scalar_one_or_none()
            if not job:
                yield f"data: {json.dumps({'error': 'Job not found'})}\n\n"
                return

            yield f"data: {json.dumps({'status': job.status.value})}\n\n"

            if job.status in (JobStatus.completed, JobStatus.failed):
                return

            await asyncio.sleep(2)

    return StreamingResponse(event_stream(), media_type="text/event-stream")
