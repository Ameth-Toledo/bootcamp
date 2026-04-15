from typing import List, Optional

from backend.src.domain.entities.song import Song, SongBackup
from backend.src.domain.ports.song_repository import SongRepository, SongBackupRepository
from backend.src.infrastructure.db.connection import get_connection


class MySQLSongRepository(SongRepository):
    def get_all(self) -> List[Song]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, title, artist_id FROM songs")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [Song(id=r[0], title=r[1], artist_id=r[2]) for r in rows]

    def get_by_id(self, song_id: int) -> Optional[Song]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, title, artist_id, mp3_data FROM songs WHERE id = %s", (song_id,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return None
        return Song(id=row[0], title=row[1], artist_id=row[2], mp3_data=bytes(row[3]))

    def exists(self, title: str, artist_id: int) -> bool:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id FROM songs WHERE title = %s AND artist_id = %s", (title, artist_id))
        row = cur.fetchone()
        cur.close()
        conn.close()
        return row is not None

    def save(self, song: Song) -> int:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO songs (title, artist_id, mp3_data) VALUES (%s, %s, %s)",
            (song.title, song.artist_id, song.mp3_data),
        )
        conn.commit()
        song_id = cur.lastrowid
        cur.close()
        conn.close()
        return song_id


class MySQLSongBackupRepository(SongBackupRepository):
    def get_all(self) -> List[SongBackup]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, original_song_id, title, artist_id, backup_note, backed_up_by, backed_up_at "
            "FROM songs_backup ORDER BY backed_up_at DESC"
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [
            SongBackup(
                id=r[0], original_song_id=r[1], title=r[2], artist_id=r[3],
                backup_note=r[4], backed_up_by=r[5], backed_up_at=r[6],
            )
            for r in rows
        ]

    def get_by_id(self, backup_id: int) -> Optional[SongBackup]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "SELECT id, original_song_id, title, artist_id, mp3_data, backup_note, backed_up_by, backed_up_at "
            "FROM songs_backup WHERE id = %s",
            (backup_id,),
        )
        row = cur.fetchone()
        cur.close()
        conn.close()
        if not row:
            return None
        return SongBackup(
            id=row[0], original_song_id=row[1], title=row[2], artist_id=row[3],
            mp3_data=bytes(row[4]), backup_note=row[5], backed_up_by=row[6], backed_up_at=row[7],
        )

    def save(self, backup: SongBackup) -> int:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO songs_backup "
            "(original_song_id, title, artist_id, mp3_data, backup_note, backed_up_by, backed_up_at) "
            "VALUES (%s, %s, %s, %s, %s, %s, NOW())",
            (backup.original_song_id, backup.title, backup.artist_id,
             backup.mp3_data, backup.backup_note, backup.backed_up_by),
        )
        conn.commit()
        backup_id = cur.lastrowid
        cur.close()
        conn.close()
        return backup_id