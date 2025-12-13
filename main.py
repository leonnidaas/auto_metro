import time
from src.game.metro_game import MetroGame, MAPS
from src.game.renderer import MetroRenderer

def print_instructions():
    """Affiche les instructions du jeu"""
    print("=" * 70)
    print("🚇 MINI METRO - Jeu Complet")
    print("=" * 70)
    print("""
Contrôles:
  - New Line : Créer une nouvelle ligne de métro
                → Cliquez sur les stations pour tracer le parcours
                → Appuyez sur ENTER pour confirmer
                → ESC pour annuler
  
  - Add Train : Ajouter un train à une ligne existante
                → Cliquez sur une station de la ligne
  
  - Pause : Mettre en pause / reprendre (ou touche ESPACE)
  
  - Speed : Changer la vitesse de jeu (1x, 2x, 3x)

Objectif:
  - Connecter les stations avec des lignes de métro
  - Transporter les passagers vers leur destination (symboles)
  - Ne pas laisser les stations se surcharger (max 6 passagers)
  - Les lignes qui traversent la rivière nécessitent des TUNNELS
  - Survivre le plus longtemps possible et faire le meilleur score!

Ressources:
  - Lignes : 3 au départ, +1 toutes les 2 semaines
  - Trains : 4 au départ, +1 chaque semaine
  - Tunnels : 2 au départ (pour traverser la rivière)
""")
    print("=" * 70)

def select_map():
    """Permet de choisir la map"""
    print("\nChoisissez une map:")
    maps_list = list(MAPS.keys())
    for i, map_name in enumerate(maps_list, 1):
        print(f"  {i}. {MAPS[map_name]['name']}")
    
    while True:
        try:
            choice = input("\nVotre choix (1-4) ou ENTER pour London: ").strip()
            if not choice:
                return 'london'
            choice = int(choice)
            if 1 <= choice <= len(maps_list):
                return maps_list[choice - 1]
            else:
                print("Choix invalide. Réessayez.")
        except ValueError:
            print("Entrez un nombre entre 1 et 4.")

def main():
    print_instructions()
    
    # Choix de la map
    map_name = select_map()
    print(f"\n✅ Map sélectionnée: {MAPS[map_name]['name']}")
    print("Initialisation...\n")
    
    # 1. Initialisation du Jeu
    game = MetroGame(map_name=map_name)
    
    # 2. Initialisation de l'affichage
    renderer = MetroRenderer(game)
    
    running = True
    print("🚀 Jeu lancé! Créez votre première ligne pour commencer.")
    print("   Fermez la fenêtre pour quitter.\n")

    # Boucle principale du jeu
    while running:
        # A. Gestion des événements (clavier, souris, fenêtre)
        running = renderer.process_events()
        
        # B. Mise à jour logique (seulement si non pausé et non game over)
        if not game.game_over and not renderer.paused:
            for _ in range(renderer.speed_multiplier):
                game.update()
        
        # C. Mise à jour graphique (Vue)
        renderer.draw()

    # Nettoyage
    renderer.close()
    print("\n" + "=" * 70)
    print("👋 Merci d'avoir joué à Mini Metro!")
    print(f"Score final: {game.score} | Passagers livrés: {game.total_passengers_delivered}")
    print(f"Semaines survécues: {game.week_number}")
    print("=" * 70)

if __name__ == "__main__":
    main()