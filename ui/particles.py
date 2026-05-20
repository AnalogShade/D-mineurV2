# ui/particles.py
"""
Système de particules moderne pour les effets visuels de Démineur.
Gère les explosions de mines (rouge/orange néon) et les feux d'artifice de victoire (vert/cyan néon).
"""

import random
import pygame

class Particle:
    def __init__(self, x, y, vx, vy, color, size, lifetime):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.color = color
        self.initial_size = float(size)
        self.size = float(size)
        self.lifetime = float(lifetime)
        self.max_lifetime = float(lifetime)
        
    def update(self, dt):
        """Met à jour la position et la durée de vie de la particule."""
        self.x += self.vx * dt * 60.0
        self.y += self.vy * dt * 60.0
        
        # Gravité légère
        self.vy += 0.15 * dt * 60.0
        
        # Ralentissement (friction de l'air)
        self.vx *= 0.98
        self.vy *= 0.98
        
        self.lifetime -= dt
        # Taille proportionnelle à la durée de vie restante
        self.size = max(0.0, self.initial_size * (self.lifetime / self.max_lifetime))
        
    def draw(self, surface):
        """Dessine la particule avec un effet de lueur (petit cercle translucide)."""
        if self.lifetime <= 0 or self.size <= 0:
            return
            
        r, g, b = self.color
        pos = (int(self.x), int(self.y))
        size_int = int(self.size)
        
        if size_int < 1:
            size_int = 1
            
        # Dessiner le noyau brillant
        pygame.draw.circle(surface, (255, 255, 255), pos, max(1, size_int // 2))
        
        # Dessiner le halo de couleur (néon)
        glow_surface = pygame.Surface((size_int * 4, size_int * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surface, (r, g, b, 70), (size_int * 2, size_int * 2), size_int * 2)
        pygame.draw.circle(glow_surface, (r, g, b, 150), (size_int * 2, size_int * 2), size_int)
        
        surface.blit(glow_surface, (pos[0] - size_int * 2, pos[1] - size_int * 2), special_flags=pygame.BLEND_RGBA_ADD)


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def spawn_explosion(self, x, y, base_color):
        """Crée une explosion de particules à partir d'une coordonnée (x, y)."""
        num_particles = random.randint(25, 40)
        for _ in range(num_particles):
            angle = random.uniform(0, 360)
            speed = random.uniform(2.0, 7.0)
            import math
            vx = math.cos(math.radians(angle)) * speed
            vy = math.sin(math.radians(angle)) * speed - 1.5 # Propulsion vers le haut
            
            # Variations légères de couleur autour de la couleur de base
            color_var = random.randint(-20, 20)
            r = max(0, min(255, base_color[0] + color_var))
            g = max(0, min(255, base_color[1] + color_var))
            b = max(0, min(255, base_color[2] + color_var))
            
            size = random.uniform(3.0, 7.0)
            lifetime = random.uniform(0.4, 0.8)
            
            self.particles.append(Particle(x, y, vx, vy, (r, g, b), size, lifetime))

    def spawn_victory_shower(self, width, height, colors):
        """Crée des fontaines de célébration le long du bas/haut de l'écran."""
        num_spawns = random.randint(3, 6)
        for _ in range(num_spawns):
            # Choisir un point aléatoire sur la largeur de l'écran
            x = random.randint(50, width - 50)
            y = height - 10
            
            color = random.choice(colors)
            num_particles = random.randint(15, 30)
            for _ in range(num_particles):
                vx = random.uniform(-2.5, 2.5)
                vy = random.uniform(-7.0, -11.0) # Forte propulsion vers le haut
                size = random.uniform(4.0, 8.0)
                lifetime = random.uniform(0.7, 1.3)
                self.particles.append(Particle(x, y, vx, vy, color, size, lifetime))

    def update(self, dt):
        """Met à jour et filtre les particules mortes."""
        for p in self.particles:
            p.update(dt)
        self.particles = [p for p in self.particles if p.lifetime > 0]

    def draw(self, surface):
        """Dessine toutes les particules actives."""
        for p in self.particles:
            p.draw(surface)
            
    def clear(self):
        """Vide le système de particules."""
        self.particles.clear()
