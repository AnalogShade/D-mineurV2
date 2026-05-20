# main.py
"""
Point d'entrée du Démineur Cyberpunk.
Gère la boucle de jeu Pygame, l'initialisation de la fenêtre, les entrées utilisateurs,
le chronomètre et la transition entre les différents niveaux de difficulté.
"""

import sys
import time
import pygame
from config import COLORS, DIFFICULTIES, HUD_HEIGHT, FOOTER_HEIGHT, CELL_SIZE, CELL_PADDING, THEME_ORDER, apply_theme
from engine.board import Board
from ui.renderer import GameRenderer
from ui.particles import ParticleSystem
from ui.sounds import SoundManager
from ui.components import CyberButton, DigitalDisplay, CyberSlider, CyberHelpButton

class CyberMinesweeper:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("CYBER // DEMINEUR v2.0")
        
        # Initialisation audio
        self.sound_manager = SoundManager()
        
        # Initialisation du système de particules
        self.particles = ParticleSystem()
        
        # Initialisation du système de progression de niveau et de thèmes
        self.current_level = 1
        self.theme_index = 0
        self.current_theme_name = THEME_ORDER[self.theme_index]
        apply_theme(self.current_theme_name)
        
        # Difficulté par défaut : Débutant
        self.current_diff_name = "BEGINNER"
        diff_cfg = DIFFICULTIES[self.current_diff_name]
        
        # Initialisation du plateau logique
        self.board = Board(diff_cfg["cols"], diff_cfg["rows"], diff_cfg["mines"])
        
        # Initialisation du renderer
        self.renderer = GameRenderer(self.board, self.particles)
        
        # Variables de temps et d'état
        self.elapsed_time = 0.0
        self.clock = pygame.time.Clock()
        self.running = True
        self.volume = 0.5  # Volume initial à 50%
        
        # Configurer la taille initiale de la fenêtre et les composants de l'interface
        self.setup_window()

    def setup_window(self):
        """Calcule et applique la taille de la fenêtre et repositionne les éléments UI."""
        board_w, board_h = self.renderer.get_grid_dimensions()
        
        # Assurer une largeur minimale de 460px pour le HUD et laisser 60px d'espace supplémentaire pour la marge droite et le bouton d'aide
        self.window_w = max(460, board_w + 60)
        self.window_h = board_h + HUD_HEIGHT + FOOTER_HEIGHT + 20
        
        self.screen = pygame.display.set_mode((self.window_w, self.window_h))
        
        # Centrer la grille horizontalement dans la fenêtre
        self.renderer.grid_offset_x = (self.window_w - board_w) // 2
        
        # Création des composants de l'interface (HUD)
        self.setup_hud_components()

    def setup_hud_components(self):
        """Crée et positionne les boutons et afficheurs dans le HUD."""
        # 1. Afficheurs digitaux
        # Compteur de mines restantes à gauche
        self.disp_mines = DigitalDisplay(
            x=15, 
            y=52, 
            width=90, 
            height=40, 
            title="MINES DETECTED", 
            value_fn=self.board.get_remaining_mines, 
            color=COLORS["NEON_PINK"]
        )
        
        # Chronomètre à droite
        self.disp_timer = DigitalDisplay(
            x=self.window_w - 105, 
            y=52, 
            width=90, 
            height=40, 
            title="SYSTEM TIME", 
            value_fn=lambda: int(self.elapsed_time), 
            color=COLORS["NEON_CYAN"]
        )
        
        # 2. Bouton Restart (au centre)
        self.btn_restart = CyberButton(
            x=(self.window_w - 110) // 2,
            y=52,
            width=110,
            height=40,
            text="REBOOT",
            base_color=COLORS["NEON_CYAN"],
            hover_color=(255, 255, 255),
            action_callback=self.restart_game
        )
        
        # Calcul de la position Y du pied de page
        board_w, board_h = self.renderer.get_grid_dimensions()
        footer_y = self.renderer.grid_offset_y + board_h + 10
        
        # 3. Slider de volume (placé en bas à droite dans le pied de page)
        self.volume_slider = CyberSlider(
            x=self.window_w - 90 - 20,
            y=footer_y + 20,
            width=90,
            height=6,
            initial_val=self.volume,
            change_callback=self.update_volume
        )
        
        # 4. Boutons de difficulté (alignés en haut à droite)
        # Positionnement horizontal à partir de la droite
        btn_y = 12
        btn_h = 24
        btn_w = 52
        
        self.diff_buttons = []
        difficulties_keys = list(DIFFICULTIES.keys()) # ['BEGINNER', 'INTERMEDIATE', 'EXPERT']
        
        # On place les 3 boutons de droite à gauche : Expert, Intermédiaire, Débutant
        for i, key in enumerate(reversed(difficulties_keys)):
            x_pos = self.window_w - 15 - btn_w - i * (btn_w + 6)
            label = DIFFICULTIES[key]["label"][:3].upper() # DEB, INT, EXP
            
            # Utilisation d'une closure pour capturer la valeur de key courante
            def make_callback(k=key):
                return lambda: self.change_difficulty(k)
                
            btn = CyberButton(
                x=x_pos,
                y=btn_y,
                width=btn_w,
                height=btn_h,
                text=label,
                base_color=COLORS["NEON_PURPLE"] if key != self.current_diff_name else COLORS["NEON_CYAN"],
                hover_color=COLORS["NEON_CYAN"],
                action_callback=make_callback(key)
            )
            # Propriété pour identifier le bouton de difficulté
            btn.diff_key = key
            self.diff_buttons.append(btn)

        # 5. Bouton d'aide "?" placé au milieu de la marge droite
        right_margin_center = (self.window_w + (self.renderer.grid_offset_x + board_w)) // 2
        help_y = self.renderer.grid_offset_y + (board_h - 24) // 2
        self.btn_help = CyberHelpButton(
            x=right_margin_center - 12,
            y=help_y,
            size=24,
            action_callback=self.show_rules
        )

    def update_volume(self, val):
        """Mets à jour le volume global de l'audio."""
        self.volume = val
        self.sound_manager.set_volume(val)

    def change_difficulty(self, difficulty_name):
        """Bascule le jeu sur une nouvelle difficulté, réinitialise la progression et redimensionne la fenêtre."""
        self.sound_manager.play("click")
        self.current_diff_name = difficulty_name
        diff_cfg = DIFFICULTIES[difficulty_name]
        
        # Réinitialiser la progression et le thème lors du choix d'une autre difficulté
        self.current_level = 1
        self.theme_index = 0
        self.current_theme_name = THEME_ORDER[self.theme_index]
        apply_theme(self.current_theme_name)
        
        # Réinitialiser la grille
        self.board.reset(diff_cfg["cols"], diff_cfg["rows"], diff_cfg["mines"])
        self.elapsed_time = 0.0
        self.particles.clear()
        
        # Mettre à jour la fenêtre de jeu
        self.setup_window()
        
        # Mettre à jour la couleur des boutons pour refléter la sélection
        for btn in self.diff_buttons:
            if btn.diff_key == self.current_diff_name:
                btn.base_color = COLORS["NEON_CYAN"]
            else:
                btn.base_color = COLORS["NEON_PURPLE"]

    def show_rules(self):
        """Ouvre une fenêtre Tkinter indépendante et non-bloquante avec les règles du jeu."""
        self.sound_manager.play("click")
        
        # Éviter d'ouvrir plusieurs instances de la fenêtre d'aide
        if hasattr(self, "help_window_active") and self.help_window_active:
            return
        self.help_window_active = True
        
        def run_tkinter():
            import tkinter as tk
            
            root = tk.Tk()
            root.title("MANUEL DE DIRECTIVES // CYBER_DEMINEUR")
            root.geometry("460x520")
            root.configure(bg="#0c0e16")
            
            # Style & Layout
            title_font = ("Courier New", 15, "bold")
            desc_font = ("Consolas", 10)
            
            title_label = tk.Label(
                root, 
                text="=== CYBER // MANUEL DE JEU ===", 
                fg="#00f0ff", 
                bg="#0c0e16", 
                font=title_font
            )
            title_label.pack(pady=15)
            
            text_frame = tk.Frame(root, bg="#0c0e16")
            text_frame.pack(padx=20, pady=5, fill="both", expand=True)
            
            rules_text = (
                "BIENVENUE DANS L'INTERFACE CYBER // DEMINEUR.\n\n"
                "OBJECTIF SYSTEME :\n"
                "Détecter et localiser toutes les mines dissimulées sous la grille de données "
                "sans en déclencher aucune.\n\n"
                "DIRECTIVES DE COMMANDE :\n"
                " - CLIC GAUCHE : Révéler une case de la grille.\n"
                "   * Si la case contient une mine : Détonation immédiate et échec de la mission.\n"
                "   * Sinon : Affiche un indice numérique montrant le nombre précis de mines "
                "présentes dans les 8 cases adjacentes.\n"
                "   * Si aucune mine n'est adjacente (0), les cases s'ouvrent en cascade automatique.\n\n"
                " - CLIC DROIT : Poser une balise (Drapeau) sur une case suspecte.\n"
                "   * Verrouille la case pour éviter tout clic gauche accidentel.\n"
                "   * Réduit le compteur de mines restantes en haut à gauche.\n\n"
                " - PREMIER CLIC DE SECURITE :\n"
                "   * Le tout premier clic est garanti 100% sans mine et génère toujours une ouverture vide "
                "pour lancer vos opérations de décryptage.\n\n"
                "CONDITIONS DE VICTOIRE :\n"
                "La partie est remportée avec succès lorsque toutes les cellules saines "
                "de la grille ont été révélées. Bonne chance, Opérateur."
            )
            
            text_widget = tk.Text(
                text_frame, 
                wrap="word", 
                bg="#121422", 
                fg="#ffffff", 
                insertbackground="#00f0ff", 
                font=desc_font,
                bd=1,
                relief="solid",
                highlightbackground="#3e24ec",
                highlightcolor="#00f0ff",
                padx=10,
                pady=10
            )
            text_widget.insert("1.0", rules_text)
            text_widget.config(state="disabled")
            text_widget.pack(fill="both", expand=True)
            
            close_btn = tk.Button(
                root, 
                text="FERMER LE MANUEL", 
                command=root.destroy, 
                bg="#bd00ff", 
                fg="#ffffff", 
                activebackground="#00f0ff",
                activeforeground="#0c0e16",
                font=("Courier New", 10, "bold"),
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2"
            )
            close_btn.pack(pady=15)
            
            def on_close():
                self.help_window_active = False
                root.destroy()
                
            root.protocol("WM_DELETE_WINDOW", on_close)
            
            # Centrer la fenêtre sur l'écran
            root.update_idletasks()
            w_win = root.winfo_width()
            h_win = root.winfo_height()
            x = root.winfo_screenwidth() // 2 - w_win // 2
            y = root.winfo_screenheight() // 2 - h_win // 2
            root.geometry(f"{w_win}x{h_win}+{x}+{y}")
            
            root.mainloop()
            
        import threading
        threading.Thread(target=run_tkinter, daemon=True).start()

    def restart_game(self):
        """Réinitialise la partie courante. Gère la progression de niveau en cas de victoire et le retour à zéro en cas d'échec."""
        self.sound_manager.play("click")
        
        if self.board.victory:
            # Victoire ! Progression vers le niveau et le thème suivants
            self.current_level += 1
            self.theme_index = (self.theme_index + 1) % len(THEME_ORDER)
            self.current_theme_name = THEME_ORDER[self.theme_index]
            apply_theme(self.current_theme_name)
        elif self.board.game_over:
            # Défaite ! Retour au niveau 1 et au thème Cyberpunk
            self.current_level = 1
            self.theme_index = 0
            self.current_theme_name = THEME_ORDER[self.theme_index]
            apply_theme(self.current_theme_name)
            
        # Re-calculer et re-positionner les boutons car les couleurs du thème ont changé
        self.setup_window()
        
        self.board.reset()
        self.elapsed_time = 0.0
        self.particles.clear()
        return "restarted"

    def handle_cell_click(self, col, row, is_left_click):
        """Gère le clic de souris sur une cellule de la grille."""
        # Rien à faire si le jeu est fini
        if self.board.game_over or self.board.victory:
            return
            
        if is_left_click:
            result = self.board.reveal_cell(col, row)
            
            if result == 'game_over':
                self.sound_manager.play("explosion")
                # Déclencher l'explosion de particules sur la mine cliquée
                cell_rect = self.renderer.get_cell_rect(col, row)
                self.particles.spawn_explosion(cell_rect.centerx, cell_rect.centery, COLORS["MINE_CORE"])
                
                # Optionnel : Faire exploser les autres mines un peu plus tard ou immédiatement
                # Pour un effet cyber, on crée quelques étincelles secondaires sur d'autres mines
                import random
                mine_cells = [(c, r) for c in range(self.board.cols) for r in range(self.board.rows) 
                              if self.board.grid[c][r].is_mine and (c, r) != (col, row)]
                # Prendre max 5 autres mines pour ne pas surcharger le processeur
                for c, r in random.sample(mine_cells, min(len(mine_cells), 5)):
                    rect = self.renderer.get_cell_rect(c, r)
                    self.particles.spawn_explosion(rect.centerx, rect.centery, COLORS["MINE_GLOW"])
                    
            elif result == 'victory':
                self.sound_manager.play("win")
                # Déclencher une douche de célébration de particules
                self.particles.spawn_victory_shower(self.window_w, self.window_h, [COLORS["NEON_CYAN"], COLORS["NEON_GREEN"], COLORS["NEON_PURPLE"]])
                
            elif result == 'revealed':
                self.sound_manager.play("click")
                
        else: # Clic droit
            changed = self.board.toggle_flag(col, row)
            if changed:
                self.sound_manager.play("flag")

    def run(self):
        """Boucle de jeu principale."""
        while self.running:
            dt = self.clock.tick(60) / 1000.0 # Delta time en secondes (cible 60 FPS)
            
            # --- 1. Gestion des événements ---
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    
                # Raccourci clavier : ESPACE pour redémarrer
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.restart_game()
                        
                # Passer les événements aux boutons et slider du HUD
                self.btn_restart.handle_event(event)
                self.volume_slider.handle_event(event)
                self.btn_help.handle_event(event)
                for btn in self.diff_buttons:
                    btn.handle_event(event)
                    
                # Détecter le clic sur la grille de jeu
                if event.type == pygame.MOUSEBUTTONDOWN:
                    # Ne capturer les clics sur la grille que si la souris est sous le HUD
                    if event.pos[1] > HUD_HEIGHT:
                        # Convertir la position de la souris en coordonnées de cellule
                        grid_x = event.pos[0] - self.renderer.grid_offset_x
                        grid_y = event.pos[1] - self.renderer.grid_offset_y
                        
                        col = grid_x // (CELL_SIZE + CELL_PADDING)
                        row = grid_y // (CELL_SIZE + CELL_PADDING)
                        
                        # Vérifier que le clic est bien à l'intérieur d'une cellule réelle (pas dans les espacements extérieurs)
                        if self.board.in_bounds(col, row):
                            cell_rect = self.renderer.get_cell_rect(col, row)
                            if cell_rect.collidepoint(event.pos):
                                is_left = (event.button == 1)
                                self.handle_cell_click(col, row, is_left)
                                
            # --- 2. Mises à jour des états et animations ---
            mouse_pos = pygame.mouse.get_pos()
            
            # Mettre à jour l'état de survol (hover) des cellules
            for c in range(self.board.cols):
                for r in range(self.board.rows):
                    cell = self.board.grid[c][r]
                    cell_rect = self.renderer.get_cell_rect(c, r)
                    # La cellule est survolée si la souris est dessus ET que le jeu n'est pas fini
                    cell.is_hovered = cell_rect.collidepoint(mouse_pos) and mouse_pos[1] > HUD_HEIGHT and not self.board.game_over and not self.board.victory
                    
                    # Logique de mise à jour des animations de hover
                    if cell.is_hovered:
                        cell.hover_progress = min(1.0, cell.hover_progress + dt * 10.0)
                    else:
                        cell.hover_progress = max(0.0, cell.hover_progress - dt * 10.0)
            
            # Incrémenter le chronomètre si le jeu est en cours
            if not self.board.first_click and not self.board.game_over and not self.board.victory:
                self.elapsed_time += dt
                # Caper à 999 secondes pour le style de l'afficheur digital 3 chiffres
                if self.elapsed_time > 999:
                    self.elapsed_time = 999.0
                    
            # Mettre à jour les animations du plateau (révélation graduelle des cellules)
            self.board.update_animations(dt)
            
            # Mettre à jour le système de particules
            self.particles.update(dt)
            
            # Mettre à jour les boutons interactifs
            self.btn_restart.update(dt)
            self.btn_help.update(dt)
            for btn in self.diff_buttons:
                btn.update(dt)
                
            # Si victoire, continuer à faire éclater quelques étincelles aléatoirement
            if self.board.victory and pygame.time.get_ticks() % 45 == 0:
                self.particles.spawn_victory_shower(self.window_w, self.window_h, [COLORS["NEON_CYAN"], COLORS["NEON_GREEN"], COLORS["NEON_PURPLE"]])
                
            # --- 3. Rendu ---
            # Fond sombre principal
            self.screen.fill(COLORS["BG_DARK"])
            
            # Dessiner la grille réceptacle et son cadre néon
            self.renderer.draw_grid_background(self.screen)
            
            # Dessiner toutes les cellules
            self.renderer.draw_cells(self.screen)
            
            # Dessiner les particules (effet de glow cumulatif)
            self.particles.draw(self.screen)
            
            # Dessiner le bandeau HUD
            self.renderer.draw_hud_header(self.screen, self.current_diff_name, self.current_level, self.current_theme_name)
            
            # Dessiner le pied de page (footer)
            self.renderer.draw_footer(self.screen)
            
            # Dessiner les boutons et compteurs du HUD
            self.disp_mines.draw(self.screen)
            self.disp_timer.draw(self.screen)
            self.btn_restart.draw(self.screen)
            self.volume_slider.draw(self.screen)
            self.btn_help.draw(self.screen)
            for btn in self.diff_buttons:
                btn.draw(self.screen)
                
            # Dessiner la surimpression de fin (Overlay) si victoire/défaite
            self.renderer.draw_end_game_overlay(self.screen)
            
            # Rafraîchir l'affichage
            pygame.display.flip()
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = CyberMinesweeper()
    game.run()
