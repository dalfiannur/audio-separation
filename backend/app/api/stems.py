import io
import uuid
import zipfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import get_db
from app.models.job import Job, JobStatus
from app.models.stem import StemType

router = APIRouter(prefix="/jobs/{job_id}/stems", tags=["stems"])


@router.get("/{stem_type}")
async def download_stem(
    job_id: uuid.UUID,
    stem_type: StemType,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Job).where(Job.id == job_id).options(selectinload(Job.stems))
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.completed:
        raise HTTPException(status_code=400, detail="Job not yet completed")

    stem = next((s for s in job.stems if s.stem_type == stem_type), None)
    if not stem:
        raise HTTPException(status_code=404, detail="Stem not found")

    path = Path(stem.file_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Stem file not found")

    return FileResponse(
        path,
        filename=f"{job.original_filename}_{stem_type.value}.wav",
        media_type="audio/wav",
    )


@router.get("/download")
async def download_all_stems(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Job).where(Job.id == job_id).options(selectinload(Job.stems))
    )
    job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status != JobStatus.completed:
        raise HTTPException(status_code=400, detail="Job not yet completed")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for stem in job.stems:
            path = Path(stem.file_path)
            if path.exists():
                arcname = f"{stem.stem_type.value}.wav"
                zf.write(path, arcname)
    buf.seek(0)

    base_name = Path(job.original_filename).stem
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{base_name}_stems.zip"'},
    )
