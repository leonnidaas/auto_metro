"""
Configuration du jeu Mini Metro
Ce fichier contient toutes les constantes et paramètres du jeu
"""
from typing import Tuple, List, Dict

# --- DIMENSIONS ET PARAMÈTRES DE BASE ---
WIDTH = 800
HEIGHT = 600
STATION_RADIUS = 20
MIN_STATION_DISTANCE = 80  # Distance minimale entre stations

# --- PARAMÈTRES DES TRAINS ---
TRAIN_SPEED = 2.0
MAX_CAPACITY = 6
TRAIN_WAITING_TIME = 20  # Ticks d'arrêt en gare

# --- PARAMÈTRES DE SPAWN ---
PASSENGER_SPAWN_RATE = 0.002  # Probabilité par tick
STATION_SPAWN_INTERVAL = 5000  # Nouvelle station tous les 5000 ticks

# --- PARAMÈTRES DE GAME OVER ---
OVERCROWDED_LIMIT = 6  # Nombre max de passagers avant surcharge
OVERCROWDED_TIME_LIMIT = 7500  # Ticks avant game over

# --- PROGRESSION DU JEU ---
STATIONS_PER_WEEK = 7  # Nombre de stations pour passer une semaine
TRAINS_PER_WEEK = 1  # Trains gagnés par semaine
LINES_EVERY_N_WEEKS = 2  # Lignes gagnées tous les N semaines

# --- RESSOURCES INITIALES ---
INITIAL_LINES = 3
INITIAL_TRAINS = 4
INITIAL_TUNNELS = 2

# --- SCORE ---
POINTS_PER_PASSENGER = 10

# --- TYPES DE STATIONS ---
# 0: Rond, 1: Triangle, 2: Carré, 3: Croix, 4: Pentagone, 5: Étoile
SHAPES = [0, 1, 2, 3, 4, 5]
SHAPE_NAMES = {
    0: "Rond",
    1: "Triangle", 
    2: "Carré",
    3: "Croix",
    4: "Pentagone",
    5: "Étoile"
}

# --- COULEURS DES LIGNES ---
LINE_COLORS: List[Tuple[int, int, int]] = [
    (255, 0, 0),      # Rouge
    (0, 120, 215),    # Bleu
    (0, 200, 0),      # Vert
    (255, 165, 0),    # Orange
    (128, 0, 128),    # Violet
    (255, 192, 203),  # Rose
    (165, 42, 42),    # Marron
    (255, 255, 0),    # Jaune
]

# --- COULEURS POUR LE RENDU ---
COLORS = {
    'bg': (245, 245, 240),      # Crème clair
    'station': (50, 50, 50),    # Gris foncé
    'line': (0, 120, 215),      # Bleu métro
    'train': (200, 50, 50),     # Rouge
    'passenger': (80, 80, 80),
    'text': (20, 20, 20),
    'button': (100, 100, 100),
    'button_hover': (150, 150, 150),
    'overcrowded': (255, 50, 50),
    'ui_bg': (220, 220, 215),
    'river': (100, 150, 200),   # Bleu rivière
    'tunnel': (50, 50, 50),     # Gris tunnel
}

# --- MAPS DISPONIBLES ---
MAPS: Dict[str, Dict] = {
    'london': {
        'name': 'Londres',
        'river': [(0, 300), (800, 300)],  # Rivière horizontale
        'river_width': 80
    },
    'paris': {
        'name': 'Paris',
        'river': [(400, 0), (400, 600)],  # Rivière verticale
        'river_width': 60
    },
    'newyork': {
        'name': 'New York',
        'river': [(0, 250), (800, 350)],  # Rivière diagonale
        'river_width': 100
    },
    'tokyo': {
        'name': 'Tokyo',
        'river': None,  # Pas de rivière
        'river_width': 0
    },
}

# --- PARAMÈTRES DU ZOOM ---
ZOOM_SPEED = 0.001  # Vitesse de transition du zoom 0.001
ZOOM_DECREASE_PER_STATION = 0.02  # Diminution du zoom par station
MIN_ZOOM = 0.2  # Zoom minimum
MAX_ZOOM = 1.0  # Zoom maximum

# --- PARAMÈTRES DE L'INTERFACE ---
BUTTON_HEIGHT = 40
BUTTON_Y_OFFSET = 60  # Distance du bas de l'écran
FONT_SIZE = 16
FONT_SIZE_BIG = 24

# --- PARAMÈTRES DE DÉTECTION ---
STATION_CLICK_RADIUS = 25
LINE_CLICK_RADIUS = 4


## --- PARAMÈTRES ESTETIQUES ---
TRAIN_SIZE = (22, 15)  # Largeur, Hauteur du train en pixels
LINEWIDTH = 6  # Largeur des lignes de métro
EXTENSION_LENGTH = 25  # Taille des extrémités des lignes