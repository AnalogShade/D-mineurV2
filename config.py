# config.py
"""
Configuration globale pour le Démineur Cyberpunk.
Définit les thèmes de couleurs (Cyberpunk, Désert, Forêt, Médiéval),
les difficultés de jeu et les constantes graphiques.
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

# Dictionnaires de référence importés par les autres modules.
# Leurs contenus sont modifiés dynamiquement par la fonction apply_theme().
COLORS = {}
NUMBER_COLORS = {}

# Banque de thèmes de couleurs immersifs
THEMES = {
    "CYBERPUNK": {
        "label": "Cyber",
        "COLORS": {
            # Arrière-plans
            "BG_DARK": (10, 11, 16),
            "BG_HUD": (15, 18, 28),
            "BG_FOOTER": (12, 13, 20),
            "GRID_BG": (8, 9, 13),
            
            # Cellules non révélées
            "CELL_UNREVEALED": (26, 31, 46),
            "CELL_UNREVEALED_HOVER": (38, 48, 71),
            "CELL_BORDER": (40, 48, 68),
            
            # Cellules révélées
            "CELL_REVEALED": (16, 19, 29),
            "CELL_REVEALED_BORDER": (20, 24, 38),
            
            # Néons et effets de bord
            "NEON_CYAN": (0, 240, 255),
            "NEON_PINK": (255, 0, 127),
            "NEON_GREEN": (57, 255, 20),
            "NEON_PURPLE": (189, 0, 255),
            
            # Éléments textuels et HUD
            "TEXT_MUTED": (90, 105, 120),
            "TEXT_LIGHT": (220, 230, 242),
            
            # Mines et Explosions
            "MINE_BG": (40, 10, 20),
            "MINE_CORE": (255, 50, 50),
            "MINE_GLOW": (255, 100, 0),
            
            # Composants HUD
            "DISPLAY_BG": (12, 14, 22),
            "DISPLAY_BORDER": (30, 36, 54),
            "SLIDER_BG": (25, 30, 45),
            "SLIDER_BORDER": (45, 55, 75),
            "PANEL_BG": (16, 18, 28),
            "PANEL_BORDER": (30, 36, 54),
        },
        "NUMBER_COLORS": {
            1: (0, 200, 255),    # Cyan
            2: (50, 255, 100),   # Vert
            3: (255, 70, 150),   # Rose magenta
            4: (170, 80, 255),   # Violet
            5: (255, 200, 0),    # Jaune
            6: (255, 120, 0),    # Orange
            7: (0, 255, 200),    # Turquoise
            8: (220, 220, 255),  # Blanc
        }
    },
    "DESERT": {
        "label": "Désert",
        "COLORS": {
            # Arrière-plans
            "BG_DARK": (26, 18, 12),
            "BG_HUD": (40, 28, 18),
            "BG_FOOTER": (32, 22, 14),
            "GRID_BG": (20, 13, 8),
            
            # Cellules non révélées
            "CELL_UNREVEALED": (185, 125, 75),
            "CELL_UNREVEALED_HOVER": (210, 150, 95),
            "CELL_BORDER": (110, 70, 40),
            
            # Cellules révélées
            "CELL_REVEALED": (50, 34, 20),
            "CELL_REVEALED_BORDER": (75, 50, 30),
            
            # Néons et effets de bord (Mappés sur l'esthétique Désert chaud / oasis)
            "NEON_CYAN": (255, 160, 0),     # Or étincelant (remplace Cyan)
            "NEON_PINK": (255, 70, 0),      # Rouge feu / Orange ardent (remplace Rose)
            "NEON_GREEN": (0, 200, 160),     # Turquoise Oasis (remplace Vert)
            "NEON_PURPLE": (195, 100, 35),   # Terre cuite satinée (remplace Violet)
            
            # Éléments textuels et HUD
            "TEXT_MUTED": (150, 120, 100),
            "TEXT_LIGHT": (255, 230, 210),
            
            # Mines et Explosions
            "MINE_BG": (55, 15, 10),
            "MINE_CORE": (255, 60, 0),
            "MINE_GLOW": (255, 175, 0),
            
            # Composants HUD
            "DISPLAY_BG": (26, 17, 10),
            "DISPLAY_BORDER": (85, 55, 35),
            "SLIDER_BG": (48, 30, 18),
            "SLIDER_BORDER": (95, 65, 45),
            "PANEL_BG": (40, 28, 18),
            "PANEL_BORDER": (110, 70, 40),
        },
        "NUMBER_COLORS": {
            1: (0, 190, 210),    # Turquoise Oasis
            2: (255, 170, 0),    # Or chaud
            3: (255, 90, 20),    # Orange argile
            4: (150, 180, 75),   # Vert cactus
            5: (200, 130, 50),   # Ambre
            6: (230, 70, 30),    # Rouge brasier
            7: (30, 220, 170),   # Source d'eau claire
            8: (245, 210, 170),  # Rose des sables
        }
    },
    "FOREST": {
        "label": "Forêt",
        "COLORS": {
            # Arrière-plans
            "BG_DARK": (8, 16, 11),
            "BG_HUD": (12, 26, 17),
            "BG_FOOTER": (10, 20, 13),
            "GRID_BG": (6, 11, 7),
            
            # Cellules non révélées
            "CELL_UNREVEALED": (40, 85, 58),
            "CELL_UNREVEALED_HOVER": (55, 115, 78),
            "CELL_BORDER": (28, 55, 38),
            
            # Cellules révélées
            "CELL_REVEALED": (12, 30, 20),
            "CELL_REVEALED_BORDER": (20, 44, 30),
            
            # Néons et effets de bord (Mappés sur l'esthétique Nature sauvage)
            "NEON_CYAN": (65, 210, 85),      # Vert Émeraude (remplace Cyan)
            "NEON_PINK": (255, 70, 70),      # Rouge Baie sauvage (remplace Rose)
            "NEON_GREEN": (120, 235, 75),    # Jeune Pousse (remplace Vert)
            "NEON_PURPLE": (0, 180, 245),    # Bleu Rivière / Ciel (remplace Violet)
            
            # Éléments textuels et HUD
            "TEXT_MUTED": (105, 135, 115),
            "TEXT_LIGHT": (220, 240, 225),
            
            # Mines et Explosions
            "MINE_BG": (40, 12, 12),
            "MINE_CORE": (255, 35, 35),
            "MINE_GLOW": (255, 140, 0),
            
            # Composants HUD
            "DISPLAY_BG": (10, 22, 14),
            "DISPLAY_BORDER": (32, 65, 46),
            "SLIDER_BG": (18, 42, 28),
            "SLIDER_BORDER": (45, 90, 62),
            "PANEL_BG": (12, 26, 17),
            "PANEL_BORDER": (40, 85, 58),
        },
        "NUMBER_COLORS": {
            1: (0, 170, 245),    # Rivière bleue
            2: (85, 200, 85),    # Feuillage vert
            3: (255, 180, 35),   # Or d'automne
            4: (225, 80, 80),    # Baie rouge
            5: (180, 110, 220),  # Fleur de forêt
            6: (220, 130, 35),   # Écorce orange
            7: (0, 220, 165),    # Fougère
            8: (200, 230, 200),  # Brume blanche
        }
    },
    "MEDIEVAL": {
        "label": "Médiéval",
        "COLORS": {
            # Arrière-plans
            "BG_DARK": (16, 16, 18),
            "BG_HUD": (26, 24, 26),
            "BG_FOOTER": (20, 18, 20),
            "GRID_BG": (11, 11, 12),
            
            # Cellules non révélées
            "CELL_UNREVEALED": (80, 85, 95),
            "CELL_UNREVEALED_HOVER": (100, 105, 118),
            "CELL_BORDER": (50, 50, 55),
            
            # Cellules révélées
            "CELL_REVEALED": (30, 30, 34),
            "CELL_REVEALED_BORDER": (42, 42, 47),
            
            # Néons et effets de bord (Mappés sur l'esthétique Royaume & Chevalerie)
            "NEON_CYAN": (215, 175, 65),     # Or Royal (remplace Cyan)
            "NEON_PINK": (180, 25, 40),      # Rouge Rubis / Bannière (remplace Rose)
            "NEON_GREEN": (35, 150, 85),     # Vert Écu / Guilde (remplace Vert)
            "NEON_PURPLE": (150, 155, 170),  # Acier poli (remplace Violet)
            
            # Éléments textuels et HUD
            "TEXT_MUTED": (125, 125, 135),
            "TEXT_LIGHT": (235, 235, 240),
            
            # Mines et Explosions (Mappés sur le feu grégeois / les torches)
            "MINE_BG": (42, 14, 14),
            "MINE_CORE": (255, 75, 0),       # Feu de torche
            "MINE_GLOW": (255, 170, 0),      # Braises
            
            # Composants HUD
            "DISPLAY_BG": (15, 15, 17),
            "DISPLAY_BORDER": (55, 55, 60),
            "SLIDER_BG": (32, 32, 35),
            "SLIDER_BORDER": (65, 65, 70),
            "PANEL_BG": (26, 24, 26),
            "PANEL_BORDER": (80, 85, 95),
        },
        "NUMBER_COLORS": {
            1: (75, 140, 245),   # Bleu acier
            2: (205, 165, 55),   # Or de couronne
            3: (190, 45, 45),    # Rouge blason
            4: (55, 160, 95),    # Vert forêt royale
            5: (170, 95, 210),   # Violet impérial
            6: (230, 110, 18),   # Flamme de torche
            7: (140, 150, 170),  # Cotte de mailles argentée
            8: (235, 235, 225),  # Parchemin blanc
        }
    }
}

# Ordre d'enchaînement des thèmes lors de la progression
THEME_ORDER = ["CYBERPUNK", "DESERT", "FOREST", "MEDIEVAL"]

def apply_theme(theme_name):
    """
    Met à jour dynamiquement les dictionnaires COLORS et NUMBER_COLORS en mémoire.
    Cela permet à tous les modules qui ont importé ces dictionnaires d'obtenir
    instantanément les nouvelles teintes sans rechargement.
    """
    theme = THEMES.get(theme_name.upper(), THEMES["CYBERPUNK"])
    
    # Remplacement en place pour conserver les mêmes références d'objets en mémoire
    COLORS.clear()
    COLORS.update(theme["COLORS"])
    
    NUMBER_COLORS.clear()
    NUMBER_COLORS.update(theme["NUMBER_COLORS"])

# Initialisation par défaut au démarrage
apply_theme("CYBERPUNK")

# Constantes des polices système
FONT_NAME = "Segoe UI"
FONT_FALLBACK = "Arial"
