from typing import Optional

from backend.src.domain.entities.artist import Artist
from backend.src.domain.ports.artist_repository import ArtistRepository
from backend.src.infrastructure.db.connection import get_connection


class MySQLArtistRepository(ArtistRepository):
    def get_by_name(self, name: str) -> Optional[Artist]:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name FROM artists WHERE name = %s", (name,))
        row = cur.fetchone()
        cur.close()
        conn.close()
        return Artist(id=row[0], name=row[1]) if row else None

    def save(self, artist: Artist) -> int:
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO artists (name) VALUES (%s)", (artist.name,))
        conn.commit()
        artist_id = cur.lastrowid
        cur.close()
        conn.close()
        return artist_id