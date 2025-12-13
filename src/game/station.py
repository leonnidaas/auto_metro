"""
Classe représentant une station de métro
"""
import numpy as np
from typing import List
from src.game.passenger import Passenger


class Station:
    """Une station de métro avec un type de forme et des passagers en attente"""
    
    def __init__(self, id: int, x: float, y: float, station_type: int):
        self.id = id
        self.pos = np.array([x, y], dtype=np.float32)
        self.station_type = station_type
        self.passengers: List[Passenger] = []
        self.is_overcrowded = False
        self.time_overcrowded = 0
    
    def get_position(self) -> tuple:
        """Retourne la position sous forme de tuple"""
        return (float(self.pos[0]), float(self.pos[1]))

    def add_passenger(self, current_time: int, destination_type: int):
        """Ajoute un passager à la station"""
        assert destination_type != self.station_type, \
            "La destination doit être différente du type de la station"
        new_passenger = Passenger(
            destination_type, 
            current_time, 
            current_station_id=self.id
        )
        self.passengers.append(new_passenger)

    def get_passenger_count(self) -> int:
        """Retourne le nombre de passagers en attente"""
        return len(self.passengers)
