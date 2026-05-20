# config.py
"""
Configuration globale pour le Démineur Cyberpunk.
Définit les thèmes de couleurs néon, les difficultés de jeu et les constantes graphiques.
"""

# Dimensions des cellules (en pixels)
CELL_SIZE = 36
CELL_PADDING = 3

# Hauteur réservée au bandeau supérieur (HUD : timer, mines, restart, etc.)
HUD_HEIGHT = 100

# Hauteur réservée au bandeau inférieur (Pied de page : slider volume, status, etc.)
FOOTER_HEIGHT = 40

# Paramètres des niveaux de difficulté : (colonnes, lignes, mines)
DIFFICULTIES = {
    "BEGINNER": {
        "cols": 9,
        "rows": 9,
        "mines": 10,
        "label": "Débutant"
    },
    "INTERMEDIATE": {
        "cols": 16,
        "rows": 16,
        "mines": 40,
        "label": "Intermédiaire"
    },
    "EXPERT": {
        "cols": 30,
        "rows": 16,
        "mines": 99,
        "label": "Expert"
    }
}

# Thème de couleurs "Neon Cyberpunk"
COLORS = {
    # Arrière-plans
    "BG_DARK": (10, 11, 16),        # Fond principal ultra-sombre (Deep Space)
    "BG_HUD": (15, 18, 28),         # Fond du panneau HUD supérieur
    "GRID_BG": (8, 9, 13),          # Fond de la grille (sous les cellules)
    
    # Cellules non révélées
    "CELL_UNREVEALED": (26, 31, 46),       # Bleu-gris métallique sombre
    "CELL_UNREVEALED_HOVER": (38, 48, 71), # Surbrillance douce au hover
    "CELL_BORDER": (40, 48, 68),           # Bordure fine de cellule
    
    # Cellules révélées
    "CELL_REVEALED": (16, 19, 29),  # Fond d'une cellule révélée
    
    # Néons et effets de bord
    "NEON_CYAN": (0, 240, 255),     # Cyan néon (Glow principal)
    "NEON_PINK": (255, 0, 127),     # Rose néon (Drapeaux, alertes)
    "NEON_GREEN": (57, 255, 20),    # Vert néon (Victoire, succès)
    "NEON_PURPLE": (189, 0, 255),   # Violet néon (Infos secondaires)
    
    # Éléments textuels et HUD
    "TEXT_MUTED": (90, 105, 120),   # Texte secondaire grisé
    "TEXT_LIGHT": (220, 230, 242),  # Texte principal blanc-bleuté
    
    # Mines et Explosions
    "MINE_BG": (40, 10, 20),        # Fond de cellule minée révélée
    "MINE_CORE": (255, 50, 50),     # Noyau de la mine rouge vif
    "MINE_GLOW": (255, 100, 0),     # Halo orange/rouge d'explosion
}

# Couleurs spécifiques pour les chiffres de 1 à 8 (effets néon distincts)
NUMBER_COLORS = {
    1: (0, 200, 255),    # Cyan
    2: (50, 255, 100),   # Vert émeraude
    3: (255, 70, 150),   # Magenta rose
    4: (170, 80, 255),   # Violet
    5: (255, 200, 0),    # Jaune d'or
    6: (255, 120, 0),    # Orange électrique
    7: (0, 255, 200),    # Turquoise néon
    8: (220, 220, 255),  # Blanc glacé
}

# Constantes des polices système (fallback sur sans-serif si non trouvé)
FONT_NAME = "Segoe UI"
FONT_FALLBACK = "Arial"
