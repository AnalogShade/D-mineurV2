# ui/sounds.py
"""
Générateur de sons synthétiques pour le Démineur.
Permet d'avoir des sons de haute qualité sans dépendre de fichiers externes (.wav ou .mp3).
Génère des signaux audio en mémoire avec le module `array` et `pygame.mixer`.
"""

import math
import array
import random
import pygame

class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sounds = {}
        
        # Tenter d'initialiser le mixer de pygame s'il ne l'est pas déjà
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1)
            self.enabled = True
        except Exception as e:
            print(f"Impossible d'initialiser le système audio : {e}")
            self.enabled = False
            return
            
        # Générer et charger les sons synthétiques
        if self.enabled:
            try:
                self.sounds["click"] = self.generate_synth_sound("click")
                self.sounds["flag"] = self.generate_synth_sound("flag")
                self.sounds["explosion"] = self.generate_synth_sound("explosion")
                self.sounds["win"] = self.generate_synth_sound("win")
                self.set_volume(0.5) # Volume initial par défaut à 50%
            except Exception as e:
                print(f"Erreur lors de la génération synthétique des sons : {e}")
                self.enabled = False

    def generate_synth_sound(self, sound_type):
        """Génère un buffer audio de 16-bit et renvoie un objet Sound."""
        sample_rate = 22050
        data = array.array('h') # 'h' représente un entier signé 16 bits
        
        if sound_type == "click":
            # Clic sec et court (aigu, enveloppe très rapide)
            duration = 0.04
            num_samples = int(sample_rate * duration)
            for i in range(num_samples):
                t = i / sample_rate
                envelope = math.exp(-t * 90.0) # Déclin très rapide
                val = int(24000 * envelope * math.sin(2 * math.pi * 1200 * t))
                data.append(val)
                
        elif sound_type == "flag":
            # Carillon moderne cyberpunk ascendant
            duration = 0.14
            num_samples = int(sample_rate * duration)
            for i in range(num_samples):
                t = i / sample_rate
                envelope = math.sin(math.pi * (t / duration)) # Cloche
                # Balayage de fréquence
                freq = 700 + 500 * (t / duration)
                val = int(18000 * envelope * math.sin(2 * math.pi * freq * t))
                data.append(val)
                
        elif sound_type == "explosion":
            # Explosion combinant bruit blanc et grondement grave
            duration = 0.65
            num_samples = int(sample_rate * duration)
            for i in range(num_samples):
                t = i / sample_rate
                envelope = math.exp(-t * 5.5) # Déclin exponentiel
                # Mélange de bruit blanc (aléatoire) et grondement sinusoïdal de 60Hz
                noise = random.uniform(-1.0, 1.0)
                rumble = math.sin(2 * math.pi * 60 * t)
                val = int(28000 * envelope * (noise * 0.75 + rumble * 0.25))
                data.append(val)
                
        elif sound_type == "win":
            # Arpège cyberpunk ascendant (C5 -> E5 -> G5 -> C6)
            duration = 0.75
            num_samples = int(sample_rate * duration)
            for i in range(num_samples):
                t = i / sample_rate
                # Diviser le temps en 4 notes
                note_idx = int((t / duration) * 4)
                freqs = [523.25, 659.25, 783.99, 1046.50] # Do5, Mi5, Sol5, Do6
                freq = freqs[min(note_idx, 3)]
                
                envelope = math.sin(math.pi * (t / duration))
                # Forme d'onde hybride (sine + square adouci pour texture synthé rétro)
                sine = math.sin(2 * math.pi * freq * t)
                sq = 1.0 if sine > 0 else -1.0
                val = int(14000 * envelope * (sine * 0.7 + sq * 0.3))
                data.append(val)
                
        return pygame.mixer.Sound(buffer=data)

    def play(self, sound_name):
        """Joue un son si l'audio est activé."""
        if self.enabled and sound_name in self.sounds:
            self.sounds[sound_name].play()

    def set_volume(self, volume):
        """Définit le volume global de tous les sons (de 0.0 à 1.0)."""
        if self.enabled:
            for sound in self.sounds.values():
                sound.set_volume(volume)
