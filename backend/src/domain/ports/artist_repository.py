from abc import ABC, abstractmethod
from typing import Optional

from backend.src.domain.entities.artist import Artist


class ArtistRepository(ABC):
    @abstractmethod
    def get_by_name(self, name: str) -> Optional[Artist]:
        ...

    @abstractmethod
    def save(self, artist: Artist) -> int:
        ...

    def get_or_create(self, name: str) -> int:
        artist = self.get_by_name(name)
        if artist:
            return artist.id
        return self.save(Artist(id=None, name=name))