"""
Module engine.py - Point d'entrée principal pour le moteur de jeu
Réexporte toutes les classes pour la rétrocompatibilité
"""

# Import des classes depuis leurs modules respectifs
from src.game.passenger import Passenger
from src.game.station import Station
from src.game.train import Train
from src.game.line import Line
from src.game.metro_game import MetroGame

# Import des constantes de configuration
from src.game.config import (
    WIDTH, HEIGHT, STATION_RADIUS, MIN_STATION_DISTANCE,
    TRAIN_SPEED, MAX_CAPACITY, TRAIN_WAITING_TIME,
    PASSENGER_SPAWN_RATE, STATION_SPAWN_INTERVAL,
    OVERCROWDED_LIMIT, OVERCROWDED_TIME_LIMIT,
    STATIONS_PER_WEEK, TRAINS_PER_WEEK, LINES_EVERY_N_WEEKS,
    INITIAL_LINES, INITIAL_TRAINS, INITIAL_TUNNELS,
    POINTS_PER_PASSENGER, SHAPES, LINE_COLORS, MAPS, TRAIN_WAITING_TIME
)

# Réexporter toutes les classes pour la rétrocompatibilité
__all__ = [
    'Passenger',
    'Station',
    'Train',
    'Line',
    'MetroGame',
    'SHAPES',
    'LINE_COLORS',
    'MAPS',
]
