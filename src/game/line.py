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
    tunnels_used: int = 0  # Nombre de tunnels utilisés par cette ligne

    @property
    def is_loop(self) -> bool:
        """Calcule dynamiquement si c'est une boucle à chaque fois qu'on le demande"""
        if len(self.stations) > 2 and self.stations[0] == self.stations[-1]:
            return True
        return False
            
    def add_station(self, station_id: int, position_in_line: int = None) -> bool:
        """Ajoute une station à la ligne
           Empêche d'ajouter la même station deux fois sauf premier et dernier élément
        """
        if position_in_line is not None:
            if (position_in_line > 0 and 
                position_in_line <= len(self.stations) and 
                self.stations[position_in_line - 1] == station_id):
                return False
            if (position_in_line < len(self.stations) and 
                self.stations[position_in_line] == station_id):
                return False
        
        if position_in_line is not None:
            self.stations.insert(position_in_line, station_id)
        else:
            self.stations.append(station_id)

    def remove_station(self, station_id: int):
        """Retire une station de la ligne"""
        if station_id in self.stations:
            self.stations.remove(station_id)
    
    def add_train(self, train):
        """Ajoute un train à la ligne"""
        self.trains.append(train)
