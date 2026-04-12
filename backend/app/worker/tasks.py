from datetime import UTC, datetime

from celery import Celery
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.job import Job, JobStatus
from app.models.stem import Stem, StemType
from app.services.separator import run_demucs

celery_app = Celery("stem_separator", broker=settings.redis_url)

# Celery uses sync SQLAlchemy since tasks run in worker processes
sync_db_url = settings.database_url.replace("+asyncpg", "+psycopg2")


@celery_app.task(name="separate_stems")
def separate_stems(job_id: str) -> None:
    engine = create_engine(sync_db_url)

    with Session(engine) as db:
        job = db.get(Job, job_id)
        if not job:
            return

        job.status = JobStatus.processing
        db.commit()

        try:
            output_dir = f"{settings.storage_path}/stems/{job_id}"
            stem_paths = run_demucs(job.input_file_path, output_dir, job.model_name)

            for stem_type_str, file_path in stem_paths.items():
                stem = Stem(
                    job_id=job.id,
                    stem_type=StemType(stem_type_str),
                    file_path=file_path,
                )
                db.add(stem)

            job.status = JobStatus.completed
            job.completed_at = datetime.now(UTC)
            db.commit()

        except Exception as e:
            job.status = JobStatus.failed
            job.error_message = str(e)
            db.commit()
            raise
