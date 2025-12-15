"""
Classe représentant une ligne de métro
"""
from dataclasses import dataclass, field
from typing import List, Tuple


@dataclass
class Line:
    """Une ligne de métro reliant plusieurs stations"""
    id: int
    stations: List[int]  # IDs des stations
    color: Tuple[int, int, int]
    trains: List = field(default_factory=list)
    is_loop: bool = False
    tunnels_used: int = 0  # Nombre de tunnels utilisés par cette ligne

    