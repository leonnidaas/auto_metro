"""
Classe principale du jeu Mini Metro
Gère la logique du jeu, les stations, les lignes et les trains
"""
import numpy as np
import networkx as nx
import random
from typing import List, Optional

from src.game.config import (
    WIDTH, HEIGHT, MIN_STATION_DISTANCE,
    PASSENGER_SPAWN_RATE, STATION_SPAWN_INTERVAL,
    OVERCROWDED_LIMIT, OVERCROWDED_TIME_LIMIT,
    STATIONS_PER_WEEK, TRAINS_PER_WEEK, LINES_EVERY_N_WEEKS,
    INITIAL_LINES, INITIAL_TRAINS, INITIAL_TUNNELS,
    POINTS_PER_PASSENGER, SHAPES, LINE_COLORS, MAPS, TRAIN_WAITING_TIME
)
from src.game.station import Station
from src.game.train import Train
from src.game.line import Line


class MetroGame:
    """Gestionnaire principal du jeu Mini Metro"""
    
    def __init__(self, map_name: str = 'london'):
        self.stations: List[Station] = []
        self.lines: List[Line] = []
        self.trains: List[Train] = []
        self.graph = nx.Graph()
        self.time = 0
        self.score = 0
        self.game_over = False
        self.next_station_spawn = STATION_SPAWN_INTERVAL
        
        # Map et rivière
        self.map_name = map_name
        self.map_data = MAPS.get(map_name, MAPS['london'])
        self.river = self.map_data['river']
        self.river_width = self.map_data['river_width']
        
        # Ressources disponibles
        self.available_lines = INITIAL_LINES
        self.available_trains = INITIAL_TRAINS
        self.available_tunnels = INITIAL_TUNNELS
        
        # Statistiques
        self.total_passengers_delivered = 0
        self.week_number = 1
        
        self._init_level()

    def _init_level(self):
        """Initialise le niveau avec les stations de départ"""
        # Niveau de départ : 3 stations de formes différentes
        # Positionnées en fonction de la rivière
        if self.river:
            # Placer des stations de chaque côté de la rivière
            if self.map_name == 'london':  # Rivière horizontale
                self.add_station(150, 150, 0)  # Rond (au-dessus)
                self.add_station(650, 150, 1)  # Triangle (au-dessus)
                self.add_station(400, 450, 2)  # Carré (en-dessous)
            elif self.map_name == 'paris':  # Rivière verticale
                self.add_station(150, 300, 0)  # Rond (à gauche)
                self.add_station(600, 200, 1)  # Triangle (à droite)
                self.add_station(600, 400, 2)  # Carré (à droite)
            else:
                self.add_station(150, 150, 0)
                self.add_station(650, 450, 1)
                self.add_station(400, 450, 2)
        else:
            self.add_station(150, 300, 0)  # Rond
            self.add_station(650, 250, 1)  # Triangle  
            self.add_station(400, 450, 2)  # Carré

    def add_station(self, x: float, y: float, station_type: int) -> Station:
        """Ajoute une nouvelle station au jeu"""
        s_id = len(self.stations)
        new_station = Station(s_id, x, y, station_type)
        self.stations.append(new_station)
        self.graph.add_node(s_id, pos=(x, y), type=station_type)
        return new_station

    def spawn_random_station(self) -> Optional[Station]:
        """Génère une nouvelle station à une position aléatoire valide"""
        max_attempts = 50
        margin = 50
        
        for attempt in range(max_attempts):
            x = random.uniform(margin, WIDTH - margin)
            y = random.uniform(margin, HEIGHT - margin)
            
            # Vérifier que la position n'est pas dans la rivière
            if self.is_in_river(x, y):
                continue
            
            # Vérifier la distance avec les autres stations
            too_close = False
            for station in self.stations:
                dist = np.linalg.norm(np.array([x, y]) - station.pos)
                if dist < MIN_STATION_DISTANCE:
                    too_close = True
                    break
            
            if not too_close:
                # Position valide trouvée !
                max_shapes = min(3 + self.week_number, len(SHAPES))
                station_type = random.randint(0, max_shapes - 1)
                return self.add_station(x, y, station_type)
        
        # Si aucune position valide trouvée après max_attempts
        return None
    
    def is_in_river(self, x: float, y: float) -> bool:
        """Vérifie si une position est dans la rivière"""
        if not self.river:
            return False
        
        river_start, river_end = self.river
        half_width = self.river_width / 2
        
        if self.map_name == 'london':  # Rivière horizontale
            river_y = river_start[1]
            return abs(y - river_y) < half_width
        elif self.map_name == 'paris':  # Rivière verticale
            river_x = river_start[0]
            return abs(x - river_x) < half_width
        elif self.map_name == 'newyork':  # Rivière diagonale (simplifié)
            # Approximation linéaire entre les deux points
            river_y = river_start[1] + (river_end[1] - river_start[1]) * (x / WIDTH)
            return abs(y - river_y) < half_width
        
        return False
    
    def crosses_river(self, pos1: tuple, pos2: tuple) -> bool:
        """Vérifie si un segment traverse la rivière"""
        if not self.river:
            return False
        
        x1, y1 = pos1
        x2, y2 = pos2
        river_start, river_end = self.river
        
        if self.map_name == 'london':  # Rivière horizontale
            river_y = river_start[1]
            # Vérifier si le segment traverse l'axe Y de la rivière
            if (y1 < river_y < y2) or (y2 < river_y < y1):
                return True
        elif self.map_name == 'paris':  # Rivière verticale
            river_x = river_start[0]
            if (x1 < river_x < x2) or (x2 < river_x < x1):
                return True
        
        return False

    def add_line(self, station_ids: List[int]) -> Optional[Line]:
        """Crée une nouvelle ligne de métro
        
        Args:
            station_ids: Liste des IDs de stations
        """
        if self.available_lines <= 0:
            return None   
        
        # Compter les tunnels nécessaires
        tunnels_needed = 0
        for i in range(len(station_ids) - 1):
            u, v = station_ids[i], station_ids[i + 1]
            if self.crosses_river(self.stations[u].pos, self.stations[v].pos):
                tunnels_needed += 1

        # Vérifier si on a assez de tunnels
        if tunnels_needed > self.available_tunnels:
            return None
            
        line_id = len(self.lines)
        color = LINE_COLORS[line_id % len(LINE_COLORS)]
        
        line = Line(line_id, station_ids, color)
        self.lines.append(line)
        self.available_lines -= 1
        self.available_tunnels -= tunnels_needed
        
        # Mise à jour du graphe
        for i in range(len(station_ids) - 1):
            u, v = station_ids[i], station_ids[i + 1]
            dist = np.linalg.norm(self.stations[u].pos - self.stations[v].pos)
            crosses_river = self.crosses_river(self.stations[u].pos, self.stations[v].pos)
            if not self.graph.has_edge(u, v):
                self.graph.add_edge(u, v, weight=dist, lines=[line_id], tunnel=crosses_river)
            else:
                self.graph[u][v]['lines'].append(line_id)
        
        return line
    

    def add_train_to_line(self, line_id: int) -> Optional[Train]:
        """Ajoute un train à une ligne existante"""
        if self.available_trains <= 0 or line_id >= len(self.lines):
            return None
            
        line = self.lines[line_id]
        route_stations = [self.stations[i] for i in line.stations]
        
        new_train = Train(len(self.trains), line_id, route_stations, line.color)
        new_train.is_loop = line.is_loop
        
        self.trains.append(new_train)
        line.trains.append(new_train)
        self.available_trains -= 1
        
        return new_train

    def extend_line(self, line_id: int, new_station_ids: List[int], 
                    extend_at_start: bool = False, insert_after_index: Optional[int] = None) -> bool:
        """Étend une ligne existante en ajoutant de nouvelles stations
        
        Args:
            line_id: ID de la ligne à étendre
            new_station_ids: Liste des nouvelles stations à ajouter
            extend_at_start: Si True, ajoute au début de la ligne
            insert_after_index: Si spécifié, insère après cette position dans line.stations
        """
        if line_id >= len(self.lines) or self.lines[line_id] is None:
            return False
        
        line = self.lines[line_id]
        
        # Si on ferme la boucle (première station = dernière de new_station_ids)
        if len(new_station_ids) > 0 and new_station_ids[-1] == line.stations[0] and not line.is_loop:
            # On veut créer une boucle
            # Retirer la dernière station de new_station_ids car elle est déjà le début
            new_station_ids = new_station_ids[:-1]
            if len(new_station_ids) == 0:
                # Juste convertir en boucle
                return self.convert_to_loop(line_id)
            # Sinon, ajouter les stations puis convertir en boucle
            success = self.extend_line(line_id, new_station_ids, extend_at_start=False)
            if success:
                return self.convert_to_loop(line_id)
            return False
        
        # Déterminer les paires de connexions
        if insert_after_index is not None:
            # Insertion au milieu
            if insert_after_index < 0 or insert_after_index >= len(line.stations) - 1:
                return False
            connection_pairs = []
            # Connecter la station précédente à la première nouvelle station
            connection_pairs.append((line.stations[insert_after_index], new_station_ids[0]))
            # Connecter les nouvelles stations entre elles
            for i in range(len(new_station_ids) - 1):
                connection_pairs.append((new_station_ids[i], new_station_ids[i + 1]))
            # Connecter la dernière nouvelle station à la station suivante
            connection_pairs.append((new_station_ids[-1], line.stations[insert_after_index + 1]))
        elif extend_at_start:
            connection_pairs = [(new_station_ids[-1], line.stations[0])]
            for i in range(len(new_station_ids) - 1):
                connection_pairs.append((new_station_ids[i], new_station_ids[i + 1]))
        else:
            connection_pairs = [(line.stations[-1], new_station_ids[0])]
            for i in range(len(new_station_ids) - 1):
                connection_pairs.append((new_station_ids[i], new_station_ids[i + 1]))
        
        # Compter tunnels nécessaires
        tunnels_needed = 0
        for u, v in connection_pairs:
            if self.crosses_river(self.stations[u].pos, self.stations[v].pos):
                tunnels_needed += 1
        
        # Si insertion au milieu, retirer le tunnel de l'ancienne connexion
        if insert_after_index is not None:
            old_u, old_v = line.stations[insert_after_index], line.stations[insert_after_index + 1]
            if self.crosses_river(self.stations[old_u].pos, self.stations[old_v].pos):
                tunnels_needed -= 1
        
        if tunnels_needed > self.available_tunnels:
            return False
        
        # Mettre à jour la ligne
        if insert_after_index is not None:
            # Insertion au milieu
            line.stations = (line.stations[:insert_after_index + 1] + 
                           new_station_ids + 
                           line.stations[insert_after_index + 1:])
            # Retirer l'ancienne connexion du graphe
            old_u, old_v = line.stations[insert_after_index], line.stations[insert_after_index + len(new_station_ids) + 1]
            if self.graph.has_edge(old_u, old_v) and line_id in self.graph[old_u][old_v]['lines']:
                self.graph[old_u][old_v]['lines'].remove(line_id)
                if not self.graph[old_u][old_v]['lines']:
                    self.graph.remove_edge(old_u, old_v)
        elif extend_at_start:
            line.stations = new_station_ids + line.stations
        else:
            line.stations = line.stations + new_station_ids
        
        line.tunnels_used += tunnels_needed
        self.available_tunnels -= tunnels_needed
        
        # Mettre à jour le graphe
        for u, v in connection_pairs:
            dist = np.linalg.norm(self.stations[u].pos - self.stations[v].pos)
            crosses_river = self.crosses_river(self.stations[u].pos, self.stations[v].pos)
            if not self.graph.has_edge(u, v):
                self.graph.add_edge(u, v, weight=dist, lines=[line_id], tunnel=crosses_river)
            else:
                if line_id not in self.graph[u][v]['lines']:
                    self.graph[u][v]['lines'].append(line_id)
        
        # Mettre à jour les trains sur cette ligne
        route_stations = [self.stations[i] for i in line.stations]
        for train in line.trains:
            train.route = route_stations
            if train.current_target_index >= len(train.route):
                train.current_target_index = len(train.route) - 1
        
        return True
    
    def convert_to_loop(self, line_id: int) -> bool:
        """Convertit une ligne en boucle en connectant les extrémités"""
        if line_id >= len(self.lines) or self.lines[line_id] is None:
            return False
        
        line = self.lines[line_id]
        
        # Déjà une boucle
        if line.is_loop:
            return False
        
        # Besoin d'au moins 3 stations
        if len(line.stations) < 3:
            return False
        
        # Vérifier le tunnel nécessaire
        u, v = line.stations[-1], line.stations[0]
        if self.crosses_river(self.stations[u].pos, self.stations[v].pos):
            if self.available_tunnels < 1:
                return False
            line.tunnels_used += 1
            self.available_tunnels -= 1
        
        # Convertir en boucle
        line.is_loop = True
        
        # Mettre à jour le graphe
        dist = np.linalg.norm(self.stations[u].pos - self.stations[v].pos)
        crosses_river = self.crosses_river(self.stations[u].pos, self.stations[v].pos)
        if not self.graph.has_edge(u, v):
            self.graph.add_edge(u, v, weight=dist, lines=[line_id], tunnel=crosses_river)
        else:
            if line_id not in self.graph[u][v]['lines']:
                self.graph[u][v]['lines'].append(line_id)
        
        # Mettre à jour les trains
        for train in line.trains:
            train.is_loop = True
        
        return True

    def remove_line(self, line_id: int):
        """Supprime une ligne (et ses trains)"""
        if line_id >= len(self.lines) or self.lines[line_id] is None:
            return
            
        line = self.lines[line_id]
        
        # Supprimer tous les trains de cette ligne
        self.trains = [t for t in self.trains if t.line_id != line_id]
        self.available_trains += len(line.trains)
        
        # Libérer les tunnels
        self.available_tunnels += line.tunnels_used
        
        # Retirer la ligne du graphe
        for i in range(len(line.stations) - 1):
            u, v = line.stations[i], line.stations[i + 1]
            if self.graph.has_edge(u, v):
                self.graph[u][v]['lines'].remove(line_id)
                if not self.graph[u][v]['lines']:
                    self.graph.remove_edge(u, v)
        
        # Marquer la ligne comme inactive
        self.lines[line_id] = None
        self.available_lines += 1

    def update(self):
        """Met à jour l'état du jeu (appelé à chaque frame)"""
        if self.game_over:
            return
            
        self.time += 1
        
        # 1. Spawn de nouvelles stations
        self.next_station_spawn -= 1
        if self.next_station_spawn <= 0:
            self.spawn_random_station()
            self.next_station_spawn = STATION_SPAWN_INTERVAL
            # Récompenses hebdomadaires
            if len(self.stations) % STATIONS_PER_WEEK == 0:
                self.week_number += 1
                self.available_trains += TRAINS_PER_WEEK
                if self.week_number % LINES_EVERY_N_WEEKS == 0:
                    self.available_lines += 1
        
        # 2. Génération de passagers
        for station in self.stations:
            if random.random() < PASSENGER_SPAWN_RATE:
                # Choisir une destination différente de la station actuelle et qui existe
                spawned_station_types = set(s.station_type for s in self.stations)
                available_types = [t for t in spawned_station_types if t != station.station_type]
                if available_types:
                    destination = random.choice(available_types)
                    station.add_passenger(self.time, destination)
        
        # 3. Mise à jour des trains
        for train in self.trains:
            train.update()
            # Si le train vient d'arriver et a livré des passagers
            if train.waiting_at_station == TRAIN_WAITING_TIME and train.last_delivered > 0:
                self.total_passengers_delivered += train.last_delivered
                self.score += train.last_delivered * POINTS_PER_PASSENGER
                train.last_delivered = 0  # Réinitialiser
        
        # 4. Vérification Game Over (Station débordée)
        for station in self.stations:
            if station.get_passenger_count() > OVERCROWDED_LIMIT:
                station.is_overcrowded = True
                station.time_overcrowded += 1
            else:
                station.is_overcrowded = False
                station.time_overcrowded = 0
                
            if station.time_overcrowded > OVERCROWDED_TIME_LIMIT:
                self.game_over = True

    def get_state(self) -> dict:
        """Retourne l'état du jeu pour l'affichage"""
        return {
            "time": self.time,
            "score": self.score,
            "week": self.week_number,
            "passengers_waiting": sum(s.get_passenger_count() for s in self.stations),
            "passengers_delivered": self.total_passengers_delivered,
            "game_over": self.game_over,
            "available_lines": self.available_lines,
            "available_trains": self.available_trains,
            "station_count": len(self.stations),
            "line_count": len([l for l in self.lines if l is not None]),
        }
