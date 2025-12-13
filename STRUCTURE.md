# Structure du Code - Mini Metro

## Organisation des Fichiers

Le code a été réorganisé en modules séparés pour une meilleure maintenabilité :

### 📁 `src/game/`

#### Fichiers de Configuration
- **`config.py`** - Toutes les constantes et paramètres du jeu
  - Dimensions de la fenêtre
  - Paramètres de gameplay (vitesse, capacité, spawn rates)
  - Couleurs et styles
  - Configuration des maps

#### Fichiers de Classes (Objets)
- **`passenger.py`** - Classe `Passenger`
  - Représente un passager avec une destination
  - Gère l'état de transfert

- **`station.py`** - Classe `Station`
  - Représente une station de métro
  - Gère les passagers en attente
  - Détecte la surcharge

- **`train.py`** - Classe `Train`
  - Représente un train circulant sur une ligne
  - Gère le mouvement et le chargement/déchargement
  - Système de transfert intelligent des passagers

- **`line.py`** - Classe `Line`
  - Représente une ligne de métro
  - Contient les stations et les trains
  - Gère les boucles et les tunnels

#### Fichiers de Logique
- **`metro_game.py`** - Classe `MetroGame`
  - Moteur principal du jeu
  - Gère toute la logique de jeu
  - Spawn des stations et passagers
  - Détection de game over
  - Gestion des ressources

- **`engine.py`** - Module de compatibilité
  - Réexporte toutes les classes
  - Point d'entrée principal pour les imports

- **`renderer.py`** - Classe `MetroRenderer`
  - Gestion de l'affichage avec Pygame
  - Interface utilisateur (boutons, UI)
  - Système de zoom progressif
  - Interactions utilisateur (clics, touches)

#### Autres Fichiers
- **`graph_utils.py`** - Utilitaires pour les graphes (si nécessaire)

### 📁 Racine
- **`main.py`** - Point d'entrée de l'application
- **`requirements.txt`** - Dépendances Python

## Architecture des Classes

```
MetroGame (metro_game.py)
├── Station[] (station.py)
│   └── Passenger[] (passenger.py)
├── Line[] (line.py)
│   └── Train[] (train.py)
│       └── Passenger[] (passenger.py)
└── networkx.Graph (pour le routage)
```

## Flux de Données

1. **Initialisation** (`main.py`)
   ```python
   game = MetroGame(map_name='london')
   renderer = MetroRenderer(game)
   ```

2. **Boucle de Jeu**
   ```python
   while running:
       renderer.process_events()  # Input
       game.update()              # Logic
       renderer.draw()            # Rendering
   ```

3. **Mise à Jour** (`MetroGame.update()`)
   - Spawn de stations
   - Génération de passagers
   - Déplacement des trains
   - Vérification game over

## Avantages de cette Structure

✅ **Séparation des préoccupations**
- Chaque classe a une responsabilité unique
- Facilite la compréhension du code

✅ **Maintenabilité**
- Modifications localisées
- Facile de trouver et corriger des bugs

✅ **Testabilité**
- Chaque module peut être testé indépendamment
- Import sélectif des composants

✅ **Extensibilité**
- Facile d'ajouter de nouvelles fonctionnalités
- Peut ajouter de nouvelles maps, types de stations, etc.

✅ **Réutilisabilité**
- Les classes peuvent être utilisées dans d'autres projets
- Configuration centralisée et réutilisable

## Exemple d'Import

```python
# Import depuis engine.py (rétrocompatible)
from src.game.engine import MetroGame, Station, Train

# Ou import direct depuis les modules
from src.game.metro_game import MetroGame
from src.game.station import Station
from src.game.train import Train
from src.game.config import COLORS, MAPS
```

## Configuration

Toutes les constantes sont dans `config.py` :

```python
# Gameplay
PASSENGER_SPAWN_RATE = 0.002
STATION_SPAWN_INTERVAL = 5000
TRAIN_SPEED = 2.0
MAX_CAPACITY = 6

# Ressources initiales
INITIAL_LINES = 3
INITIAL_TRAINS = 4
INITIAL_TUNNELS = 2

# Progression
STATIONS_PER_WEEK = 7
TRAINS_PER_WEEK = 1
LINES_EVERY_N_WEEKS = 2
```

## Prochaines Étapes

Pour continuer l'amélioration :

1. **Tests unitaires** - Créer des tests pour chaque module
2. **Documentation** - Ajouter des docstrings détaillées
3. **Optimisation** - Profiler et optimiser les performances
4. **Fonctionnalités** - Ajouter de nouveaux types de stations, trains spéciaux, etc.
