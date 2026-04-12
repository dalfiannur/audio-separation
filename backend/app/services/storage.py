import shutil
from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

from app.core.config import settings


class StorageBackend(ABC):
    @abstractmethod
    def save(self, file: BinaryIO, path: str) -> str: ...

    @abstractmethod
    def get(self, path: str) -> Path: ...

    @abstractmethod
    def delete(self, path: str) -> None: ...


class LocalStorage(StorageBackend):
    def __init__(self, base_path: str = settings.storage_path):
        self.base = Path(base_path)
        self.base.mkdir(parents=True, exist_ok=True)

    def save(self, file: BinaryIO, path: str) -> str:
        dest = self.base / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        with open(dest, "wb") as f:
            shutil.copyfileobj(file, f)
        return str(dest)

    def get(self, path: str) -> Path:
        return self.base / path

    def delete(self, path: str) -> None:
        target = self.base / path
        if target.exists():
            target.unlink()


def get_storage() -> StorageBackend:
    return LocalStorage()
