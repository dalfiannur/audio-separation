import enum
import uuid

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class StemType(str, enum.Enum):
    vocals = "vocals"
    drums = "drums"
    bass = "bass"
    other = "other"
    guitar = "guitar"
    piano = "piano"


class Stem(Base):
    __tablename__ = "stems"

    job_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("jobs.id", ondelete="CASCADE"))
    stem_type: Mapped[StemType] = mapped_column(Enum(StemType))
    file_path: Mapped[str] = mapped_column(String(1024))

    job: Mapped["Job"] = relationship(back_populates="stems")  # noqa: F821
