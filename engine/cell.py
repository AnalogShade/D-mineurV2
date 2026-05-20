# engine/cell.py
"""
Représente une cellule individuelle sur le plateau de jeu.
Stocke les états logiques (mine, révélée, drapeau) et les variables d'animation.
"""

class Cell:
    def __init__(self, col, row):
        self.col = col
        self.row = row
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.adjacent_mines = 0
        
        # Variables d'animation pour les effets visuels de transition
        self.reveal_progress = 0.0  # De 0.0 (non révélée) à 1.0 (complètement révélée)
        self.hover_progress = 0.0   # Pour animer les fondus de surbrillance
        self.pulse_time = 0.0       # Pour faire pulser les mines ou drapeaux si besoin
        
    def reset(self):
        """Réinitialise la cellule à son état initial sans modifier sa position."""
        self.is_mine = False
        self.is_revealed = False
        self.is_flagged = False
        self.adjacent_mines = 0
        self.reveal_progress = 0.0
        self.hover_progress = 0.0
        self.pulse_time = 0.0

    def update_animations(self, dt):
        """
        Met à jour les animations de la cellule.
        dt: Temps écoulé en secondes (delta time).
        """
        # Animation de révélation (transition d'échelle/couleur)
        if self.is_revealed and self.reveal_progress < 1.0:
            self.reveal_progress = min(1.0, self.reveal_progress + dt * 6.0) # Vitesse réglable
        elif not self.is_revealed and self.reveal_progress > 0.0:
            self.reveal_progress = max(0.0, self.reveal_progress - dt * 6.0)

        # Pulse pour les éléments actifs
        self.pulse_time += dt
