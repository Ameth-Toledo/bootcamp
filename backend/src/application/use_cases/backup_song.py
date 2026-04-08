from backend.src.domain.entities.song import SongBackup
from backend.src.domain.ports.song_repository import SongRepository, SongBackupRepository


class BackupSongUseCase:
    def __init__(self, song_repo: SongRepository, backup_repo: SongBackupRepository):
        self._songs = song_repo
        self._backups = backup_repo

    def execute(self, song_id: int, backed_by: str, note: str) -> int:
        song = self._songs.get_by_id(song_id)
        if not song:
            raise ValueError(f"Song {song_id} not found")

        backup = SongBackup(
            id=None,
            original_song_id=song.id,
            title=song.title,
            artist_id=song.artist_id,
            mp3_data=song.mp3_data,
            backup_note=note,
            backed_up_by=backed_by,
        )
        return self._backups.save(backup)