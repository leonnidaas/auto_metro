# 🚇 Mini Metro - Jeu Complet

Un clone du jeu Mini Metro avec système de maps, rivières et tunnels !

## 🎮 Comment Jouer

### Objectif
Créer un réseau de métro efficace pour transporter les passagers vers leur destination sans surcharger les stations.

### Contrôles

- **New Line** : Créer une nouvelle ligne de métro
  - Cliquez sur les stations dans l'ordre pour tracer le parcours
  - Appuyez sur **ENTER** pour créer une ligne normale
  - Appuyez sur **L** pour créer une ligne en boucle (min. 3 stations)
  - **ESC** pour annuler

- **Extend Line** : Étendre une ligne existante
  - Cliquez sur une station d'extrémité (début ou fin) de la ligne à étendre
  - Cliquez sur les nouvelles stations à ajouter
  - Appuyez sur **ENTER** pour confirmer
  - **ESC** pour annuler

- **Make Loop** : Convertir une ligne en boucle
  - Cliquez sur n'importe quelle station de la ligne
  - La ligne sera fermée en connectant ses deux extrémités

- **Add Train** : Ajouter un train à une ligne existante
  - Cliquez sur une station de la ligne choisie

- **Pause** : Mettre en pause / reprendre (ou touche **ESPACE**)

- **Speed** : Changer la vitesse de jeu (1x, 2x, 3x)

### Règles

1. **Passagers** : Chaque passager a une forme (symbole) et veut aller à la station correspondante
   - 🔴 Rond → Station ronde
   - 🔺 Triangle → Station triangle
   - 🔷 Carré → Station carrée
   - Etc.

2. **Transferts** : Les passagers peuvent descendre à une station intermédiaire pour changer de ligne
   - Ils prennent intelligemment la ligne qui les rapproche de leur destination
   - Priorité aux passagers dont la destination est sur la ligne

3. **Stations** : Ne peuvent contenir que **6 passagers maximum**
   - Si une station reste surchargée trop longtemps → **GAME OVER**

4. **Lignes** :
   - Peuvent être **étendues** en ajoutant des stations aux extrémités
   - Peuvent être **converties en boucles** pour plus d'efficacité
   - Les boucles sont plus efficaces (pas de demi-tour)

5. **Ressources** :
   - **Lignes** : 3 au départ, +1 toutes les 2 semaines
   - **Trains** : 4 au départ, +1 chaque semaine
   - **Tunnels** : 2 au départ (pour traverser les rivières)

6. **Rivières** : Les lignes qui traversent une rivière nécessitent un **tunnel**
   - Les tunnels sont représentés par des lignes pointillées

### Maps Disponibles

1. **Londres** 🇬🇧 - Rivière horizontale (Tamise)
2. **Paris** 🇫🇷 - Rivière verticale (Seine)
3. **New York** 🇺🇸 - Rivière diagonale (Hudson)
4. **Tokyo** 🇯🇵 - Pas de rivière

## 🚀 Installation

```bash
# Installer les dépendances
pip install -r requirements.txt

# Lancer le jeu
python main.py
```

## 📁 Structure du Projet

```
mini_metro_ai/
├── main.py                 # Point d'entrée du jeu
├── requirements.txt        # Dépendances
└── src/
    ├── game/
    │   ├── engine.py      # Moteur du jeu (logique)
    │   ├── renderer.py    # Affichage graphique
    │   └── graph_utils.py # Utilitaires pour les graphes
    ├── env/
    │   └── metro_env.py   # Environnement Gym (pour IA)
    └── agent/
        ├── model.py       # Modèle d'IA
        └── trainer.py     # Entraînement de l'IA
```

## 🎯 Stratégies de Jeu

### Pour Débutants

1. Commencez par connecter toutes les stations avec une seule ligne
2. Ajoutez des trains sur les segments les plus fréquentés
3. Surveillez les stations qui se remplissent rapidement
4. Étendez vos lignes progressivement vers les nouvelles stations

### Pour Experts

1. Créez des lignes spécialisées par type de passager
2. Utilisez des boucles pour une meilleure efficacité (pas de temps perdu en demi-tour)
3. Optimisez le nombre de trains par ligne
4. Planifiez l'usage des tunnels pour les futures extensions
5. Utilisez les transferts stratégiquement pour éviter les surcharges

## 🏆 Système de Score

- **+10 points** par passager livré à destination
- Le score augmente avec le nombre de passagers livrés
- Essayez de survivre le plus longtemps possible !

## 🔧 Fonctionnalités Avancées

- **Spawn dynamique de stations** : De nouvelles stations apparaissent régulièrement
- **Progression de difficulté** : Plus de types de stations au fil du temps
- **Système de ressources** : Gérez vos lignes, trains et tunnels
- **Maps variées** : Chaque carte offre un défi différent
- **Bouton Restart** : Relancez une partie après un game over

## 🎨 Graphismes

Le jeu utilise un style minimaliste inspiré du jeu original Mini Metro avec :
- Stations représentées par des formes géométriques
- Lignes de métro colorées
- Rivières avec effet d'eau
- Interface claire et intuitive

## 🤖 Mode IA (À venir)

Le projet inclut également un système d'apprentissage par renforcement pour entraîner une IA à jouer automatiquement.

---

**Bon jeu ! 🚇**
