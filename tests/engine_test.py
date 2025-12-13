from engine import MetroGame

game = MetroGame()
# On relie la station 0 et 1 (Rond et Triangle)
game.add_line([0, 1]) 

print("Début de la simulation...")
for i in range(500):
    game.update()
    if i % 100 == 0:
        state = game.get_state()
        print(f"Tick {i}: Passagers en attente = {state['passengers_waiting']}")
        # On regarde où est le train
        print(f"   Train pos: {game.trains[0].pos}")

print(f"Game Over? {game.game_over}")