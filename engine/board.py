# engine/board.py
"""
Gère le plateau de jeu Démineur.
Contient la logique de placement des mines, de calcul de l'adjacence et de cascade.
"""

import random
from engine.cell import Cell

class Board:
    def __init__(self, cols, rows, mines_count):
        self.cols = cols
        self.rows = rows
        self.mines_count = mines_count
        
        self.grid = []
        self.first_click = True
        self.game_over = False
        self.victory = False
        
        self.initialize_grid()
        
    def initialize_grid(self):
        """Remplit la grille avec des cellules vierges."""
        self.grid = [[Cell(c, r) for r in range(self.rows)] for c in range(self.cols)]
        self.first_click = True
        self.game_over = False
        self.victory = False

    def reset(self, new_cols=None, new_rows=None, new_mines_count=None):
        """Réinitialise la grille avec de nouvelles dimensions facultatives."""
        if new_cols is not None:
            self.cols = new_cols
        if new_rows is not None:
            self.rows = new_rows
        if new_mines_count is not None:
            self.mines_count = new_mines_count
            
        self.initialize_grid()

    def in_bounds(self, col, row):
        """Vérifie si les coordonnées de la cellule sont dans les limites."""
        return 0 <= col < self.cols and 0 <= row < self.rows

    def get_neighbors(self, col, row):
        """Renvoie la liste des cellules voisines d'une cellule."""
        neighbors = []
        for dc in [-1, 0, 1]:
            for dr in [-1, 0, 1]:
                if dc == 0 and dr == 0:
                    continue
                nc, nr = col + dc, row + dr
                if self.in_bounds(nc, nr):
                    neighbors.append(self.grid[nc][nr])
        return neighbors

    def generate_mines(self, avoid_col, avoid_row):
        """
        Génère aléatoirement les mines sur la grille.
        Garantit que la cellule du premier clic (avoid_col, avoid_row) et ses voisins
        directs ne contiennent pas de mines pour assurer un départ avec un score de 0.
        """
        # Collecter toutes les positions possibles qui ne sont pas le clic initial ni ses voisins
        safe_zone = {(avoid_col, avoid_row)}
        for cell in self.get_neighbors(avoid_col, avoid_row):
            safe_zone.add((cell.col, cell.row))

        possible_positions = []
        for c in range(self.cols):
            for r in range(self.rows):
                if (c, r) not in safe_zone:
                    possible_positions.append((c, r))

        # Si le plateau est extrêmement dense et qu'on n'a pas assez de place pour toute la safe_zone
        if len(possible_positions) < self.mines_count:
            # Réduire la safe_zone au clic de départ uniquement
            possible_positions = []
            for c in range(self.cols):
                for r in range(self.rows):
                    if (c, r) != (avoid_col, avoid_row):
                        possible_positions.append((c, r))

        # Sélectionner les positions de mines
        mines_positions = random.sample(possible_positions, min(self.mines_count, len(possible_positions)))

        for c, r in mines_positions:
            self.grid[c][r].is_mine = True

        # Calculer le nombre de mines adjacentes pour chaque case
        self.calculate_adjacency()

    def calculate_adjacency(self):
        """Calcule le nombre de mines adjacentes pour chaque cellule de la grille."""
        for c in range(self.cols):
            for r in range(self.rows):
                cell = self.grid[c][r]
                if cell.is_mine:
                    continue
                count = 0
                for neighbor in self.get_neighbors(c, r):
                    if neighbor.is_mine:
                        count += 1
                cell.adjacent_mines = count

    def reveal_cell(self, col, row):
        """
        Révèle la case spécifiée. Gère le premier clic, la cascade et le game over.
        Renvoie : ('victory' | 'game_over' | 'revealed' | 'no_change')
        """
        if not self.in_bounds(col, row):
            return 'no_change'

        cell = self.grid[col][row]

        # Rien à faire si déjà révélée ou flaggée, ou si la partie est terminée
        if cell.is_revealed or cell.is_flagged or self.game_over or self.victory:
            return 'no_change'

        # Premier clic : générer les mines de façon sécurisée
        if self.first_click:
            self.first_click = False
            self.generate_mines(col, row)

        # Clic sur une mine : défaite
        if cell.is_mine:
            cell.is_revealed = True
            self.game_over = True
            self.reveal_all_mines()
            return 'game_over'

        # Clic normal : révélation récursive (cascade) si 0 mines adjacentes
        self.cascade_reveal(col, row)

        # Vérifier si victoire après révélation
        if self.check_victory():
            self.victory = True
            self.auto_flag_mines()
            return 'victory'

        return 'revealed'

    def cascade_reveal(self, start_col, start_row):
        """Algorithme de cascade (BFS) pour révéler les cases vides et leurs contours."""
        queue = [(start_col, start_row)]
        self.grid[start_col][start_row].is_revealed = True

        while queue:
            c, r = queue.pop(0)
            cell = self.grid[c][r]

            # Si la case a 0 mine adjacente, on explore ses voisins
            if cell.adjacent_mines == 0:
                for neighbor in self.get_neighbors(c, r):
                    if not neighbor.is_revealed and not neighbor.is_flagged and not neighbor.is_mine:
                        neighbor.is_revealed = True
                        queue.append((neighbor.col, neighbor.row))

    def toggle_flag(self, col, row):
        """Ajoute ou supprime un drapeau. Renvoie True si un changement a eu lieu."""
        if self.game_over or self.victory or not self.in_bounds(col, row):
            return False
        
        cell = self.grid[col][row]
        if not cell.is_revealed:
            cell.is_flagged = not cell.is_flagged
            return True
        return False

    def count_flags(self):
        """Renvoie le nombre de drapeaux posés sur le plateau."""
        count = 0
        for c in range(self.cols):
            for r in range(self.rows):
                if self.grid[c][r].is_flagged:
                    count += 1
        return count

    def get_remaining_mines(self):
        """Renvoie le nombre estimé de mines restantes."""
        return max(0, self.mines_count - self.count_flags())

    def check_victory(self):
        """La victoire est atteinte quand toutes les cases sans mine sont révélées."""
        for c in range(self.cols):
            for r in range(self.rows):
                cell = self.grid[c][r]
                if not cell.is_mine and not cell.is_revealed:
                    return False
        return True

    def reveal_all_mines(self):
        """Dévoile toutes les mines en fin de partie (défaite)."""
        for c in range(self.cols):
            for r in range(self.rows):
                cell = self.grid[c][r]
                if cell.is_mine:
                    # Ne pas écraser les drapeaux corrects pour montrer les erreurs
                    cell.is_revealed = True

    def auto_flag_mines(self):
        """Drapeau automatique sur toutes les mines non flaggées lors de la victoire."""
        for c in range(self.cols):
            for r in range(self.rows):
                cell = self.grid[c][r]
                if cell.is_mine:
                    cell.is_flagged = True

    def update_animations(self, dt):
        """Met à jour toutes les cellules pour leurs animations respectives."""
        for c in range(self.cols):
            for r in range(self.rows):
                self.grid[c][r].update_animations(dt)
