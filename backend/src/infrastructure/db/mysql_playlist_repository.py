from typing import List, Optional

from backend.src.domain.entities.playlist import Playlist, PlaylistSong
from backend.src.domain.ports.playlist_repository import PlaylistRepository
from backend.src.infrastructure.db.connection import get_connection


class MySQLPlaylistRepository(PlaylistRepository):
    def get_all(self) -> List[Playlist]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, name, created_by, created_at FROM playlists ORDER BY created_at DESC"
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [Playlist(id=r[0], name=r[1], created_by=r[2], created_at=r[3]) for r in rows]

    def get_by_id(self, playlist_id: int) -> Optional[Playlist]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, name, created_by, created_at FROM playlists WHERE id = %s",
            (playlist_id,),
        )
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return None
        return Playlist(id=row[0], name=row[1], created_by=row[2], created_at=row[3])

    def save(self, playlist: Playlist) -> int:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO playlists (name, created_by) VALUES (%s, %s)",
            (playlist.name, playlist.created_by),
        )
        conn.commit()
        pl_id = cur.lastrowid
        cur.close()
        conn.close()
        return pl_id

    def delete(self, playlist_id: int) -> None:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM playlists WHERE id = %s", (playlist_id,))
        conn.commit()
        cur.close()
        conn.close()

    def get_songs(self, playlist_id: int) -> List[PlaylistSong]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, playlist_id, song_id, position "
            "FROM playlist_songs WHERE playlist_id = %s ORDER BY position",
            (playlist_id,),
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [
            PlaylistSong(id=r[0], playlist_id=r[1], song_id=r[2], position=r[3])
            for r in rows
        ]

    def add_song(self, playlist_id: int, song_id: int, position: int) -> int:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO playlist_songs (playlist_id, song_id, position) VALUES (%s, %s, %s)",
            (playlist_id, song_id, position),
        )
        conn.commit()
        ps_id = cur.lastrowid
        cur.close()
        conn.close()
        return ps_id

    def remove_song(self, playlist_id: int, song_id: int) -> None:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "DELETE FROM playlist_songs WHERE playlist_id = %s AND song_id = %s",
            (playlist_id, song_id),
        )
        conn.commit()
        cur.close()
        conn.close()

    def get_max_position(self, playlist_id: int) -> int:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT COALESCE(MAX(position), 0) FROM playlist_songs WHERE playlist_id = %s",
            (playlist_id,),
        )
        result = cur.fetchone()[0]
        cur.close()
        conn.close()
        return int(result)
