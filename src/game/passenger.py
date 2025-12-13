"""
Classe représentant un passager dans le jeu Mini Metro
"""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Passenger:
    """Un passager avec une destination et des informations de trajet"""
    destination_type: int
    spawn_time: int
    current_station_id: Optional[int] = None  # Station actuelle si en attente
    transferred: bool = False  # A déjà fait un transfert
