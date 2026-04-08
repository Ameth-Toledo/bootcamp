from abc import ABC, abstractmethod
from typing import List, Optional

from backend.src.domain.entities.song import Song, SongBackup


class SongRepository(ABC):
    @abstractmethod
    def get_all(self) -> List[Song]:
        ...

    @abstractmethod
    def get_by_id(self, song_id: int) -> Optional[Song]:
        ...

    @abstractmethod
    def exists(self, title: str, artist_id: int) -> bool:
        ...

    @abstractmethod
    def save(self, song: Song) -> int:
        ...


class SongBackupRepository(ABC):
    @abstractmethod
    def get_all(self) -> List[SongBackup]:
        ...

    @abstractmethod
    def get_by_id(self, backup_id: int) -> Optional[SongBackup]:
        ...

    @abstractmethod
    def save(self, backup: SongBackup) -> int:
        ...