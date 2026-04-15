from abc import ABC, abstractmethod
from typing import List, Optional

from backend.src.domain.entities.playlist import Playlist, PlaylistSong


class PlaylistRepository(ABC):
    @abstractmethod
    def get_all(self) -> List[Playlist]: ...

    @abstractmethod
    def get_by_id(self, playlist_id: int) -> Optional[Playlist]: ...

    @abstractmethod
    def save(self, playlist: Playlist) -> int: ...

    @abstractmethod
    def delete(self, playlist_id: int) -> None: ...

    @abstractmethod
    def get_songs(self, playlist_id: int) -> List[PlaylistSong]: ...

    @abstractmethod
    def add_song(self, playlist_id: int, song_id: int, position: int) -> int: ...

    @abstractmethod
    def remove_song(self, playlist_id: int, song_id: int) -> None: ...

    @abstractmethod
    def get_max_position(self, playlist_id: int) -> int: ...
