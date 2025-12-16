import pygame
import math
import numpy as np
from src.game.config import (
    COLORS, SHAPES, WIDTH, HEIGHT,
    ZOOM_SPEED, ZOOM_DECREASE_PER_STATION, MIN_ZOOM, MAX_ZOOM,
    BUTTON_HEIGHT, BUTTON_Y_OFFSET, FONT_SIZE, FONT_SIZE_BIG,
    STATION_CLICK_RADIUS, LINE_CLICK_RADIUS, TRAIN_SIZE, LINEWIDTH, EXTENSION_LENGTH
)
from typing import Optional, List, Tuple

class Button:
    def __init__(self, x, y, width, height, text, color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover = False
        
    def draw(self, screen, font):
        color = COLORS['button_hover'] if self.hover else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, COLORS['text'], self.rect, 2, border_radius=5)
        
        text_surf = font.render(self.text, True, COLORS['text'])
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
    
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)
    
    def update_hover(self, pos):
        self.hover = self.rect.collidepoint(pos)

class MetroRenderer:
    def __init__(self, game, width=800, height=600):
        self.game = game
        self.width = width
        self.height = height
        self.screen = None
        
        # Mode d'interaction
        self.mode = 'normal'  # 'normal', 'draw_line', 'add_train', 'extend_line', 'make_loop', 'remove_station'
        self.selected_stations = []  # Pour créer une ligne
        self.selected_line_id = None  # Pour ajouter un train ou modifier une ligne
        self.extend_at_start = False  # Pour l'extension de ligne
        self.insert_after_index = None  # Pour insertion au milieu d'une ligne
        self.paused = False
        
        # Interface
        self.buttons = []
        
        # Système de zoom progressif
        self.zoom = MAX_ZOOM
        self.target_zoom = MAX_ZOOM
        self.zoom_speed = ZOOM_SPEED  # Vitesse de transition du zoom
        self.camera_x = 0
        self.camera_y = 0
        
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("Mini Metro")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", FONT_SIZE)
        self.big_font = pygame.font.SysFont("Arial", FONT_SIZE_BIG, bold=True)
        
        self._create_ui()
    
    def _create_ui(self):
        """Crée les boutons d'interface"""
        y_start = self.height - BUTTON_Y_OFFSET
        
        self.btn_new_line = Button(10, y_start, 90, BUTTON_HEIGHT, "New Line", COLORS['button'])
        self.btn_extend_line = Button(110, y_start, 100, BUTTON_HEIGHT, "Extend Line", COLORS['button'])
        self.btn_remove_station = Button(220, y_start, 110, BUTTON_HEIGHT, "Remove Station", COLORS['button'])
       
        self.btn_add_train = Button(440, y_start, 90, BUTTON_HEIGHT, "Add Train", COLORS['button'])
        self.btn_pause = Button(540, y_start, 70, BUTTON_HEIGHT, "Pause", COLORS['button'])
        self.btn_speed = Button(620, y_start, 80, BUTTON_HEIGHT, "Speed 1x", COLORS['button'])
        
        self.buttons = [self.btn_new_line, self.btn_extend_line, self.btn_remove_station,
                       self.btn_add_train, self.btn_pause, self.btn_speed]
        
        # Bouton restart (sera affiché seulement au game over)
        self.btn_restart = Button(self.width//2 - 60, self.height//2 + 50, 120, BUTTON_HEIGHT, "Restart", COLORS['button'])
        
        self.speed_multiplier = 1
    
    def update_zoom(self):
        """Met à jour le zoom progressif en fonction du nombre de stations"""
        if not self.game.stations or len(self.game.stations) <= 3:
            self.target_zoom = MAX_ZOOM
        else:
            # Calculer la boîte englobante de toutes les stations
            min_x = min(s.pos[0] for s in self.game.stations)
            max_x = max(s.pos[0] for s in self.game.stations)
            min_y = min(s.pos[1] for s in self.game.stations)
            max_y = max(s.pos[1] for s in self.game.stations)
            
            # Ajouter une marge
            margin = 100
            width_needed = max_x - min_x + 2 * margin
            height_needed = max_y - min_y + 2 * margin
            
            # Calculer le zoom nécessaire pour tout voir
            zoom_x = self.width / width_needed if width_needed > 0 else MAX_ZOOM
            zoom_y = self.height / height_needed if height_needed > 0 else MAX_ZOOM
            
            # Prendre le plus petit zoom pour que tout soit visible
            self.target_zoom = max(MIN_ZOOM, min(zoom_x, zoom_y, MAX_ZOOM))
        
        # Transition douce vers le zoom cible
        if abs(self.zoom - self.target_zoom) > 0.001:
            self.zoom += (self.target_zoom - self.zoom) * self.zoom_speed
        else:
            self.zoom = self.target_zoom
        
        # Centrer la caméra sur le centre des stations
        if self.game.stations:
            min_x = min(s.pos[0] for s in self.game.stations)
            max_x = max(s.pos[0] for s in self.game.stations)
            min_y = min(s.pos[1] for s in self.game.stations)
            max_y = max(s.pos[1] for s in self.game.stations)
            
            center_x = (min_x + max_x) / 2
            center_y = (min_y + max_y) / 2
            
            self.camera_x = center_x - self.width / (2 * self.zoom)
            self.camera_y = center_y - self.height / (2 * self.zoom)
    
    def world_to_screen(self, x, y):
        """Convertit des coordonnées du monde en coordonnées écran avec zoom"""
        screen_x = (x - self.camera_x) * self.zoom
        screen_y = (y - self.camera_y) * self.zoom
        return int(screen_x), int(screen_y)
    
    def screen_to_world(self, screen_x, screen_y):
        """Convertit des coordonnées écran en coordonnées monde (inverse du zoom)"""
        world_x = screen_x / self.zoom + self.camera_x
        world_y = screen_y / self.zoom + self.camera_y
        return world_x, world_y

    def process_events(self):
        """Gère les événements (fermeture, clics, etc.)"""
        mouse_pos = pygame.mouse.get_pos()
        
        # Mise à jour du hover sur les boutons
        for btn in self.buttons:
            btn.update_hover(mouse_pos)
        
        if self.game.game_over:
            self.btn_restart.update_hover(mouse_pos)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Clic gauche
                # Si game over, vérifier le bouton restart d'abord
                if self.game.game_over:
                    if self.btn_restart.is_clicked(mouse_pos):
                        self._restart_game()
                        continue
                
                # Sinon, gérer les clics UI normaux
                if self._handle_ui_click(mouse_pos):
                    continue  # Un bouton a été cliqué
                    
                # Clic sur le terrain de jeu (seulement si pas game over)
                if not self.game.game_over:
                    self._handle_game_click(mouse_pos)
            
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.paused = not self.paused
                    self.btn_pause.text = "Resume" if self.paused else "Pause"
                elif event.key == pygame.K_ESCAPE:
                    # Annuler le mode actuel
                    self.mode = 'normal'
                    self.selected_stations = []
                    self.selected_line_id = None
                    self.extend_at_start = False
                    self.insert_after_index = None
                elif event.key == pygame.K_RETURN:
                    if self.mode == 'draw_line':
                        # Valider la création de la ligne
                        if len(self.selected_stations) >= 2:
                            line = self.game.add_line(self.selected_stations)
                            if line:
                                # Ajouter automatiquement un train à la ligne
                                self.game.add_train_to_line(line.id)
                                print(f"✓ Nouvelle ligne créée avec {len(self.selected_stations)} stations")
                            else:
                                print("✗ Impossible de créer la ligne (manque de ressources)")
                            self.mode = 'normal'
                            self.selected_stations = []
                    elif self.mode == 'extend_line':
                        # Valider l'extension de la ligne
                        if self.selected_line_id is not None and len(self.selected_stations) >= 1:
                            if self.game.extend_line(self.selected_line_id, self.selected_stations, 
                                                    self.extend_at_start, self.insert_after_index):
                                print(f"✓ Ligne {self.selected_line_id} étendue de {len(self.selected_stations)} stations")
                            else:
                                print("✗ Impossible d'étendre la ligne (manque de tunnels?)")
                            self.mode = 'normal'
                            self.selected_stations = []
                            self.selected_line_id = None
                            self.extend_at_start = False
                            self.insert_after_index = None
        return True
    
    def _restart_game(self):
        """Redémarre le jeu"""
        map_name = self.game.map_name  # Garder la même map
        self.game.__init__(map_name)
        self.mode = 'normal'
        self.selected_stations = []
        self.selected_line_id = None
        self.extend_at_start = False
        self.insert_after_index = None  # Pour insertion au milieu d'une ligne
        self.paused = False
        self.speed_multiplier = 1
        self.btn_pause.text = "Pause"
        self.btn_speed.text = "Speed 1x"
    
    def _handle_ui_click(self, pos) -> bool:
        """Gère les clics sur l'interface. Retourne True si un bouton a été cliqué."""
        if self.btn_new_line.is_clicked(pos):
            if self.game.available_lines > 0:
                self.mode = 'draw_line'
                self.selected_stations = []
                self.selected_line_id = None
            return True
        
        elif self.btn_extend_line.is_clicked(pos):
            self.mode = 'extend_line'
            self.selected_line_id = None
            self.selected_stations = []
            self.insert_after_index = None
            return True
        
        elif self.btn_remove_station.is_clicked(pos):
            self.mode = 'remove_station'
            self.selected_line_id = None
            self.selected_stations = []
            return True
            
        elif self.btn_add_train.is_clicked(pos):
            if self.game.available_trains > 0:
                self.mode = 'add_train'
                self.selected_line_id = None
            return True
            
        elif self.btn_pause.is_clicked(pos):
            self.paused = not self.paused
            self.btn_pause.text = "Resume" if self.paused else "Pause"
            return True
            
        elif self.btn_speed.is_clicked(pos):
            self.speed_multiplier = (self.speed_multiplier % 3) + 1
            self.btn_speed.text = f"Speed {self.speed_multiplier}x"
            return True
            
        return False
    
    def _handle_game_click(self, pos):
        """Gère les clics sur le terrain de jeu avec détection intelligente du contexte"""
        # Convertir les coordonnées écran en coordonnées monde
        world_x, world_y = self.screen_to_world(pos[0], pos[1])
        world_pos = (world_x, world_y)
        
        # Si on est en mode normal, détecter automatiquement l'action
        if self.mode == 'normal':
            # Vérifier si on clique sur une ligne (pour étendre ou ajouter un train)
            clicked_line = self._find_clicked_line(world_pos)
            if clicked_line:
                # Shift+clic pour ajouter un train, sinon pour étendre
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]:
                    # Ajouter un train
                    if self.game.available_trains > 0:
                        self.game.add_train_to_line(clicked_line.id)
                        print(f"✓ Train ajouté à la ligne {clicked_line.id}")
                    else:
                        print("✗ Pas de train disponible")
                else:
                    # Étendre la ligne à partir du point cliqué
                    self.mode = 'extend_line'
                    self.selected_line_id = clicked_line.id
                    self.selected_stations = []
                    
                    # Trouver le segment le plus proche du clic
                    min_dist = float('inf')
                    best_index = 0
                    extension_threshold = 25 / self.zoom  # Zone de détection des extrémités (incluant le T)
                    
                    # D'abord vérifier si on clique près d'une extrémité (zone T)
                    if not clicked_line.is_loop:
                        first_station = self.game.stations[clicked_line.stations[0]]
                        second_station = self.game.stations[clicked_line.stations[1]]
                        last_station = self.game.stations[clicked_line.stations[-1]]
                        before_last_station = self.game.stations[clicked_line.stations[-2]]
                        
                        # Calculer les directions vers l'extérieur
                        direction_start = first_station.pos - second_station.pos
                        length_start = np.linalg.norm(direction_start)
                        if length_start > 0:
                            direction_start = direction_start / length_start
                        
                        direction_end = last_station.pos - before_last_station.pos
                        length_end = np.linalg.norm(direction_end)
                        if length_end > 0:
                            direction_end = direction_end / length_end
                        
                        # Position du T au début (15 pixels au-delà de la station)
                        t_pos_start = first_station.pos + direction_start * 15
                        # Position du T à la fin
                        t_pos_end = last_station.pos + direction_end * 15
                        
                        # Distance au début (vers le T)
                        dist_to_start = np.linalg.norm(t_pos_start - np.array(world_pos))
                        # Distance à la fin (vers le T)
                        dist_to_end = np.linalg.norm(t_pos_end - np.array(world_pos))
                        
                        # Si on clique dans la zone d'extension (zone du T)
                        if dist_to_start < extension_threshold:
                            self.extend_at_start = True
                            self.insert_after_index = None
                            print(f"Mode extension au début de la ligne (zone T)")
                            return
                        elif dist_to_end < extension_threshold:
                            self.extend_at_start = False
                            self.insert_after_index = None
                            print(f"Mode extension à la fin de la ligne (zone T)")
                            return
                    
                    # Si pas sur une extrémité, trouver le segment le plus proche
                    for i in range(len(clicked_line.stations)):
                        station1 = self.game.stations[clicked_line.stations[i]]
                        # Pour une boucle, le segment suivant boucle sur le début
                        if clicked_line.is_loop:
                            station2_idx = (i + 1) % len(clicked_line.stations)
                        else:
                            # Pour une ligne normale, s'arrêter avant la fin
                            if i >= len(clicked_line.stations) - 1:
                                break
                            station2_idx = i + 1
                        
                        station2 = self.game.stations[clicked_line.stations[station2_idx]]
                        dist = self._point_to_segment_distance(world_pos, station1.pos, station2.pos)
                        
                        if dist < min_dist:
                            min_dist = dist
                            best_index = i
                    
                    # Clic sur un segment au milieu -> insertion
                    if not clicked_line.is_loop:
                        self.extend_at_start = False
                        self.insert_after_index = best_index
                        print(f"Mode insertion au milieu (après station {best_index})")
                    else:
                        # Pour une boucle, toujours insérer après le segment cliqué
                        self.insert_after_index = best_index
                        self.extend_at_start = False
                        print(f"Mode insertion dans la boucle (après station {best_index})")
                return
            
            # Vérifier si on clique sur une station (pour commencer une nouvelle ligne)
            clicked_station = self._find_clicked_station(world_pos)
            if clicked_station:
                if self.game.available_lines > 0:
                    self.mode = 'draw_line'
                    self.selected_stations = [clicked_station.id]
                    print(f"Nouvelle ligne (ENTER pour valider, L pour boucle)")
                else:
                    print("✗ Pas de ligne disponible")
                return
        
        elif self.mode == 'draw_line':
            # Trouver la station cliquée
            clicked_station = self._find_clicked_station(world_pos)
            if clicked_station:
                # Si on clique sur la première station et qu'on a au moins 3 stations, créer une boucle
                if len(self.selected_stations) >= 3 and clicked_station.id == self.selected_stations[0]:
                    # Fermer la boucle
                    self.selected_stations.append(clicked_station.id)
                    # Créer la ligne en boucle immédiatement
                    line = self.game.add_line(self.selected_stations)
                    if line:
                        self.game.add_train_to_line(line.id)
                        print(f"✓ Nouvelle ligne en boucle créée avec {len(self.selected_stations)-1} stations")
                    else:
                        print("✗ Impossible de créer la ligne (manque de ressources)")
                    self.mode = 'normal'
                    self.selected_stations = []
                elif clicked_station.id not in self.selected_stations:
                    self.selected_stations.append(clicked_station.id)
                
        elif self.mode == 'extend_line':
            # Sélectionner les nouvelles stations
            clicked_station = self._find_clicked_station(world_pos)
            if clicked_station:
                line = self.game.lines[self.selected_line_id]
                
                # Vérifier si on clique sur la première station pour fermer la boucle
                if not line.is_loop and clicked_station.id == line.stations[0] and len(self.selected_stations) > 0:
                    # Ajouter la première station à la fin pour signaler une boucle
                    self.selected_stations.append(clicked_station.id)
                    print(f"Bouclage détecté! Appuyez sur ENTER pour confirmer")
                elif clicked_station.id not in self.selected_stations:
                    # Ne pas ajouter une station déjà sur la ligne (sauf pour boucler)
                    if clicked_station.id not in line.stations:
                        self.selected_stations.append(clicked_station.id)
                
        elif self.mode == 'add_train':
            # Trouver la ligne cliquée (via ses stations)
            for line in self.game.lines:
                if line is None:
                    continue
                for station_id in line.stations:
                    station = self.game.stations[station_id]
                    dist = np.linalg.norm(station.pos - np.array(pos))
                    if dist < 25:
                        self.game.add_train_to_line(line.id)
                        self.mode = 'normal'
                        return
        
        elif self.mode == 'remove_station':
            # Étape 1: Sélectionner la ligne
            if self.selected_line_id is None:
                for line in self.game.lines:
                    if line is None:
                        continue
                    for station_id in line.stations:
                        station = self.game.stations[station_id]
                        dist = np.linalg.norm(station.pos - np.array(pos))
                        if dist < 25:
                            self.selected_line_id = line.id
                            print(f"Ligne {line.id} sélectionnée. Cliquez sur une station pour la retirer.")
                            return
            # Étape 2: Retirer la station cliquée de la ligne sélectionnée
            else:
                line = self.game.lines[self.selected_line_id]
                clicked_station = self._find_clicked_station(pos)
                if clicked_station and clicked_station.id in line.stations:
                    if self.game.remove_station_from_line(self.selected_line_id, clicked_station.id):
                        print(f"✓ Station {clicked_station.id} retirée de la ligne {self.selected_line_id}")
                        self.selected_line_id = None
                        self.mode = 'normal'
                    else:
                        print(f"✗ Impossible de retirer cette station (ligne doit avoir au moins 2 stations)")
                        self.selected_line_id = None
                        self.mode = 'normal'
                else:
                    print("Cette station n'est pas sur la ligne sélectionnée")
                    self.selected_line_id = None
    
    def _find_clicked_station(self, world_pos):
        """Trouve la station cliquée en coordonnées monde"""
        for station in self.game.stations:
            dist = np.linalg.norm(station.pos - np.array(world_pos))
            if dist < STATION_CLICK_RADIUS / self.zoom:  # Rayon de détection ajusté au zoom
                return station
        return None
    
    def _find_clicked_line(self, world_pos):
        """Trouve la ligne cliquée en coordonnées monde"""
        line_spacing = (LINEWIDTH * 2) / self.zoom
        
        for line in self.game.lines:
            if line is None:
                continue
            # Vérifier si on clique près d'un segment de la ligne
            for i in range(len(line.stations) - 1):
                u, v = line.stations[i], line.stations[i + 1]
                station1 = self.game.stations[u]
                station2 = self.game.stations[v]
                
                # Calculer l'offset pour ce segment (même logique que dans _draw_line)
                direction = station2.pos - station1.pos
                length = np.linalg.norm(direction)
                offset = np.array([0.0, 0.0])
                
                if length > 0 and self.game.graph.has_edge(u, v):
                    direction = direction / length
                    shared_lines = self.game.graph[u][v].get('lines', [])
                    if len(shared_lines) > 1:
                        perpendicular = np.array([-direction[1], direction[0]])
                        line_index = shared_lines.index(line.id) if line.id in shared_lines else 0
                        total_lines = len(shared_lines)
                        offset_distance = (line_index - (total_lines - 1) / 2) * line_spacing
                        offset = perpendicular * offset_distance
                
                # Appliquer l'offset aux positions
                station1_pos = station1.pos + offset
                station2_pos = station2.pos + offset
                
                # Distance point-segment avec offset
                if self._point_to_segment_distance(world_pos, station1_pos, station2_pos) < LINE_CLICK_RADIUS / self.zoom:
                    return line
            
            # Pour les boucles, vérifier le segment de fermeture
            if line.is_loop and len(line.stations) > 0:
                u, v = line.stations[-1], line.stations[0]
                station1 = self.game.stations[u]
                station2 = self.game.stations[v]
                
                # Calculer l'offset pour le segment de fermeture
                direction = station2.pos - station1.pos
                length = np.linalg.norm(direction)
                offset = np.array([0.0, 0.0])
                
                if length > 0 and self.game.graph.has_edge(u, v):
                    direction = direction / length
                    shared_lines = self.game.graph[u][v].get('lines', [])
                    if len(shared_lines) > 1:
                        perpendicular = np.array([-direction[1], direction[0]])
                        line_index = shared_lines.index(line.id) if line.id in shared_lines else 0
                        total_lines = len(shared_lines)
                        offset_distance = (line_index - (total_lines - 1) / 2) * line_spacing
                        offset = perpendicular * offset_distance
                
                station1_pos = station1.pos + offset
                station2_pos = station2.pos + offset
                
                if self._point_to_segment_distance(world_pos, station1_pos, station2_pos) < LINE_CLICK_RADIUS / self.zoom:
                    return line
        
        return None
    
    def _point_to_segment_distance(self, point, seg_start, seg_end):
        """Calcule la distance d'un point à un segment"""
        point = np.array(point)
        seg_start = np.array(seg_start)
        seg_end = np.array(seg_end)
        
        line_vec = seg_end - seg_start
        point_vec = point - seg_start
        line_len = np.linalg.norm(line_vec)
        
        if line_len == 0:
            return np.linalg.norm(point_vec)
        
        line_unitvec = line_vec / line_len
        proj_length = np.dot(point_vec, line_unitvec)
        
        if proj_length < 0:
            return np.linalg.norm(point_vec)
        elif proj_length > line_len:
            return np.linalg.norm(point - seg_end)
        else:
            proj = seg_start + line_unitvec * proj_length
            return np.linalg.norm(point - proj)

    def draw(self):
        """Fonction principale de dessin"""
        # Mettre à jour le zoom progressif
        self.update_zoom()
        
        self.screen.fill(COLORS['bg'])

        # 0. Dessiner la rivière si elle existe
        self._draw_river()

        # 1. Dessiner les lignes (rails)
        for line in self.game.lines:
            if line is None:
                continue
            self._draw_line(line)

        # 2. Dessiner les stations
        for station in self.game.stations:
            self._draw_station(station)

        # 3. Dessiner les trains
        for train in self.game.trains:
            self._draw_train(train)
        
        # 4. Dessiner la ligne en cours de création/extension
        if self.mode == 'draw_line' and len(self.selected_stations) > 0:
            self._draw_temp_line()
        elif self.mode == 'extend_line':
            self._draw_extend_preview()
        elif self.mode == 'remove_station':
            self._draw_remove_station_preview()

        # 5. Dessiner l'UI
        self._draw_ui()
        
        # 6. Messages d'aide
        self._draw_help_text()

        pygame.display.flip()
        self.clock.tick(60 * self.speed_multiplier)
    
    def _draw_river(self):
        """Dessine la rivière si elle existe"""
        if not self.game.river:
            return
        
        river_start, river_end = self.game.river
        width = int(self.game.river_width * self.zoom)
        
        if self.game.map_name == 'london':  # Rivière horizontale
            y_world = river_start[1]
            # Convertir la position de la rivière en coordonnées écran
            _, y_screen = self.world_to_screen(0, y_world)
            rect = pygame.Rect(0, y_screen - width//2, self.width, width)
            pygame.draw.rect(self.screen, COLORS['river'], rect)
            # Bordures
            pygame.draw.line(self.screen, (80, 120, 160), (0, y_screen - width//2), (self.width, y_screen - width//2), 2)
            pygame.draw.line(self.screen, (80, 120, 160), (0, y_screen + width//2), (self.width, y_screen + width//2), 2)
        elif self.game.map_name == 'paris':  # Rivière verticale
            x_world = river_start[0]
            # Convertir la position de la rivière en coordonnées écran
            x_screen, _ = self.world_to_screen(x_world, 0)
            rect = pygame.Rect(x_screen - width//2, 0, width, self.height)
            pygame.draw.rect(self.screen, COLORS['river'], rect)
            pygame.draw.line(self.screen, (80, 120, 160), (x_screen - width//2, 0), (x_screen - width//2, self.height), 2)
            pygame.draw.line(self.screen, (80, 120, 160), (x_screen + width//2, 0), (x_screen + width//2, self.height), 2)
    
    def _draw_line(self, line):
        """Dessine une ligne de métro avec extensions aux extrémités"""
        stations = line.stations
        width = max(2, int(LINEWIDTH * self.zoom))
        extension_length = int(EXTENSION_LENGTH * self.zoom)  # Longueur de l'extension au-delà de la station
        line_spacing = LINEWIDTH / self.zoom  # Espacement entre lignes parallèles
        
        for i in range(len(stations) - 1):
            u, v = stations[i], stations[i+1]
            station_u = self.game.stations[u]
            station_v = self.game.stations[v]
            pos_u_world = station_u.pos
            pos_v_world = station_v.pos
            
            # Calculer la direction du segment
            direction = pos_v_world - pos_u_world
            length = np.linalg.norm(direction)
            if length > 0:
                direction = direction / length
            
            # Calculer l'offset pour les lignes parallèles
            offset = np.array([0.0, 0.0])
            if self.game.graph.has_edge(u, v):
                shared_lines = self.game.graph[u][v].get('lines', [])
                if len(shared_lines) > 1:
                    # Calculer le vecteur perpendiculaire
                    perpendicular = np.array([-direction[1], direction[0]])
                    # Trouver l'index de la ligne courante
                    line_index = shared_lines.index(line.id) if line.id in shared_lines else 0
                    # Calculer l'offset centré
                    total_lines = len(shared_lines)
                    offset_distance = (line_index - (total_lines - 1) / 2) * line_spacing
                    offset = perpendicular * offset_distance
            
            # Appliquer l'offset
            pos_u_world_offset = pos_u_world + offset
            pos_v_world_offset = pos_v_world + offset
            
            # Étendre le segment aux extrémités si c'est le début ou la fin (et pas une boucle)
            start_pos = pos_u_world_offset
            end_pos = pos_v_world_offset
            
            if not line.is_loop:
                if i == 0:  # Premier segment - étendre au début
                    start_pos = pos_u_world_offset - direction * (extension_length / self.zoom)
                if i == len(stations) - 2:  # Dernier segment - étendre à la fin
                    end_pos = pos_v_world_offset + direction * (extension_length / self.zoom)
            
            # Convertir en coordonnées écran
            pos_u = self.world_to_screen(start_pos[0], start_pos[1])
            pos_v = self.world_to_screen(end_pos[0], end_pos[1])
            
            # Vérifier si c'est un tunnel
            is_tunnel = False
            if self.game.graph.has_edge(u, v):
                is_tunnel = self.game.graph[u][v].get('tunnel', False)
            
            if is_tunnel:
                # Dessiner un tunnel (ligne pointillée) que au dessus de la rivière
                self._draw_dashed_line(pos_u, pos_v, line.color, width, int(10 * self.zoom))
            else:
                # Ligne normale
                pygame.draw.line(self.screen, line.color, pos_u, pos_v, width)
        
        # Dessiner les marqueurs en T aux extrémités (si pas une boucle)
        # if not line.is_loop and len(stations) >= 2:
        t_bar_width = int(12 * self.zoom)  # Largeur de la barre du T
        t_stem_length = int(8 * self.zoom)  # Longueur de la tige du T
        t_thickness = max(2, int(3 * self.zoom))
        
        # Marqueur T au début
        first_station = self.game.stations[stations[0]]
        second_station = self.game.stations[stations[1]]
        direction_start = first_station.pos - second_station.pos
        length_start = np.linalg.norm(direction_start)
        if length_start > 0:
            direction_start = direction_start / length_start
            # Point de départ du T (au bout de l'extension)
            t_start = first_station.pos + direction_start * (extension_length / self.zoom)
            # Point de fin de la tige du T
            t_end = first_station.pos + direction_start * ((extension_length - t_stem_length) / self.zoom)
            
            # Dessiner la tige du T (dans la direction de la ligne)
            t_start_screen = self.world_to_screen(t_start[0], t_start[1])
            t_end_screen = self.world_to_screen(t_end[0], t_end[1])
            pygame.draw.line(self.screen, line.color, t_start_screen, t_end_screen, t_thickness)
            
            # Dessiner la barre du T (perpendiculaire à la ligne)
            perp = np.array([-direction_start[1], direction_start[0]])
            t_left = t_start + perp * (t_bar_width / (2 * self.zoom))
            t_right = t_start - perp * (t_bar_width / (2 * self.zoom))
            t_left_screen = self.world_to_screen(t_left[0], t_left[1])
            t_right_screen = self.world_to_screen(t_right[0], t_right[1])
            pygame.draw.line(self.screen, line.color, t_left_screen, t_right_screen, t_thickness)
        
        # Marqueur T à la fin
        last_station = self.game.stations[stations[-1]]
        before_last_station = self.game.stations[stations[-2]]
        direction_end = last_station.pos - before_last_station.pos
        length_end = np.linalg.norm(direction_end)
        if length_end > 0:
            direction_end = direction_end / length_end
            # Point de départ du T (au bout de l'extension)
            t_start = last_station.pos + direction_end * (extension_length / self.zoom)
            # Point de fin de la tige du T
            t_end = last_station.pos + direction_end * ((extension_length - t_stem_length) / self.zoom)
            
            # Dessiner la tige du T (dans la direction de la ligne)
            t_start_screen = self.world_to_screen(t_start[0], t_start[1])
            t_end_screen = self.world_to_screen(t_end[0], t_end[1])
            pygame.draw.line(self.screen, line.color, t_start_screen, t_end_screen, t_thickness)
            
            # Dessiner la barre du T (perpendiculaire à la ligne)
            perp = np.array([-direction_end[1], direction_end[0]])
            t_left = t_start + perp * (t_bar_width / (2 * self.zoom))
            t_right = t_start - perp * (t_bar_width / (2 * self.zoom))
            t_left_screen = self.world_to_screen(t_left[0], t_left[1])
            t_right_screen = self.world_to_screen(t_right[0], t_right[1])
            pygame.draw.line(self.screen, line.color, t_left_screen, t_right_screen, t_thickness)

        # Si c'est une boucle, connecter la dernière à la première
        # if line.is_loop and len(stations) > 2:
        #     u, v = stations[-1], stations[0]
        #     station_u = self.game.stations[u]
        #     station_v = self.game.stations[v]
        #     pos_u = self.world_to_screen(station_u.pos[0], station_u.pos[1])
        #     pos_v = self.world_to_screen(station_v.pos[0], station_v.pos[1])
            
        #     is_tunnel = False
        #     if self.game.graph.has_edge(u, v):
        #         is_tunnel = self.game.graph[u][v].get('tunnel', False)
            
        #     if is_tunnel:
        #         self._draw_dashed_line(pos_u, pos_v, line.color, width, int(10 * self.zoom))
        #     else:
        #         pygame.draw.line(self.screen, line.color, pos_u, pos_v, width)
    
    def _draw_dashed_line(self, start, end, color, width, dash_length):
        """Dessine une ligne pointillée pour représenter un tunnel"""
        start = np.array(start, dtype=float)
        end = np.array(end, dtype=float)
        direction = end - start
        length = np.linalg.norm(direction)
        direction = direction / length if length > 0 else direction
        
        num_dashes = int(length / (dash_length * 2))
        for i in range(num_dashes):
            dash_start = start + direction * (i * dash_length * 2)
            dash_end = start + direction * (i * dash_length * 2 + dash_length)
            pygame.draw.line(self.screen, color, dash_start, dash_end, width)
    
    def _draw_temp_line(self):
        """Dessine la ligne temporaire pendant la création"""
        if len(self.selected_stations) < 1:
            return
            
        for i in range(len(self.selected_stations) - 1):
            station_u = self.game.stations[self.selected_stations[i]]
            station_v = self.game.stations[self.selected_stations[i+1]]
            pos_u = self.world_to_screen(station_u.pos[0], station_u.pos[1])
            pos_v = self.world_to_screen(station_v.pos[0], station_v.pos[1])
            width = max(2, int(3 * self.zoom))
            pygame.draw.line(self.screen, (150, 150, 150), pos_u, pos_v, width)
        
        # Si on a au moins 3 stations, surligner la première station pour montrer qu'on peut fermer la boucle
        if len(self.selected_stations) >= 3:
            first_station = self.game.stations[self.selected_stations[0]]
            first_pos = self.world_to_screen(first_station.pos[0], first_station.pos[1])
            # Cercle vert pulsant pour indiquer qu'on peut fermer la boucle
            pulse = int(5 + 3 * abs(np.sin(self.game.time * 0.1)))
            pygame.draw.circle(self.screen, (0, 255, 0), first_pos, int((20 + pulse) * self.zoom), 3)
        
        # Ligne vers la souris
        if len(self.selected_stations) > 0:
            last_station = self.game.stations[self.selected_stations[-1]]
            last_pos = self.world_to_screen(last_station.pos[0], last_station.pos[1])
            mouse_pos = pygame.mouse.get_pos()
            width = max(1, int(2 * self.zoom))
            pygame.draw.line(self.screen, (200, 200, 200), last_pos, mouse_pos, width)
    
    def _draw_extend_preview(self):
        """Dessine l'aperçu lors de l'extension d'une ligne"""
        if self.selected_line_id is not None:
            line = self.game.lines[self.selected_line_id]
            # Surligner la ligne sélectionnée
            for i in range(len(line.stations) - 1):
                u, v = line.stations[i], line.stations[i+1]
                station_u = self.game.stations[u]
                station_v = self.game.stations[v]
                pos_u = self.world_to_screen(station_u.pos[0], station_u.pos[1])
                pos_v = self.world_to_screen(station_v.pos[0], station_v.pos[1])
                # Dessiner une ligne épaisse pour surligner
                width_highlight = max(4, int(8 * self.zoom))
                width_line = max(3, int(5 * self.zoom))
                pygame.draw.line(self.screen, (255, 200, 0), pos_u, pos_v, width_highlight)
                pygame.draw.line(self.screen, line.color, pos_u, pos_v, width_line)
            
            # Afficher les marqueurs en T pulsants aux extrémités si aucune station n'est sélectionnée
            if len(self.selected_stations) == 0 and not line.is_loop:
                t_bar_width = int(15 * self.zoom)
                t_stem_length = int(10 * self.zoom)
                t_thickness = max(3, int(4 * self.zoom))
                pulse = abs(np.sin(self.game.time * 0.15))
                pulse_color_start = (int(0 + 255 * pulse), int(150 + 105 * pulse), 255)
                pulse_color_end = (255, int(150 + 105 * pulse), int(0 + 255 * pulse))
                extension_length = int(EXTENSION_LENGTH * self.zoom)
                
                # Marqueur T au début (bleu pulsant)
                first_station = self.game.stations[line.stations[0]]
                second_station = self.game.stations[line.stations[1]]
                direction_start = first_station.pos - second_station.pos
                length_start = np.linalg.norm(direction_start)
                if length_start > 0:
                    direction_start = direction_start / length_start
                    # Point de départ du T (au bout de l'extension)
                    t_start = first_station.pos + direction_start * (extension_length / self.zoom)
                    t_end = first_station.pos + direction_start * ((extension_length - t_stem_length) / self.zoom)
                    
                    # Dessiner la tige du T
                    t_start_screen = self.world_to_screen(t_start[0], t_start[1])
                    t_end_screen = self.world_to_screen(t_end[0], t_end[1])
                    pygame.draw.line(self.screen, pulse_color_start, t_start_screen, t_end_screen, t_thickness)
                    
                    # Dessiner la barre du T
                    perp = np.array([-direction_start[1], direction_start[0]])
                    t_left = t_start + perp * (t_bar_width / (2 * self.zoom))
                    t_right = t_start - perp * (t_bar_width / (2 * self.zoom))
                    t_left_screen = self.world_to_screen(t_left[0], t_left[1])
                    t_right_screen = self.world_to_screen(t_right[0], t_right[1])
                    pygame.draw.line(self.screen, pulse_color_start, t_left_screen, t_right_screen, t_thickness)
                
                # Marqueur T à la fin (orange pulsant)
                last_station = self.game.stations[line.stations[-1]]
                before_last_station = self.game.stations[line.stations[-2]]
                direction_end = last_station.pos - before_last_station.pos
                length_end = np.linalg.norm(direction_end)
                if length_end > 0:
                    direction_end = direction_end / length_end
                    # Point de départ du T (au bout de l'extension)
                    t_start = last_station.pos + direction_end * (extension_length / self.zoom)
                    t_end = last_station.pos + direction_end * ((extension_length - t_stem_length) / self.zoom)
                    
                    # Dessiner la tige du T
                    t_start_screen = self.world_to_screen(t_start[0], t_start[1])
                    t_end_screen = self.world_to_screen(t_end[0], t_end[1])
                    pygame.draw.line(self.screen, pulse_color_end, t_start_screen, t_end_screen, t_thickness)
                    
                    # Dessiner la barre du T
                    perp = np.array([-direction_end[1], direction_end[0]])
                    t_left = t_start + perp * (t_bar_width / (2 * self.zoom))
                    t_right = t_start - perp * (t_bar_width / (2 * self.zoom))
                    t_left_screen = self.world_to_screen(t_left[0], t_left[1])
                    t_right_screen = self.world_to_screen(t_right[0], t_right[1])
                    pygame.draw.line(self.screen, pulse_color_end, t_left_screen, t_right_screen, t_thickness)
            
            # Si on est en mode boucle, surligner aussi la connexion de fin
            if line.is_loop:
                u, v = line.stations[-1], line.stations[0]
                station_u = self.game.stations[u]
                station_v = self.game.stations[v]
                pos_u = self.world_to_screen(station_u.pos[0], station_u.pos[1])
                pos_v = self.world_to_screen(station_v.pos[0], station_v.pos[1])
                width_highlight = max(4, int(8 * self.zoom))
                width_line = max(3, int(5 * self.zoom))
                pygame.draw.line(self.screen, (255, 200, 0), pos_u, pos_v, width_highlight)
                pygame.draw.line(self.screen, line.color, pos_u, pos_v, width_line)
            
            # Dessiner les nouvelles stations à ajouter
            if len(self.selected_stations) > 0:
                # Point de connexion selon le mode d'extension
                if self.insert_after_index is not None:
                    # Insertion au milieu : connecter après la station à l'index spécifié
                    connect_station = self.game.stations[line.stations[self.insert_after_index]]
                    first_new = self.selected_stations[0]
                    
                    # Marquer le point d'insertion avec un cercle vert
                    connect_pos = self.world_to_screen(connect_station.pos[0], connect_station.pos[1])
                    pygame.draw.circle(self.screen, (0, 255, 0), connect_pos, int(20 * self.zoom), 3)
                elif self.extend_at_start:
                    connect_station = self.game.stations[line.stations[0]]
                    first_new = self.selected_stations[0]
                    
                    # Marquer le début avec un cercle bleu
                    connect_pos = self.world_to_screen(connect_station.pos[0], connect_station.pos[1])
                    pygame.draw.circle(self.screen, (0, 150, 255), connect_pos, int(20 * self.zoom), 3)
                else:
                    connect_station = self.game.stations[line.stations[-1]]
                    first_new = self.selected_stations[0]
                    
                    # Marquer la fin avec un cercle orange
                    connect_pos = self.world_to_screen(connect_station.pos[0], connect_station.pos[1])
                    pygame.draw.circle(self.screen, (255, 150, 0), connect_pos, int(20 * self.zoom), 3)
                
                new_station = self.game.stations[first_new]
                new_pos = self.world_to_screen(new_station.pos[0], new_station.pos[1])
                width = max(2, int(3 * self.zoom))
                pygame.draw.line(self.screen, (150, 150, 150), connect_pos, new_pos, width)
                
                # Entre les nouvelles stations
                for i in range(len(self.selected_stations) - 1):
                    station_u = self.game.stations[self.selected_stations[i]]
                    station_v = self.game.stations[self.selected_stations[i+1]]
                    pos_u = self.world_to_screen(station_u.pos[0], station_u.pos[1])
                    pos_v = self.world_to_screen(station_v.pos[0], station_v.pos[1])
                    pygame.draw.line(self.screen, (150, 150, 150), pos_u, pos_v, width)
                
                # Ligne vers la souris
                last_station = self.game.stations[self.selected_stations[-1]]
                last_pos = self.world_to_screen(last_station.pos[0], last_station.pos[1])
                mouse_pos = pygame.mouse.get_pos()
                width_mouse = max(1, int(2 * self.zoom))
                pygame.draw.line(self.screen, (200, 200, 200), last_pos, mouse_pos, width_mouse)
    
    def _draw_remove_station_preview(self):
        """Dessine l'aperçu lors du retrait d'une station"""
        if self.selected_line_id is not None:
            line = self.game.lines[self.selected_line_id]
            # Surligner la ligne sélectionnée en rouge
            for i in range(len(line.stations) - 1):
                u, v = line.stations[i], line.stations[i+1]
                station_u = self.game.stations[u]
                station_v = self.game.stations[v]
                pos_u = self.world_to_screen(station_u.pos[0], station_u.pos[1])
                pos_v = self.world_to_screen(station_v.pos[0], station_v.pos[1])
                # Dessiner une ligne épaisse rouge pour surligner
                width_highlight = max(4, int(8 * self.zoom))
                width_line = max(3, int(5 * self.zoom))
                pygame.draw.line(self.screen, (255, 50, 50), pos_u, pos_v, width_highlight)
                pygame.draw.line(self.screen, line.color, pos_u, pos_v, width_line)
            
            # Si c'est une boucle, surligner aussi la connexion de fin
            if line.is_loop:
                u, v = line.stations[-1], line.stations[0]
                station_u = self.game.stations[u]
                station_v = self.game.stations[v]
                pos_u = self.world_to_screen(station_u.pos[0], station_u.pos[1])
                pos_v = self.world_to_screen(station_v.pos[0], station_v.pos[1])
                width_highlight = max(4, int(8 * self.zoom))
                width_line = max(3, int(5 * self.zoom))
                pygame.draw.line(self.screen, (255, 50, 50), pos_u, pos_v, width_highlight)
                pygame.draw.line(self.screen, line.color, pos_u, pos_v, width_line)
            
            # Dessiner un X sur chaque station de la ligne pour montrer qu'elles peuvent être retirées
            for station_id in line.stations:
                station = self.game.stations[station_id]
                x, y = self.world_to_screen(station.pos[0], station.pos[1])
                size = int(12 * self.zoom)
                # Dessiner un X rouge
                pygame.draw.line(self.screen, (255, 0, 0), (x - size, y - size), (x + size, y + size), 3)
                pygame.draw.line(self.screen, (255, 0, 0), (x - size, y + size), (x + size, y - size), 3)

    def _draw_station(self, station):
        x, y = self.world_to_screen(station.pos[0], station.pos[1])
        size = int(15 * self.zoom)
        color = COLORS['station']
        
        # Si la station est surchargée, la dessiner en rouge
        if station.is_overcrowded:
            color = COLORS['overcrowded']
        
        # Surligner si sélectionnée
        if station.id in self.selected_stations:
            pygame.draw.circle(self.screen, (255, 200, 0), (x, y), size + 5, 3)
        
        # Dessin de la forme selon le type
        if station.station_type == 0:  # Rond
            pygame.draw.circle(self.screen, color, (x, y), size, 2)
        elif station.station_type == 1:  # Triangle
            points = [
                (x, y - size),
                (x - size, y + size),
                (x + size, y + size)
            ]
            pygame.draw.polygon(self.screen, color, points, 2)
        elif station.station_type == 2:  # Carré
            pygame.draw.rect(self.screen, color, (x - size, y - size, size*2, size*2), 2)
        elif station.station_type == 3:  # Croix
            pygame.draw.line(self.screen, color, (x - size, y), (x + size, y), 2)
            pygame.draw.line(self.screen, color, (x, y - size), (x, y + size), 2)
        elif station.station_type == 4:  # Pentagone
            points = []
            for i in range(5):
                angle = i * 2 * math.pi / 5 - math.pi / 2
                px = x + size * math.cos(angle)
                py = y + size * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(self.screen, color, points, 2)
        elif station.station_type == 5:  # Étoile
            points = []
            for i in range(10):
                angle = i * math.pi / 5 - math.pi / 2
                r = size if i % 2 == 0 else size / 2
                px = x + r * math.cos(angle)
                py = y + r * math.sin(angle)
                points.append((px, py))
            pygame.draw.polygon(self.screen, color, points, 2)

        # Dessin des passagers en attente
        self._draw_passengers(station, x, y, size)
    
    def _draw_passengers(self, station, x, y, size):
        """Dessine les passagers en attente à une station"""
        width = 3
        p_color = (0, 0, 0)
        count = min(len(station.passengers), 12)  # Limiter l'affichage
        
        for i in range(count):
            px = x + size + 5 + (i % 3) * 8
            py = y - size + (i // 3) * 8
            
            passenger = station.passengers[i]
            self._draw_passenger_shape(passenger.destination_type, px, py, width, p_color)
        
        # Si plus de 12, afficher un nombre
        if len(station.passengers) > 12:
            overflow_text = f"+{len(station.passengers) - 12}"
            surf = self.font.render(overflow_text, True, p_color)
            self.screen.blit(surf, (x + size + 30, y + size + 5))
    
    def _draw_passenger_shape(self, shape_type, x, y, width, color):
        """Dessine la forme d'un passager"""
        if shape_type == 0:  # Rond
            pygame.draw.circle(self.screen, color, (int(x), int(y)), width)
        elif shape_type == 1:  # Triangle
            points = [(x, y - width), (x - width, y + width), (x + width, y + width)]
            pygame.draw.polygon(self.screen, color, points)
        elif shape_type == 2:  # Carré
            pygame.draw.rect(self.screen, color, (x - width, y - width, width*2, width*2))
        elif shape_type == 3:  # Croix
            pygame.draw.line(self.screen, color, (x - width, y), (x + width, y), 2)
            pygame.draw.line(self.screen, color, (x, y - width), (x, y + width), 2)
        elif shape_type == 4:  # Pentagone (simplifié)
            pygame.draw.circle(self.screen, color, (int(x), int(y)), width)
        elif shape_type == 5:  # Étoile (simplifié)
            pygame.draw.circle(self.screen, color, (int(x), int(y)), width)
    
    def _draw_train(self, train):
        """Dessine un train et ses passagers"""
        # Transformer la position du train en coordonnées écran
        screen_x, screen_y = self.world_to_screen(train.pos[0], train.pos[1])
        # Taille du train adaptée au zoom
        train_width = TRAIN_SIZE[0]*self.zoom
        train_height = TRAIN_SIZE[1]*self.zoom
    
        rect = pygame.Rect(0, 0, train_width, train_height)
        rect.center = (screen_x, screen_y)
        
        pygame.draw.rect(self.screen, train.color, rect, border_radius=3)
        pygame.draw.rect(self.screen, (0, 0, 0), rect, 1, border_radius=3)
        
        # Afficher les passagers à l'intérieur
        p_count = min(len(train.passengers), 5)
        for i in range(p_count):
            px = rect.x + 4 + (i % 3) * 5
            py = rect.y + 2 + (i // 3) * 5
            passenger = train.passengers[i]
            self._draw_passenger_shape(passenger.destination_type, px, py, 2, (255, 255, 255))
    
    def _draw_ui(self):
        """Dessine l'interface utilisateur"""
        # Barre du bas
        ui_rect = pygame.Rect(0, self.height - 70, self.width, 70)
        pygame.draw.rect(self.screen, COLORS['ui_bg'], ui_rect)
        pygame.draw.line(self.screen, COLORS['text'], (0, self.height - 70), (self.width, self.height - 70), 2)
        
        # Boutons
        for btn in self.buttons:
            btn.draw(self.screen, self.font)
        
        # Ressources disponibles
        # placer en haut à droite
        resources_x = self.width - 250
        resources_y = self.height - 600
        
        res_text = f"Lines: {self.game.available_lines}  Trains: {self.game.available_trains}  Tunnels: {self.game.available_tunnels}"
        res_surf = self.font.render(res_text, True, COLORS['text'])
        self.screen.blit(res_surf, (resources_x, resources_y))
        
        # Stats du haut
        state = self.game.get_state()
        info_lines = [
            f"Week {state['week']} | Score: {state['score']}",
            f"Waiting: {state['passengers_waiting']} | Delivered: {state['passengers_delivered']}",
        ]
        
        y_offset = 10
        for line in info_lines:
            surf = self.font.render(line, True, COLORS['text'])
            self.screen.blit(surf, (10, y_offset))
            y_offset += 20
        
        # Game Over
        if self.game.game_over:
            # Overlay semi-transparent
            overlay = pygame.Surface((self.width, self.height))
            overlay.set_alpha(180)
            overlay.fill((0, 0, 0))
            self.screen.blit(overlay, (0, 0))
            
            over_text = "GAME OVER"
            over_surf = self.big_font.render(over_text, True, (255, 50, 50))
            over_rect = over_surf.get_rect(center=(self.width//2, self.height//2 - 40))
            self.screen.blit(over_surf, over_rect)
            
            score_text = f"Final Score: {state['score']}"
            score_surf = self.font.render(score_text, True, (255, 255, 255))
            score_rect = score_surf.get_rect(center=(self.width//2, self.height//2 + 10))
            self.screen.blit(score_surf, score_rect)
            
            # Bouton Restart
            self.btn_restart.draw(self.screen, self.font)
    
    def _draw_help_text(self):
        """Affiche des messages d'aide selon le mode"""
        help_y = self.height - 90
        
        if self.mode == 'draw_line':
            help_text = f"Click stations ({len(self.selected_stations)} selected). ENTER=Line, L=Loop, ESC=Cancel"
            help_surf = self.font.render(help_text, True, (255, 100, 0))
            self.screen.blit(help_surf, (10, help_y))
            
        elif self.mode == 'extend_line':
            if self.selected_line_id is None:
                help_text = "Click on an END station of the line to extend. ESC to cancel."
            else:
                line = self.game.lines[self.selected_line_id]
                direction = "START" if self.extend_at_start else "END"
                help_text = f"Extending line {self.selected_line_id} at {direction}. Click new stations, ENTER to confirm, ESC to cancel."
            help_surf = self.font.render(help_text, True, (255, 100, 0))
            self.screen.blit(help_surf, (10, help_y))
            
        elif self.mode == 'add_train':
            help_text = "Click on a line to add a train. ESC to cancel."
            help_surf = self.font.render(help_text, True, (255, 100, 0))
            self.screen.blit(help_surf, (10, help_y))
        
        if self.paused:
            pause_surf = self.big_font.render("PAUSED", True, (100, 100, 255))
            pause_rect = pause_surf.get_rect(center=(self.width//2, 50))
            self.screen.blit(pause_surf, pause_rect)



    def close(self):
        pygame.quit()
