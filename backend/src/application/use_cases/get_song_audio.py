from typing import Optional, Tuple

from backend.src.domain.ports.song_repository import SongRepository, SongBackupRepository


class GetSongAudioUseCase:
    def __init__(self, repo: SongRepository):
        self._repo = repo

    def execute(self, song_id: int) -> Optional[Tuple[bytes, str]]:
        song = self._repo.get_by_id(song_id)
        if not song or not song.mp3_data:
            return None
        return song.mp3_data, song.title


class GetBackupAudioUseCase:
    def __init__(self, repo: SongBackupRepository):
        self._repo = repo

    def execute(self, backup_id: int) -> Optional[Tuple[bytes, str]]:
        backup = self._repo.get_by_id(backup_id)
        if not backup or not backup.mp3_data:
            return None
        return backup.mp3_data, backup.title