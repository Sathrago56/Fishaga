"""Sound manager for game audio effects."""
import pygame
import numpy as np
import os


class SoundManager:
    """Manages all game sound effects."""

    def __init__(self):
        """Initialize the sound manager."""
        # Initialize pygame mixer
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

        self.sounds = {}
        self.sound_enabled = True
        self.volume = 0.5

        # Generate all sounds
        self._generate_sounds()

    def _generate_sounds(self):
        """Generate all game sounds programmatically."""
        try:
            # Player shooting - short, high-pitched laser
            self.sounds['player_shoot'] = self._generate_laser_sound(
                frequency=800, duration=0.08, decay=0.9
            )

            # Player hit - low thump with modulation
            self.sounds['player_hit'] = self._generate_hit_sound(
                frequency=200, duration=0.15
            )

            # Enemy hit - quick pop
            self.sounds['enemy_hit'] = self._generate_pop_sound(
                frequency=400, duration=0.05
            )

            # Boss hit - deeper impact
            self.sounds['boss_hit'] = self._generate_hit_sound(
                frequency=150, duration=0.1
            )

            # Upgrade pickup - rising chime
            self.sounds['upgrade_pickup'] = self._generate_chime_sound(
                base_freq=523, duration=0.2
            )

            # Enemy killed - explosion pop
            self.sounds['enemy_killed'] = self._generate_explosion_sound(
                duration=0.15
            )

            # Boss killed - big explosion
            self.sounds['boss_killed'] = self._generate_explosion_sound(
                duration=0.5, is_big=True
            )

            # Game over - descending tone
            self.sounds['game_over'] = self._generate_game_over_sound()

        except Exception as e:
            # If sound generation fails, disable sounds
            print(f"Warning: Could not generate sounds: {e}")
            self.sound_enabled = False

    def _generate_laser_sound(self, frequency, duration, decay):
        """Generate a laser/shoot sound."""
        sample_rate = 22050
        n_samples = int(sample_rate * duration)

        # Create time array
        t = np.linspace(0, duration, n_samples, False)

        # Generate a descending frequency sweep
        freq_sweep = np.linspace(frequency * 1.5, frequency * 0.5, n_samples)

        # Generate wave with frequency sweep
        wave = np.sin(2 * np.pi * np.cumsum(freq_sweep) / sample_rate)

        # Apply exponential decay envelope
        envelope = np.exp(-decay * t / duration)
        wave = wave * envelope

        # Normalize and convert to 16-bit
        wave = np.int16(wave * 32767 * 0.3)

        # Create stereo array
        stereo = np.column_stack((wave, wave))

        return pygame.sndarray.make_sound(stereo)

    def _generate_hit_sound(self, frequency, duration):
        """Generate a hit/impact sound."""
        sample_rate = 22050
        n_samples = int(sample_rate * duration)

        t = np.linspace(0, duration, n_samples, False)

        # Mix of sine and noise for impact
        sine_wave = np.sin(2 * np.pi * frequency * t)
        noise = np.random.uniform(-1, 1, n_samples)

        wave = sine_wave * 0.7 + noise * 0.3

        # Quick decay envelope
        envelope = np.exp(-10 * t / duration)
        wave = wave * envelope

        wave = np.int16(wave * 32767 * 0.4)
        stereo = np.column_stack((wave, wave))

        return pygame.sndarray.make_sound(stereo)

    def _generate_pop_sound(self, frequency, duration):
        """Generate a quick pop sound."""
        sample_rate = 22050
        n_samples = int(sample_rate * duration)

        t = np.linspace(0, duration, n_samples, False)

        # Descending pop
        freq_sweep = np.linspace(frequency * 2, frequency * 0.3, n_samples)
        wave = np.sin(2 * np.pi * np.cumsum(freq_sweep) / sample_rate)

        # Very quick decay
        envelope = np.exp(-15 * t / duration)
        wave = wave * envelope

        wave = np.int16(wave * 32767 * 0.3)
        stereo = np.column_stack((wave, wave))

        return pygame.sndarray.make_sound(stereo)

    def _generate_chime_sound(self, base_freq, duration):
        """Generate an upgrade pickup chime."""
        sample_rate = 22050
        n_samples = int(sample_rate * duration)

        t = np.linspace(0, duration, n_samples, False)

        # Rising frequency
        freq_sweep = np.linspace(base_freq, base_freq * 1.5, n_samples)
        wave = np.sin(2 * np.pi * np.cumsum(freq_sweep) / sample_rate)

        # Add harmonic
        wave += 0.3 * np.sin(4 * np.pi * np.cumsum(freq_sweep) / sample_rate)

        # Bell-like envelope
        envelope = np.sin(np.pi * t / duration) * np.exp(-3 * t / duration)
        wave = wave * envelope

        wave = np.int16(wave * 32767 * 0.4)
        stereo = np.column_stack((wave, wave))

        return pygame.sndarray.make_sound(stereo)

    def _generate_explosion_sound(self, duration, is_big=False):
        """Generate an explosion sound."""
        sample_rate = 22050
        n_samples = int(sample_rate * duration)

        t = np.linspace(0, duration, n_samples, False)

        # Noise-based explosion
        noise = np.random.uniform(-1, 1, n_samples)

        # Low frequency rumble
        base_freq = 60 if is_big else 100
        rumble = np.sin(2 * np.pi * base_freq * t)

        wave = noise * 0.5 + rumble * 0.5

        # Decay envelope
        decay_rate = 4 if is_big else 8
        envelope = np.exp(-decay_rate * t / duration)
        wave = wave * envelope

        volume = 0.5 if is_big else 0.35
        wave = np.int16(wave * 32767 * volume)
        stereo = np.column_stack((wave, wave))

        return pygame.sndarray.make_sound(stereo)

    def _generate_game_over_sound(self):
        """Generate a game over sound."""
        sample_rate = 22050
        duration = 1.0
        n_samples = int(sample_rate * duration)

        t = np.linspace(0, duration, n_samples, False)

        # Descending tones
        freq_start = 400
        freq_end = 100
        freq_sweep = np.linspace(freq_start, freq_end, n_samples)
        wave = np.sin(2 * np.pi * np.cumsum(freq_sweep) / sample_rate)

        # Add lower harmonic for richness
        wave += 0.5 * np.sin(np.pi * np.cumsum(freq_sweep) / sample_rate)

        # Fade out
        envelope = 1 - (t / duration) ** 2
        wave = wave * envelope

        wave = np.int16(wave * 32767 * 0.4)
        stereo = np.column_stack((wave, wave))

        return pygame.sndarray.make_sound(stereo)

    def play(self, sound_name):
        """Play a sound by name."""
        if not self.sound_enabled:
            return

        sound = self.sounds.get(sound_name)
        if sound:
            sound.set_volume(self.volume)
            sound.play()

    def set_volume(self, volume):
        """Set the master volume (0.0 to 1.0)."""
        self.volume = max(0.0, min(1.0, volume))

    def toggle_sound(self):
        """Toggle sound on/off."""
        self.sound_enabled = not self.sound_enabled
        return self.sound_enabled

    def is_enabled(self):
        """Check if sound is enabled."""
        return self.sound_enabled
