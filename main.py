import time
from src.game.engine import MetroGame
from src.game.renderer import MetroRenderer

def main():
    # 1. Initialisation du Jeu
    game = MetroGame()
    
    # SETUP DE TEST : On crée manuellement une ligne pour voir si ça bouge
    # (Station 0 -> Station 1 -> Station 2)
    # Dans le futur, c'est l'IA qui fera ces appels !
    game.add_line([0, 1, 2])
    
    # 2. Initialisation de l'affichage
    renderer = MetroRenderer(game)
    
    running = True
    print("🚇 Simulation lancée. Fermez la fenêtre pour quitter.")

    while running:
        # A. Gestion des événements clavier/souris
        running = renderer.process_events()
        
        if not game.game_over:
            # B. Mise à jour logique (Moteur)
            game.update()
        
        # C. Mise à jour graphique (Vue)
        renderer.draw()

    renderer.close()

if __name__ == "__main__":
    main()