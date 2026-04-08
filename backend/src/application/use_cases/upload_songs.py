import base64
import os
from dataclasses import dataclass
from typing import List, Optional

from backend.src.domain.entities.song import Song
from backend.src.domain.ports.artist_repository import ArtistRepository
from backend.src.domain.ports.song_repository import SongRepository


@dataclass
class UploadResult:
    filename: str
    success: bool
    song_id: Optional[int] = None
    skipped: bool = False
    error: Optional[str] = None


class UploadSongsUseCase:
    def __init__(self, song_repo: SongRepository, artist_repo: ArtistRepository):
        self._songs = song_repo
        self._artists = artist_repo

    def execute(self, upload_dir: str) -> List[UploadResult]:
        files = [
            f for f in os.listdir(upload_dir)
            if os.path.isfile(os.path.join(upload_dir, f))
            and (f.endswith('.mp3') or f.endswith('.b64'))
        ]
        return [self._process_file(f, os.path.join(upload_dir, f)) for f in files]

    def _process_file(self, filename: str, filepath: str) -> UploadResult:
        try:
            mp3_data = self._read_mp3(filename, filepath)
        except Exception as e:
            return UploadResult(filename=filename, success=False, error=str(e))

        title, artist_name = self._parse_filename(filename)
        artist_id = self._artists.get_or_create(artist_name)

        if self._songs.exists(title, artist_id):
            return UploadResult(filename=filename, success=False, skipped=True)

        song_id = self._songs.save(Song(id=None, title=title, artist_id=artist_id, mp3_data=mp3_data))
        return UploadResult(filename=filename, success=True, song_id=song_id)

    @staticmethod
    def _read_mp3(filename: str, filepath: str) -> bytes:
        with open(filepath, 'rb') as fh:
            data = fh.read()
        return base64.b64decode(data) if filename.endswith('.b64') else data

    @staticmethod
    def _parse_filename(filename: str):
        name = os.path.splitext(filename)[0]
        if ' - ' in name:
            artist, title = name.split(' - ', 1)
            return title.strip(), artist.strip()
        return name.strip(), 'unknown artist'