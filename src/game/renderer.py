import pygame
import math
import numpy as np
from src.game.engine import SHAPES

# Couleurs (Style Mini Metro)
COLORS = {
    'bg': (245, 245, 240),      # Crème clair
    'station': (50, 50, 50),    # Gris foncé
    'line': (0, 120, 215),      # Bleu métro
    'train': (200, 50, 50),     # Rouge
    'passenger': (80, 80, 80),
    'text': (20, 20, 20)
}

class MetroRenderer:
    def __init__(self, game, width= 800, height=600):
        self.game = game
        self.width = width
        self.height = height
        self.screen = None
        
        # On initialise Pygame uniquement si on demande le rendu
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Mini Metro AI - Environment")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 16)

    def process_events(self):
        """Gère la fermeture de la fenêtre"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True

    def draw(self):
        """Fonction principale de dessin"""
        self.screen.fill(COLORS['bg'])

        # 1. Dessiner les connections (Rails)
        for u, v in self.game.graph.edges():
            pos_u = self.game.stations[u].pos
            pos_v = self.game.stations[v].pos
            pos_u = (float(pos_u[0]), float(pos_u[1]))
            pos_v = (float(pos_v[0]), float(pos_v[1]))
            
            # CORRECTION : On force la conversion en entiers (int)
            start_pos = (pos_u[0], pos_u[1])
            end_pos = (pos_v[0], pos_v[1])
            
            pygame.draw.line(self.screen, COLORS['line'], start_pos, end_pos, 5)

        # 2. Dessiner les stations
        for station in self.game.stations:
            self._draw_station(station)

        # 3. Dessiner les trains
        for train in self.game.trains:
            rect = pygame.Rect(0, 0, 20, 12)
            
            # CORRECTION : Idem pour le train qui a des coordonnées flottantes
            train_pixel_pos = (int(train.pos[0]), int(train.pos[1]))
            rect.center = train_pixel_pos
            
            pygame.draw.rect(self.screen, COLORS['train'], rect, border_radius=3)
            
            # Afficher nb passagers sur le train
            text = self.font.render(str(len(train.passengers)), True, (255, 255, 255))
            self.screen.blit(text, (rect.x + 5, rect.y - 2))

        # 4. UI (Temps, Score)
        info = f"Time: {self.game.time} | Waiting: {sum(s.get_passenger_count() for s in self.game.stations)}"
        surf = self.font.render(info, True, COLORS['text'])
        self.screen.blit(surf, (10, 10))

        if self.game.game_over:
            over_surf = self.font.render("GAME OVER", True, (255, 0, 0))
            self.screen.blit(over_surf, (self.width//2 - 40, self.height//2))

        pygame.display.flip()
        self.clock.tick(60)

    def _draw_station(self, station):
        x, y = station.pos
        x, y = float(x), float(y)
        size = 15
        color = COLORS['station']
        
        # Dessin de la forme selon le type
        if station.station_type == 0: # Rond
            pygame.draw.circle(self.screen, color, (x,y), size, 2)
        elif station.station_type == 1: # Triangle
            points = [
                (x, y - size),
                (x - size, y + size),
                (x + size, y + size)
            ]
            pygame.draw.polygon(self.screen, color, points, 2)
        elif station.station_type == 2: # Carré
            pygame.draw.rect(self.screen, color, (x - size, y - size, size*2, size*2), 2)

        # Dessin des passagers en attente (petits points à côté)
        width = 3
        p_color = (0, 0, 0)
        count = len(station.passengers)
        for i in range(count):
            # On les empile à droite de la station
            px = x + size + 5 + (i % width) * 8
            py = y - size + (i // width) * 8
            
            passenger = station.passengers[i]
            if passenger.destination_type == 0: pygame.draw.circle(self.screen, p_color, (px, py), width) # Veut aller Rond
            elif passenger.destination_type == 1: 
                points = [(px, py - width),
                (px - width, py + width),
                (px + width, py + width)]       
                pygame.draw.polygon(self.screen, p_color, points, width) # Veut aller Triangle
            elif passenger.destination_type == 2: 
                pygame.draw.rect(self.screen, p_color, (px - width, py - width, 6, 6)) # Veut aller Carré
            



    def close(self):
        pygame.quit()