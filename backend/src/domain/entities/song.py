from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Song:
    id: Optional[int]
    title: str
    artist_id: int
    mp3_data: Optional[bytes] = field(default=None, repr=False)


@dataclass
class SongBackup:
    id: Optional[int]
    original_song_id: int
    title: str
    artist_id: int
    backup_note: str
    backed_up_by: str
    backed_up_at: Optional[datetime] = None
    mp3_data: Optional[bytes] = field(default=None, repr=False)