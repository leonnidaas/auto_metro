# test_line.py
import pytest
from src.game.line import Line 

def test_line_creation():
    """Vérifie qu'une ligne se crée vide"""
    line = Line(id=1, color=(255, 0, 0), stations=[])
    assert line.id == 1
    assert len(line.stations) == 0
    assert line.is_loop is False

    line2 = Line(id=2, color=(0, 255, 0), stations=[10, 20, 30])
    line2.add_station(10,2) == False # essayer d'ajouter une station déjà présente


def test_add_station():
    """Vérifie l'ajout de stations"""
    line = Line(id=1, color=(255, 0, 0), stations=[])
    line.add_station(101, 0)
    line.add_station(102, 1)
    
    assert line.stations == [101, 102]
    assert len(line.stations) == 2

def test_loop_detection():
    """Vérifie que la propriété is_loop fonctionne dynamiquement"""
    line = Line(id=1, color=(255, 0, 0), stations=[])
    
    # Création d'un chemin A -> B -> C
    line.stations = [10, 20, 30] 
    assert line.is_loop is False
    
    # On ferme la boucle : A -> B -> C -> A
    line.add_station(10, 3)
    assert line.stations[-1] == 10
    assert line.is_loop is True

def test_line_loop_creation():
    """Vérifie que la propriété is_loop fonctionne dynamiquement"""
    line = Line(id=1, color=(255, 0, 0), stations=[10, 20, 30,10])
    assert line.is_loop is True

def test_prevent_immediate_duplicate():
    """Vérifie qu'on ne peut pas ajouter la même station deux fois de suite"""
    line = Line(id=1, color=(255, 0, 0), stations=[])
    line.add_station(50, 0)
    result = line.add_station(50, 1) # On essaie d'ajouter 50 juste après 50
    
    assert result is False  # La méthode doit renvoyer False
    assert len(line.stations) == 1 # La longueur ne doit pas avoir changé