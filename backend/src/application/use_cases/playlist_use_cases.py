from typing import List

from backend.src.domain.entities.playlist import Playlist, PlaylistSong
from backend.src.domain.ports.playlist_repository import PlaylistRepository


class GetPlaylistsUseCase:
    def __init__(self, repo: PlaylistRepository):
        self._repo = repo

    def execute(self) -> List[Playlist]:
        return self._repo.get_all()


class CreatePlaylistUseCase:
    def __init__(self, repo: PlaylistRepository):
        self._repo = repo

    def execute(self, name: str, created_by: str) -> int:
        if not name:
            raise ValueError("name is required")
        playlist = Playlist(id=None, name=name, created_by=created_by)
        return self._repo.save(playlist)


class DeletePlaylistUseCase:
    def __init__(self, repo: PlaylistRepository):
        self._repo = repo

    def execute(self, playlist_id: int) -> None:
        self._repo.delete(playlist_id)


class GetPlaylistSongsUseCase:
    def __init__(self, repo: PlaylistRepository):
        self._repo = repo

    def execute(self, playlist_id: int) -> List[PlaylistSong]:
        return self._repo.get_songs(playlist_id)


class AddSongToPlaylistUseCase:
    def __init__(self, repo: PlaylistRepository):
        self._repo = repo

    def execute(self, playlist_id: int, song_id: int) -> int:
        next_pos = self._repo.get_max_position(playlist_id) + 1
        return self._repo.add_song(playlist_id, song_id, next_pos)


class RemoveSongFromPlaylistUseCase:
    def __init__(self, repo: PlaylistRepository):
        self._repo = repo

    def execute(self, playlist_id: int, song_id: int) -> None:
        self._repo.remove_song(playlist_id, song_id)
