# ui/renderer.py
"""
Moteur de rendu graphique de Démineur Cyberpunk.
Gère l'affichage complet de la grille, des animations de cellules, du HUD,
des effets néons et de la surimpression translucide (overlay) de fin de partie.
"""

import pygame
import math
from config import COLORS, NUMBER_COLORS, CELL_SIZE, CELL_PADDING, HUD_HEIGHT, FOOTER_HEIGHT, FONT_NAME

class GameRenderer:
    def __init__(self, board, particles):
        self.board = board
        self.particles = particles
        
        # Charger les polices systèmes
        self.font_cell = self.load_font(20, bold=True)
        self.font_title = self.load_font(18, bold=True)
        self.font_overlay = self.load_font(32, bold=True)
        self.font_sub_overlay = self.load_font(14, bold=False)
        self.font_hud_info = self.load_font(12, bold=True)
        
        # Positionnement de la grille
        self.grid_offset_x = 10
        self.grid_offset_y = HUD_HEIGHT + 10

    def load_font(self, size, bold=False):
        try:
            return pygame.font.SysFont(FONT_NAME, size, bold=bold)
        except:
            return pygame.font.Font(None, size)

    def get_grid_dimensions(self):
        """Calcule les dimensions totales requises pour la grille."""
        w = self.board.cols * (CELL_SIZE + CELL_PADDING) + CELL_PADDING
        h = self.board.rows * (CELL_SIZE + CELL_PADDING) + CELL_PADDING
        return w, h

    def draw_grid_background(self, surface):
        """Dessine le réceptacle sombre de la grille et ses bordures néons."""
        w, h = self.get_grid_dimensions()
        rect = pygame.Rect(self.grid_offset_x - 4, self.grid_offset_y - 4, w + 8, h + 8)
        
        # Fond de la grille
        pygame.draw.rect(surface, COLORS["GRID_BG"], rect, border_radius=8)
        
        # Bordure néon cyan
        pygame.draw.rect(surface, COLORS["NEON_CYAN"], rect, width=2, border_radius=8)
        
        # Petites cornières cyberpunk décoratives
        for offset in [0, 4]:
            # Coin haut-gauche
            pygame.draw.line(surface, COLORS["NEON_CYAN"], (rect.left - offset, rect.top), (rect.left - offset + 12, rect.top), 1)
            pygame.draw.line(surface, COLORS["NEON_CYAN"], (rect.left, rect.top - offset), (rect.left, rect.top - offset + 12), 1)
            # Coin haut-droite
            pygame.draw.line(surface, COLORS["NEON_CYAN"], (rect.right + offset, rect.top), (rect.right + offset - 12, rect.top), 1)
            # Coin bas-gauche
            pygame.draw.line(surface, COLORS["NEON_CYAN"], (rect.left - offset, rect.bottom), (rect.left - offset + 12, rect.bottom), 1)
            # Coin bas-droite
            pygame.draw.line(surface, COLORS["NEON_CYAN"], (rect.right + offset, rect.bottom), (rect.right + offset - 12, rect.bottom), 1)

    def get_cell_rect(self, col, row):
        """Renvoie le Rect écran pour une cellule donnée."""
        x = self.grid_offset_x + CELL_PADDING + col * (CELL_SIZE + CELL_PADDING)
        y = self.grid_offset_y + CELL_PADDING + row * (CELL_SIZE + CELL_PADDING)
        return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)

    def draw_cells(self, surface):
        """Dessine toutes les cellules avec des micro-animations de transition."""
        for c in range(self.board.cols):
            for r in range(self.board.rows):
                cell = self.board.grid[c][r]
                rect = self.get_cell_rect(c, r)
                
                # 1. Rendu du fond de la cellule (Révélée vs Cachée)
                if not cell.is_revealed:
                    # Couleur du fond avec interpolation de hover
                    base_color = COLORS["CELL_UNREVEALED"]
                    hover_color = COLORS["CELL_UNREVEALED_HOVER"]
                    col_r = int(base_color[0] + (hover_color[0] - base_color[0]) * cell.hover_progress)
                    col_g = int(base_color[1] + (hover_color[1] - base_color[1]) * cell.hover_progress)
                    col_b = int(base_color[2] + (hover_color[2] - base_color[2]) * cell.hover_progress)
                    
                    pygame.draw.rect(surface, (col_r, col_g, col_b), rect, border_radius=4)
                    
                    # Bordure fine légèrement lumineuse
                    pygame.draw.rect(surface, COLORS["CELL_BORDER"], rect, width=1, border_radius=4)
                    
                    # Si survolé, petit effet de glow néon cyan
                    if cell.hover_progress > 0:
                        glow_surf = pygame.Surface((rect.width + 6, rect.height + 6), pygame.SRCALPHA)
                        glow_alpha = int(45 * cell.hover_progress)
                        pygame.draw.rect(glow_surf, (COLORS["NEON_CYAN"][0], COLORS["NEON_CYAN"][1], COLORS["NEON_CYAN"][2], glow_alpha), (3, 3, rect.width, rect.height), width=2, border_radius=5)
                        surface.blit(glow_surf, (rect.x - 3, rect.y - 3), special_flags=pygame.BLEND_RGBA_ADD)

                    # Dessiner le drapeau (Flag) si présent
                    if cell.is_flagged:
                        self.draw_flag_icon(surface, rect, cell.pulse_time)
                else:
                    # Animation de transition de révélation (agrandissement intérieur)
                    if cell.reveal_progress < 1.0:
                        # Dessiner l'ancien état en arrière-plan
                        pygame.draw.rect(surface, COLORS["CELL_UNREVEALED"], rect, border_radius=4)
                        
                        # Dessiner l'état révélé comme un carré qui grandit au centre
                        w = int(rect.width * cell.reveal_progress)
                        h = int(rect.height * cell.reveal_progress)
                        scaled_rect = pygame.Rect(0, 0, w, h)
                        scaled_rect.center = rect.center
                        pygame.draw.rect(surface, COLORS["CELL_REVEALED"], scaled_rect, border_radius=4)
                        
                        # Contour de chargement néon
                        pygame.draw.rect(surface, COLORS["NEON_CYAN"], scaled_rect, width=1, border_radius=4)
                    else:
                        # Cellule complètement révélée
                        pygame.draw.rect(surface, COLORS["CELL_REVEALED"], rect, border_radius=4)
                        pygame.draw.rect(surface, COLORS.get("CELL_REVEALED_BORDER", (20, 24, 38)), rect, width=1, border_radius=4)
                    
                    # 2. Dessiner le contenu (chiffres ou mine)
                    # Seulement si l'animation a commencé pour éviter les pop instantanés
                    if cell.reveal_progress > 0.3:
                        if cell.is_mine:
                            self.draw_mine_icon(surface, rect, cell.pulse_time)
                        elif cell.adjacent_mines > 0:
                            self.draw_number(surface, rect, cell.adjacent_mines, cell.reveal_progress)

    def draw_flag_icon(self, surface, rect, pulse_time):
        """Dessine un drapeau moderne façon holographe néon rose."""
        # Calculer une légère pulsation pour rendre le drapeau vivant
        pulse = math.sin(pulse_time * 8.0) * 0.15 + 0.85
        color = COLORS["NEON_PINK"]
        
        # Dessiner le socle triangulaire
        pad = 8
        socle_points = [
            (rect.left + pad, rect.bottom - pad),
            (rect.right - pad, rect.bottom - pad),
            (rect.centerx, rect.bottom - pad - 4)
        ]
        pygame.draw.polygon(surface, (int(color[0]*0.5), int(color[1]*0.5), int(color[2]*0.5)), socle_points)
        
        # Mât
        mât_haut = rect.top + pad - 2
        mât_bas = rect.bottom - pad - 2
        pygame.draw.line(surface, color, (rect.centerx, mât_bas), (rect.centerx, mât_haut), 2)
        
        # Drapeau triangulaire (droite)
        triangle_points = [
            (rect.centerx, mât_haut),
            (rect.centerx + 8, mât_haut + 4),
            (rect.centerx, mât_haut + 8)
        ]
        
        # Intensité dynamique
        alpha = int(180 * pulse)
        flag_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        # Ajustement des coordonnées pour le flag_surf
        local_pts = [(p[0] - rect.x, p[1] - rect.y) for p in triangle_points]
        pygame.draw.polygon(flag_surf, (color[0], color[1], color[2], alpha), local_pts)
        surface.blit(flag_surf, (rect.x, rect.y))
        
        # Lueur au sommet
        pygame.draw.circle(surface, (255, 255, 255), (rect.centerx, mât_haut), 2)

    def draw_mine_icon(self, surface, rect, pulse_time):
        """Dessine une mine néon rouge dynamique avec une lueur."""
        # Fond d'alerte rouge doux
        pygame.draw.rect(surface, COLORS["MINE_BG"], rect, border_radius=4)
        
        center = rect.center
        r_core = 6
        color_core = COLORS["MINE_CORE"]
        color_glow = COLORS["MINE_GLOW"]
        
        # Lueur pulsée de l'explosion / mine
        pulse = math.sin(pulse_time * 12.0) * 0.2 + 0.8
        glow_size = int(12 * pulse)
        
        # Halo de fond
        glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, (color_glow[0], color_glow[1], color_glow[2], 60), (glow_size, glow_size), glow_size)
        surface.blit(glow_surf, (center[0] - glow_size, center[1] - glow_size), special_flags=pygame.BLEND_RGBA_ADD)
        
        # Dessiner les pics de la mine
        for i in range(8):
            angle = i * (math.pi / 4)
            px = center[0] + math.cos(angle) * 11
            py = center[1] + math.sin(angle) * 11
            pygame.draw.line(surface, color_core, center, (px, py), 2)
            
        # Noyau blanc/rouge brillant
        pygame.draw.circle(surface, color_core, center, r_core)
        pygame.draw.circle(surface, (255, 200, 200), center, r_core - 3)

    def draw_number(self, surface, rect, num, progress):
        """Affiche le chiffre néon avec un effet de relief/glow."""
        color = NUMBER_COLORS.get(num, (255, 255, 255))
        
        # Rendre le texte
        num_str = str(num)
        
        # Effet d'apparition par zoom
        size = int(20 * progress)
        if size < 8:
            return
            
        font = self.load_font(size, bold=True)
        
        # 1. Glow de fond (décalé pour simuler l'ombre)
        glow_surf = font.render(num_str, True, color)
        glow_rect = glow_surf.get_rect(center=(rect.centerx, rect.centery + 1))
        
        # Lueur diffuse
        g_surface = pygame.Surface(glow_surf.get_size(), pygame.SRCALPHA)
        g_surface.blit(glow_surf, (0, 0))
        surface.blit(g_surface, glow_rect)
        
        # 2. Noyau brillant
        light_color = (
            min(255, color[0] + 160),
            min(255, color[1] + 160),
            min(255, color[2] + 160)
        )
        light_surf = font.render(num_str, True, light_color)
        light_rect = light_surf.get_rect(center=rect.center)
        surface.blit(light_surf, light_rect)

    def draw_hud_header(self, surface, current_difficulty, current_level=1, current_theme_name="CYBERPUNK"):
        """Dessine le panneau HUD supérieur avec titre adaptatif et niveau."""
        hud_rect = pygame.Rect(0, 0, surface.get_width(), HUD_HEIGHT)
        pygame.draw.rect(surface, COLORS["BG_HUD"], hud_rect)
        
        # Ligne de séparation néon
        pygame.draw.line(surface, COLORS["NEON_CYAN"], (0, HUD_HEIGHT), (surface.get_width(), HUD_HEIGHT), 2)
        
        # Titre thématique dynamique à gauche (ex: CYBER // DEMINEUR, FOREST // DEMINEUR)
        from config import THEMES
        theme_label = THEMES.get(current_theme_name, {}).get("label", "CYBER").upper()
        title_surf = self.font_title.render(f"{theme_label} // DEMINEUR", True, COLORS["NEON_CYAN"])
        surface.blit(title_surf, (15, 12))
        
        # Sous-titre adaptatif montrant la difficulté et le niveau de progression
        sub_title = self.font_hud_info.render(f"DETECTOR_MODE: ACTIVE // {current_difficulty} // LVL {current_level}", True, COLORS["TEXT_MUTED"])
        surface.blit(sub_title, (15, 34))

    def draw_footer(self, surface):
        """Dessine la zone de pied de page (footer) pour le contrôle du volume."""
        w, h = self.get_grid_dimensions()
        footer_y = self.grid_offset_y + h + 10
        
        # Dessiner une fine ligne de séparation cyberpunk au-dessus du footer
        pygame.draw.line(surface, COLORS["CELL_BORDER"], (0, footer_y), (surface.get_width(), footer_y), 1)
        
        # Arrière-plan du footer (légèrement plus sombre)
        footer_rect = pygame.Rect(0, footer_y + 1, surface.get_width(), FOOTER_HEIGHT - 1)
        pygame.draw.rect(surface, COLORS.get("BG_FOOTER", (12, 13, 20)), footer_rect)
        
        # Texte d'état décoratif cyberpunk à gauche
        status_text = self.font_hud_info.render("AUDIO_SYNTH // SYSTEM_READY", True, COLORS["TEXT_MUTED"])
        surface.blit(status_text, (20, footer_y + (FOOTER_HEIGHT - status_text.get_height()) // 2))

    def draw_end_game_overlay(self, surface):
        """Dessine une superposition translucide moderne lors de la victoire ou défaite."""
        if not self.board.game_over and not self.board.victory:
            return

        w, h = surface.get_size()
        
        # Créer une surface translucide noire pour assombrir l'arrière-plan
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((5, 6, 10, 195)) # Noir très opaque pour focus l'attention
        surface.blit(overlay, (0, 0))
        
        # Déterminer les infos selon l'état
        if self.board.victory:
            msg = "MISSION REUSSIE"
            desc = "Toutes les menaces ont ete neutralisees."
            neon_color = COLORS["NEON_GREEN"]
        else:
            msg = "SYSTEME COMPROMIS"
            desc = "Detonation de mine detectee. Echec critique."
            neon_color = COLORS["NEON_PINK"]
            
        # Dessiner le panneau central
        panel_w = min(400, w - 40)
        panel_h = 160
        panel_rect = pygame.Rect((w - panel_w) // 2, (h - panel_h) // 2 - 20, panel_w, panel_h)
        
        # Fond du panneau
        pygame.draw.rect(surface, COLORS.get("PANEL_BG", (16, 18, 28)), panel_rect, border_radius=10)
        pygame.draw.rect(surface, neon_color, panel_rect, width=2, border_radius=10)
        
        # Double bordure décorative
        inner_rect = panel_rect.inflate(-8, -8)
        pygame.draw.rect(surface, COLORS.get("PANEL_BORDER", (30, 36, 54)), inner_rect, width=1, border_radius=8)

        # Message principal (Glow effect)
        msg_glow = self.font_overlay.render(msg, True, neon_color)
        msg_glow_rect = msg_glow.get_rect(center=(panel_rect.centerx, panel_rect.y + 45))
        surface.blit(msg_glow, msg_glow_rect)
        
        # Noyau blanc pour le message
        msg_white = self.font_overlay.render(msg, True, (255, 255, 255))
        msg_white_rect = msg_white.get_rect(center=(panel_rect.centerx, panel_rect.y + 45))
        # Décalage de 1 pixel vers le haut pour accentuer la brillance
        surface.blit(msg_white, msg_white_rect)
        
        # Description secondaire
        desc_surf = self.font_sub_overlay.render(desc, True, COLORS["TEXT_LIGHT"])
        desc_rect = desc_surf.get_rect(center=(panel_rect.centerx, panel_rect.y + 90))
        surface.blit(desc_surf, desc_rect)
        
        # Indication pour rejouer
        action_surf = self.font_sub_overlay.render("Appuyez sur ESPACE ou cliquez sur RESTART pour rejouer", True, COLORS["TEXT_MUTED"])
        action_rect = action_surf.get_rect(center=(panel_rect.centerx, panel_rect.y + 125))
        surface.blit(action_surf, action_rect)
