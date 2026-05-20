# ui/components.py
"""
Composants graphiques réutilisables pour le Démineur Cyberpunk.
Gère les boutons néon interactifs et les affichages numériques.
"""

import pygame
import math
from config import COLORS, FONT_NAME, FONT_FALLBACK

class CyberButton:
    def __init__(self, x, y, width, height, text, base_color, hover_color, action_callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.base_color = base_color
        self.hover_color = hover_color
        self.action_callback = action_callback
        self.is_hovered = False
        
        # Animations
        self.glow_progress = 0.0
        self.font = self.load_font(14, bold=True)

    def load_font(self, size, bold=False):
        try:
            return pygame.font.SysFont(FONT_NAME, size, bold=bold)
        except:
            return pygame.font.Font(None, size)

    def handle_event(self, event):
        """Détecte le clic de souris et déclenche l'action."""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                if self.action_callback:
                    return self.action_callback()
        return None

    def update(self, dt):
        """Met à jour les animations du bouton (effet de glow fluide)."""
        if self.is_hovered:
            self.glow_progress = min(1.0, self.glow_progress + dt * 8.0)
        else:
            self.glow_progress = max(0.0, self.glow_progress - dt * 8.0)

    def draw(self, surface):
        """Dessine un bouton moderne avec une bordure néon et un effet de glow."""
        # Calcul de la couleur courante en interpolant
        r = int(self.base_color[0] + (self.hover_color[0] - self.base_color[0]) * self.glow_progress)
        g = int(self.base_color[1] + (self.hover_color[1] - self.base_color[1]) * self.glow_progress)
        b = int(self.base_color[2] + (self.hover_color[2] - self.base_color[2]) * self.glow_progress)
        current_color = (r, g, b)
        
        # Fond semi-transparent
        alpha = int(25 + 35 * self.glow_progress)
        btn_bg = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(btn_bg, (r, g, b, alpha), (0, 0, self.rect.width, self.rect.height), border_radius=4)
        surface.blit(btn_bg, (self.rect.x, self.rect.y))
        
        # Bordure fine
        pygame.draw.rect(surface, current_color, self.rect, width=1, border_radius=4)
        
        # Halo néon (si hovered)
        if self.glow_progress > 0.05:
            glow_surf = pygame.Surface((self.rect.width + 12, self.rect.height + 12), pygame.SRCALPHA)
            glow_alpha = int(40 * self.glow_progress)
            pygame.draw.rect(glow_surf, (r, g, b, glow_alpha), (6, 6, self.rect.width, self.rect.height), width=3, border_radius=6)
            pygame.draw.rect(glow_surf, (r, g, b, glow_alpha // 2), (4, 4, self.rect.width + 4, self.rect.height + 4), width=1, border_radius=8)
            surface.blit(glow_surf, (self.rect.x - 6, self.rect.y - 6), special_flags=pygame.BLEND_RGBA_ADD)

        # Rendu du texte
        text_color = COLORS["TEXT_LIGHT"] if not self.is_hovered else (255, 255, 255)
        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)


class DigitalDisplay:
    """Affiche un nombre façon afficheur digital / néon rétro (ex: Timer, Compteur de mines)."""
    def __init__(self, x, y, width, height, title, value_fn, color):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title
        self.value_fn = value_fn
        self.color = color
        
        self.title_font = self.load_font(10, bold=True)
        self.value_font = self.load_font(26, bold=True)

    def load_font(self, size, bold=False):
        try:
            return pygame.font.SysFont(FONT_NAME, size, bold=bold)
        except:
            return pygame.font.Font(None, size)

    def draw(self, surface):
        # Fond sombre
        pygame.draw.rect(surface, COLORS.get("DISPLAY_BG", (12, 14, 22)), self.rect, border_radius=6)
        pygame.draw.rect(surface, COLORS.get("DISPLAY_BORDER", (30, 36, 54)), self.rect, width=1, border_radius=6)
        
        # Titre (ex: "MINES" ou "TIME")
        title_surf = self.title_font.render(self.title, True, COLORS["TEXT_MUTED"])
        title_rect = title_surf.get_rect(topleft=(self.rect.x + 8, self.rect.y + 4))
        surface.blit(title_surf, title_rect)
        
        # Valeur numérique (ex: "005" ou "128")
        val = self.value_fn()
        val_str = f"{val:03d}" if isinstance(val, int) else str(val)
        
        # Effet néon double passe
        # 1. Ombre portée / Glow de fond
        glow_surf = self.value_font.render(val_str, True, self.color)
        glow_rect = glow_surf.get_rect(bottomright=(self.rect.right - 10, self.rect.bottom - 4))
        
        # Dessiner le glow
        g_surface = pygame.Surface(glow_surf.get_size(), pygame.SRCALPHA)
        g_surface.blit(glow_surf, (0, 0))
        surface.blit(g_surface, (glow_rect.x, glow_rect.y))
        
        # 2. Noyau brillant blanc/clair au-dessus
        text_light = (
            min(255, self.color[0] + 180),
            min(255, self.color[1] + 180),
            min(255, self.color[2] + 180)
        )
        light_surf = self.value_font.render(val_str, True, text_light)
        surface.blit(light_surf, (glow_rect.x, glow_rect.y))


class CyberSlider:
    """Un slider néon interactif pour régler le volume sonore."""
    def __init__(self, x, y, width, height, initial_val=0.5, change_callback=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.val = initial_val
        self.change_callback = change_callback
        self.is_dragging = False
        
        self.font = self.load_font(10, bold=True)
        # Dimensions de la poignée (handle)
        self.handle_width = 8
        self.handle_height = height + 6
        
    def load_font(self, size, bold=False):
        try:
            return pygame.font.SysFont(FONT_NAME, size, bold=bold)
        except:
            return pygame.font.Font(None, size)

    def get_handle_rect(self):
        hx = self.rect.x + int(self.val * self.rect.width)
        hy = self.rect.centery
        return pygame.Rect(hx - self.handle_width // 2, hy - self.handle_height // 2, self.handle_width, self.handle_height)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                # Permettre de cliquer n'importe où sur le track ou handle
                expanded_rect = self.rect.inflate(10, 10)
                if expanded_rect.collidepoint(event.pos):
                    self.is_dragging = True
                    self.update_val_from_mouse(event.pos[0])
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                self.is_dragging = False
        elif event.type == pygame.MOUSEMOTION:
            if self.is_dragging:
                self.update_val_from_mouse(event.pos[0])

    def update_val_from_mouse(self, mouse_x):
        rel_x = mouse_x - self.rect.x
        self.val = max(0.0, min(1.0, rel_x / self.rect.width))
        if self.change_callback:
            self.change_callback(self.val)

    def draw(self, surface):
        # 1. Tracé de la piste (Track)
        pygame.draw.rect(surface, COLORS.get("SLIDER_BG", (25, 30, 45)), self.rect, border_radius=3)
        pygame.draw.rect(surface, COLORS.get("SLIDER_BORDER", (45, 55, 75)), self.rect, width=1, border_radius=3)
        
        # Remplissage néon de la partie gauche active
        filled_width = int(self.val * self.rect.width)
        if filled_width > 0:
            filled_rect = pygame.Rect(self.rect.x, self.rect.y, filled_width, self.rect.height)
            pygame.draw.rect(surface, COLORS["NEON_CYAN"], filled_rect, border_radius=3)
            
            # Effet de glow de piste active
            glow_surf = pygame.Surface((filled_width + 4, self.rect.height + 4), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (COLORS["NEON_CYAN"][0], COLORS["NEON_CYAN"][1], COLORS["NEON_CYAN"][2], 40), (2, 2, filled_width, self.rect.height), border_radius=3)
            surface.blit(glow_surf, (self.rect.x - 2, self.rect.y - 2), special_flags=pygame.BLEND_RGBA_ADD)
            
        # 2. Dessiner la poignée (Handle)
        handle_rect = self.get_handle_rect()
        # Fond blanc pour brillance interne
        pygame.draw.rect(surface, (255, 255, 255), handle_rect, border_radius=2)
        # Bordure cyan
        pygame.draw.rect(surface, COLORS["NEON_CYAN"], handle_rect, width=1, border_radius=2)
        
        # 3. Label du volume au-dessus
        label_surf = self.font.render(f"VOL: {int(self.val * 100)}%", True, COLORS["TEXT_MUTED"])
        # Centrer horizontalement par rapport au slider
        label_rect = label_surf.get_rect(centerx=self.rect.centerx, bottom=self.rect.top - 2)
        surface.blit(label_surf, label_rect)


class CyberHelpButton:
    """Un bouton circulaire néon pour afficher l'aide."""
    def __init__(self, x, y, size, action_callback=None):
        self.rect = pygame.Rect(x, y, size, size)
        self.action_callback = action_callback
        self.is_hovered = False
        self.glow_progress = 0.0
        self.font = self.load_font(12, bold=True)
        
    def load_font(self, size, bold=False):
        try:
            return pygame.font.SysFont(FONT_NAME, size, bold=bold)
        except:
            return pygame.font.Font(None, size)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.rect.collidepoint(event.pos):
                if self.action_callback:
                    return self.action_callback()
        return None

    def update(self, dt):
        if self.is_hovered:
            self.glow_progress = min(1.0, self.glow_progress + dt * 8.0)
        else:
            self.glow_progress = max(0.0, self.glow_progress - dt * 8.0)

    def draw(self, surface):
        center = self.rect.center
        radius = self.rect.width // 2
        
        # Couleur progressive interpolée (Violet -> Cyan)
        c_purple = COLORS.get("NEON_PURPLE", (189, 0, 255))
        c_cyan = COLORS.get("NEON_CYAN", (0, 240, 255))
        r = int(c_purple[0] + (c_cyan[0] - c_purple[0]) * self.glow_progress)
        g = int(c_purple[1] + (c_cyan[1] - c_purple[1]) * self.glow_progress)
        b = int(c_purple[2] + (c_cyan[2] - c_purple[2]) * self.glow_progress)
        current_color = (r, g, b)
        
        # Fond semi-transparent
        alpha = int(25 + 35 * self.glow_progress)
        circle_surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.circle(circle_surf, (r, g, b, alpha), (radius, radius), radius)
        surface.blit(circle_surf, (self.rect.x, self.rect.y))
        
        # Contour
        pygame.draw.circle(surface, current_color, center, radius, width=1)
        
        # Halo de glow (si survolé)
        if self.glow_progress > 0.05:
            glow_surf = pygame.Surface((self.rect.width + 12, self.rect.height + 12), pygame.SRCALPHA)
            glow_alpha = int(35 * self.glow_progress)
            pygame.draw.circle(glow_surf, (r, g, b, glow_alpha), (radius + 6, radius + 6), radius + 4, width=2)
            surface.blit(glow_surf, (self.rect.x - 6, self.rect.y - 6), special_flags=pygame.BLEND_RGBA_ADD)
            
        # Texte "?"
        text_color = COLORS["TEXT_LIGHT"] if not self.is_hovered else (255, 255, 255)
        text_surf = self.font.render("?", True, text_color)
        text_rect = text_surf.get_rect(center=center)
        surface.blit(text_surf, text_rect)
