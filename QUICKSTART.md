# 🚀 Guide de Démarrage Rapide - Mini Metro

## Première Partie (5 minutes)

### 1. Lancer le jeu
```bash
python main.py
```
Choisissez une carte (Tokyo recommandé pour débuter - pas de rivière)

### 2. Créer votre première ligne
1. Cliquez sur le bouton **"New Line"**
2. Cliquez sur 2-3 stations pour les relier
3. Appuyez sur **ENTER** pour valider
4. Un train sera automatiquement ajouté !

### 3. Observer le fonctionnement
- Les passagers apparaissent aux stations (petits symboles)
- Les trains les ramassent et les transportent
- Quand un passager arrive à sa destination (symbole correspondant), il disparaît

### 4. Éviter le Game Over
- Ne laissez pas une station avoir plus de 6 passagers trop longtemps
- La station devient ROUGE quand elle est surchargée
- Ajoutez des trains ou créez de nouvelles lignes pour désengorger

## Fonctionnalités Avancées

### Étendre une Ligne (après 1-2 semaines)
1. Cliquez sur **"Extend Line"**
2. Cliquez sur une station à l'**extrémité** de la ligne à étendre
3. Cliquez sur les nouvelles stations à ajouter
4. Appuyez sur **ENTER** pour valider

**Astuce** : Cliquez sur la première station pour étendre au début, ou sur la dernière pour étendre à la fin

### Créer une Boucle
**Option A - Lors de la création** :
1. Créez une ligne avec au moins 3 stations
2. Appuyez sur **L** au lieu de ENTER pour faire une boucle directement

**Option B - Convertir une ligne existante** :
1. Cliquez sur **"Make Loop"**
2. Cliquez sur n'importe quelle station de la ligne
3. Les deux extrémités seront connectées

**Avantages des boucles** :
- Les trains ne perdent pas de temps à faire demi-tour
- Meilleur débit de passagers
- Idéal pour les lignes très fréquentées

### Système de Transfert Intelligent
Les passagers sont intelligents ! Ils peuvent :
- Descendre à une station intermédiaire
- Attendre une autre ligne qui les rapproche de leur destination
- Changer de ligne une fois

**Exemple** :
```
Station A (Rond) -> Station B (Carré) -> Station C (Triangle)
                         |
                    Station D (Étoile)
```
Un passager "Étoile" à la station A peut :
1. Prendre la ligne jusqu'à B
2. Descendre à B
3. Prendre la ligne B-D pour arriver à destination

## Raccourcis Clavier

| Touche | Action |
|--------|--------|
| ESPACE | Pause / Resume |
| ENTER | Valider ligne / extension |
| L | Créer ligne en boucle (en mode New Line) |
| ESC | Annuler l'action en cours |

## Gestion des Ressources

### Lignes
- Départ : 3 lignes
- +1 toutes les 2 semaines
- Utilisez-les intelligemment !

### Trains
- Départ : 4 trains
- +1 chaque semaine
- Répartissez-les selon la fréquentation

### Tunnels
- Départ : 2 tunnels
- Nécessaires pour traverser les rivières
- Obtenez-en plus avec les récompenses hebdomadaires

## Conseils de Pro 🎓

1. **Ne connectez pas tout dès le début** : Créez des lignes spécialisées
2. **Les boucles sont vos amies** : Convertissez les lignes fréquentées en boucles
3. **Surveillez la couleur des stations** : Rouge = danger !
4. **Étendez plutôt que créer** : Économisez vos lignes disponibles
5. **Laissez les passagers changer** : Le système de transfert est intelligent

## Problèmes Courants

### "Je n'arrive pas à étendre ma ligne"
- Vérifiez que la ligne n'est pas déjà une boucle
- Cliquez bien sur une station d'**extrémité** (première ou dernière)

### "Je ne peux pas faire de boucle"
- Besoin d'au moins 3 stations sur la ligne
- Vérifiez que vous avez assez de tunnels si ça traverse une rivière

### "Les passagers ne montent pas dans le train"
- Les trains privilégient les passagers qui vont dans la bonne direction
- Les autres devront attendre ou changer de ligne

### "Ma station est surchargée"
- Ajoutez un train sur cette ligne
- Créez une nouvelle ligne pour décharger
- Étendez une ligne existante pour créer une alternative

## Objectifs Progressifs

1. **Semaine 1** : Survivre avec 3 lignes de base
2. **Semaine 2-3** : Commencer à étendre vos lignes
3. **Semaine 4-5** : Créer vos premières boucles
4. **Semaine 6+** : Optimiser avec des lignes spécialisées et transferts

Bon courage ! 🚇
