"""
Classe représentant un train de métro
"""
import numpy as np
from typing import List, Tuple
from src.game.passenger import Passenger
from src.game.station import Station
from src.game.config import TRAIN_SPEED, MAX_CAPACITY, TRAIN_WAITING_TIME


class Train:
    """Un train qui circule sur une ligne et transporte des passagers"""
    
    def __init__(self, id: int, line_id: int, route: List[Station], color: Tuple[int, int, int]):
        self.id = id
        self.line_id = line_id
        self.capacity = MAX_CAPACITY
        self.passengers: List[Passenger] = []
        self.color = color
        
        # Logique de mouvement
        self.route = route  # Liste des objets Station sur la ligne
        self.current_target_index = 1 if len(route) > 1 else 0
        self.pos = np.copy(self.route[0].pos)  # Commence à la première station
        self.speed = TRAIN_SPEED
        self.waiting_at_station = 0  # Compteur pour l'arrêt en gare
        self.last_delivered = 0  # Nombre de passagers livrés lors du dernier arrêt

    @property
    def is_loop(self) -> bool:
        """Calcule dynamiquement si la ligne est une boucle"""
        if len(self.route) > 2 and self.route[0].id == self.route[-1].id:
            return True
        return False

    def get_pixel_position(self) -> Tuple[float, float]:
        """Retourne la position du train en pixels"""
        return (float(self.pos[0]), float(self.pos[1]))
    
    def update(self):
        """Met à jour la position et l'état du train"""
        if self.waiting_at_station > 0:
            self.waiting_at_station -= 1
            return

        # Calcul du vecteur direction vers la prochaine station
        target_station = self.route[self.current_target_index]
        direction = target_station.pos - self.pos
        distance = np.linalg.norm(direction)

        if distance < self.speed:
            # Arrivé à la station !
            self.pos = np.copy(target_station.pos)
            self.handle_station_arrival(target_station)
        else:
            # Avance vers la station
            normalized_dir = direction / distance
            self.pos += normalized_dir * self.speed

    def handle_station_arrival(self, station: Station):
        """Gère l'arrivée du train à une station"""
        self.waiting_at_station = TRAIN_WAITING_TIME
        
        # 1. Décharger les passagers
        before_count = len(self.passengers)
        remaining_passengers = []
        
        for passenger in self.passengers:
            # Si le passager est arrivé à destination
            if passenger.destination_type == station.station_type:
                # Livré !
                pass
            else:
                # Pas encore arrivé, vérifier si meilleure option de descendre
                should_transfer = self._should_passenger_transfer(passenger, station)
                if should_transfer:
                    # Le passager descend pour attendre une meilleure ligne
                    passenger.current_station_id = station.id
                    passenger.transferred = True
                    station.passengers.append(passenger)
                else:
                    # Le passager reste dans le train
                    remaining_passengers.append(passenger)
        
        self.passengers = remaining_passengers
        delivered = before_count - len(self.passengers)
        self.last_delivered = delivered  # Stocker pour mise à jour du score
        
        # 2. Charger les passagers (si place dispo)
        space_left = self.capacity - len(self.passengers)
        if space_left > 0:
            # Trier les passagers par priorité (ceux qui vont dans la bonne direction)
            prioritized = self._prioritize_passengers(station)
            loading = prioritized[:space_left]
            
            for p in loading:
                p.current_station_id = None
            
            self.passengers.extend(loading)
            # Retirer les passagers chargés de la station
            for p in loading:
                if p in station.passengers:
                    station.passengers.remove(p)

        # 3. Définir la prochaine cible
        if self.is_loop:
            self.current_target_index = (self.current_target_index + 1) % len(self.route)
        else:
            # Aller-retour
            if self.current_target_index >= len(self.route) - 1:
                self.route.reverse()
                self.current_target_index = 0
            self.current_target_index += 1
        
        return delivered
    
    def _should_passenger_transfer(self, passenger: Passenger, current_station: Station) -> bool:
        """Détermine si un passager devrait descendre pour changer de ligne"""
        # Si déjà transféré une fois, rester dans le train
        if passenger.transferred:
            return False
        
        # Vérifier si une station de destination est sur cette ligne
        for station in self.route:
            if station.station_type == passenger.destination_type:
                return False  # Destination accessible, rester
        
        # Si pas de destination sur cette ligne et station a d'autres lignes
        # Descendre pour potentiellement prendre une meilleure ligne
        return len(current_station.passengers) < 4  # Ne descendre que si station pas trop pleine
    
    def _prioritize_passengers(self, station: Station) -> List[Passenger]:
        """Trie les passagers par priorité (ceux qui peuvent atteindre leur destination)"""
        destination_types_on_route = set(s.station_type for s in self.route)
        
        good_passengers = []
        other_passengers = []
        
        for p in station.passengers:
            if p.destination_type in destination_types_on_route:
                good_passengers.append(p)
            else:
                other_passengers.append(p)
        
        # Prioriser les passagers qui vont dans la bonne direction
        return good_passengers + other_passengers
