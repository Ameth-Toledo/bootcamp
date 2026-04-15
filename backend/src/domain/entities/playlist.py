from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Playlist:
    id: Optional[int]
    name: str
    created_by: str
    created_at: Optional[datetime] = None


@dataclass
class PlaylistSong:
    id: Optional[int]
    playlist_id: int
    song_id: int
    position: int
