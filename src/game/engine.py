import numpy as np
import networkx as nx
import random
import math
from dataclasses import dataclass, field
from typing import List, Tuple, Dict

# --- CONFIGURATION ---
WIDTH, HEIGHT = 800, 600
STATION_RADIUS = 20
TRAIN_SPEED = 2.0
MAX_CAPACITY = 6
PASSENGER_SPAWN_RATE = 0.01  # Probabilité par tick

# Types de stations (0: Rond, 1: Triangle, 2: Carré)
SHAPES = [0, 1, 2]

@dataclass
class Passenger:
    destination_type: int
    spawn_time: int

class Station:
    def __init__(self, id: int, x: float, y: float, station_type: int):
        self.id = id
        self.pos = np.array([x, y], dtype=np.float32)
        self.station_type = station_type
        self.passengers: List[Passenger] = []
        self.is_overcrowded = False
        self.time_overcrowded = 0
        
    def add_passenger(self, current_time):
        # Un passager veut aller quelque part (mais pas ici)
        possible_dests = [s for s in SHAPES if s != self.station_type]
        dest = random.choice(possible_dests)
        self.passengers.append(Passenger(dest, current_time))

    def get_passenger_count(self):
        return len(self.passengers)

class Train:
    def __init__(self, id: int, line_id: int, route: List[Station]):
        self.id = id
        self.line_id = line_id
        self.capacity = MAX_CAPACITY
        self.passengers: List[Passenger] = []
        
        # Logique de mouvement
        self.route = route # Liste des objets Station sur la ligne
        self.current_target_index = 1 # Va vers la 2ème station de la liste
        self.pos = np.copy(self.route[0].pos) # Commence à la première station
        self.speed = TRAIN_SPEED
        self.waiting_at_station = 0 # Compteur pour l'arrêt en gare

    def update(self):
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
        self.waiting_at_station = 20 # Reste 20 ticks en gare
        
        # 1. Décharger les passagers
        # On garde ceux qui ne sont PAS arrivés à destination
        self.passengers = [p for p in self.passengers if p.destination_type != station.station_type]
        
        # 2. Charger les passagers (si place dispo)
        # Stratégie simple: prendre les premiers de la liste
        space_left = self.capacity - len(self.passengers)
        if space_left > 0:
            # On prend les passagers de la station et on les met dans le train
            # Note: Pour une IA avancée, on pourrait filtrer intelligemment
            loading = station.passengers[:space_left]
            self.passengers.extend(loading)
            # On retire les passagers chargés de la station
            station.passengers = station.passengers[space_left:]

        # 3. Définir la prochaine cible (Aller-Retour simple pour l'instant)
        # TODO: Gérer les boucles
        if self.current_target_index >= len(self.route) - 1:
            self.route.reverse() # Demi-tour au terminus
            self.current_target_index = 0
        
        self.current_target_index += 1


class MetroGame:
    def __init__(self):
        self.stations: List[Station] = []
        self.trains: List[Train] = []
        # NetworkX Graph pour les calculs de chemin futurs
        self.graph = nx.Graph() 
        self.time = 0
        self.score = 0
        self.game_over = False
        
        self._init_level()

    def _init_level(self):
        # Création de 3 stations de base pour tester
        self.add_station(200, 300, 0) # Rond
        self.add_station(600, 200, 1) # Triangle
        self.add_station(400, 500, 2) # Carré

    def add_station(self, x, y, type):
        s_id = len(self.stations)
        new_station = Station(s_id, x, y, type)
        self.stations.append(new_station)
        self.graph.add_node(s_id, pos=(x,y), type=type)

    def add_line(self, station_ids: List[int]):
        # Pour tester, on crée un train qui relie ces stations
        route_stations = [self.stations[i] for i in station_ids]
        new_train = Train(len(self.trains), 0, route_stations)
        self.trains.append(new_train)
        
        # Mise à jour du graphe
        for i in range(len(station_ids)-1):
            u, v = station_ids[i], station_ids[i+1]
            dist = np.linalg.norm(self.stations[u].pos - self.stations[v].pos)
            self.graph.add_edge(u, v, weight=dist)

    def reset(self):
        self.__init__() # Reset brutal
        return self.get_state()

    def update(self):
        if self.game_over: return

        self.time += 1

        # 1. Génération de passagers aléatoire
        if random.random() < PASSENGER_SPAWN_RATE:
            s = random.choice(self.stations)
            s.add_passenger(self.time)

        # 2. Mise à jour des trains
        for train in self.trains:
            train.update()

        # 3. Vérification Game Over (Station débordée)
        for s in self.stations:

            if s.get_passenger_count() > 6:
                s.is_overcrowded = True
                s.time_overcrowded += 1
            else:
                s.is_overcrowded = False
                s.time_overcrowded = 0
            if s.time_overcrowded > 750:  # 750 ticks = 15 secondes à 50 FPS
                self.game_over = True

    def get_state(self):
        # C'est ici qu'on construira le tenseur pour l'IA plus tard
        # Pour l'instant, on renvoie juste des stats
        return {
            "time": self.time,
            "passengers_waiting": sum(s.get_passenger_count() for s in self.stations),
            "game_over": self.game_over
        }