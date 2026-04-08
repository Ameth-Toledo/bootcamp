from dataclasses import dataclass
from typing import Optional


@dataclass
class Artist:
    id: Optional[int]
    name: str