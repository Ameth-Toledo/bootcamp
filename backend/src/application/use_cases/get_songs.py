from typing import List

from backend.src.domain.entities.song import Song, SongBackup
from backend.src.domain.ports.song_repository import SongRepository, SongBackupRepository


class GetSongsUseCase:
    def __init__(self, repo: SongRepository):
        self._repo = repo

    def execute(self) -> List[Song]:
        return self._repo.get_all()


class GetSongsBackupUseCase:
    def __init__(self, repo: SongBackupRepository):
        self._repo = repo

    def execute(self) -> List[SongBackup]:
        return self._repo.get_all()