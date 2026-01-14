"""Laser port hazard system - ceiling-mounted lasers that fire down at the player."""
import pygame
import math
import random
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    LASER_PORT_WIDTH, LASER_PORT_HEIGHT,
    LASER_CHARGE_TIME, LASER_FIRE_DURATION,
    LASER_MIN_INTERVAL, LASER_MAX_INTERVAL,
    LASER_BEAM_WIDTH, LASER_DAMAGE,
    ROVING_LASER_DURATION, ROVING_LASER_SWEEP_SPEED
)


class LaserPort(pygame.sprite.Sprite):
    """A laser gun port that slides along the top of the screen and fires lasers."""

    def __init__(self, x, is_roving=False):
        super().__init__()
        self.is_roving = is_roving
        self.width = LASER_PORT_WIDTH
        self.height = LASER_PORT_HEIGHT

        # Create the port image
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self._draw_port()

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = 0

        # Movement
        self.speed = 1.5  # Slow slide speed
        self.direction = random.choice([-1, 1])
        self.target_x = None  # When set, port moves to this x before firing

        # State machine: idle -> charging -> firing -> cooldown -> idle
        self.state = "idle"
        self.state_timer = 0
        self.fire_timer = random.randint(LASER_MIN_INTERVAL, LASER_MAX_INTERVAL)

        # Laser beam reference
        self.active_beam = None

        # Roving laser properties
        self.roving_direction = 0  # -1 left, 1 right, 0 not roving
        self.roving_timer = 0

    def _draw_port(self):
        """Draw the laser port visual."""
        self.image.fill((0, 0, 0, 0))

        # Base color depends on type
        if self.is_roving:
            base_color = (200, 50, 50)  # Red for roving
            glow_color = (255, 100, 100)
        else:
            base_color = (100, 100, 150)  # Blue-gray for normal
            glow_color = (150, 150, 200)

        # Draw port body (rectangular with rounded feel)
        pygame.draw.rect(self.image, base_color, (0, 0, self.width, self.height))
        pygame.draw.rect(self.image, glow_color, (2, 2, self.width - 4, self.height - 4), 2)

        # Draw emitter in center
        emitter_x = self.width // 2
        pygame.draw.circle(self.image, (50, 50, 80), (emitter_x, self.height - 5), 8)
        pygame.draw.circle(self.image, (100, 100, 150), (emitter_x, self.height - 5), 5)

    def _draw_charging(self):
        """Update port visual during charging phase."""
        self._draw_port()

        # Add charging effect - pulsing glow
        charge_progress = self.state_timer / LASER_CHARGE_TIME
        pulse = (math.sin(self.state_timer * 0.5) + 1) / 2
        glow_intensity = int(100 + pulse * 155 * charge_progress)

        if self.is_roving:
            glow_color = (255, glow_intensity, glow_intensity)
        else:
            glow_color = (glow_intensity, glow_intensity, 255)

        emitter_x = self.width // 2
        glow_radius = int(5 + charge_progress * 5)
        pygame.draw.circle(self.image, glow_color, (emitter_x, self.height - 5), glow_radius)

    def update(self):
        """Update laser port state and position."""
        if self.state == "idle":
            # Move along the top of the screen
            self.rect.x += self.speed * self.direction

            # Bounce off screen edges
            if self.rect.left <= 0:
                self.rect.left = 0
                self.direction = 1
            elif self.rect.right >= SCREEN_WIDTH:
                self.rect.right = SCREEN_WIDTH
                self.direction = -1

            # Count down to next fire
            self.fire_timer -= 1
            if self.fire_timer <= 0:
                self.state = "charging"
                self.state_timer = 0
                # Stop movement during charge
                self._draw_charging()

        elif self.state == "charging":
            self.state_timer += 1
            self._draw_charging()

            if self.state_timer >= LASER_CHARGE_TIME:
                self.state = "firing"
                self.state_timer = 0
                # Create the laser beam
                self.active_beam = LaserPortBeam(
                    self.rect.centerx,
                    self.rect.bottom,
                    self.is_roving
                )
                if self.is_roving:
                    self.roving_direction = random.choice([-1, 1])
                    self.roving_timer = ROVING_LASER_DURATION

        elif self.state == "firing":
            self.state_timer += 1

            # Handle roving laser movement
            if self.is_roving and self.active_beam:
                # Move both port and beam
                self.rect.x += ROVING_LASER_SWEEP_SPEED * self.roving_direction

                # Keep within bounds
                if self.rect.left <= 0:
                    self.rect.left = 0
                    self.roving_direction = 1
                elif self.rect.right >= SCREEN_WIDTH:
                    self.rect.right = SCREEN_WIDTH
                    self.roving_direction = -1

                # Update beam position
                self.active_beam.rect.centerx = self.rect.centerx
                self.roving_timer -= 1

                # Check if roving duration is complete
                if self.roving_timer <= 0:
                    self.state = "cooldown"
                    self.state_timer = 0
                    if self.active_beam:
                        self.active_beam.kill()
                        self.active_beam = None
            else:
                # Normal laser - fixed duration
                if self.state_timer >= LASER_FIRE_DURATION:
                    self.state = "cooldown"
                    self.state_timer = 0
                    if self.active_beam:
                        self.active_beam.kill()
                        self.active_beam = None

        elif self.state == "cooldown":
            self.state_timer += 1
            self._draw_port()

            # Short cooldown before returning to idle
            if self.state_timer >= 30:
                self.state = "idle"
                self.fire_timer = random.randint(LASER_MIN_INTERVAL, LASER_MAX_INTERVAL)
                # Resume movement in random direction
                self.direction = random.choice([-1, 1])

    def get_beam(self):
        """Return the active beam if firing."""
        if self.state == "firing" and self.active_beam:
            return self.active_beam
        return None


class LaserPortBeam(pygame.sprite.Sprite):
    """A laser beam fired from a laser port - full screen height."""

    def __init__(self, x, y, is_roving=False):
        super().__init__()
        self.is_roving = is_roving
        self.beam_width = LASER_BEAM_WIDTH
        self.beam_height = SCREEN_HEIGHT - y

        # Create beam image
        self.image = pygame.Surface((self.beam_width + 10, self.beam_height), pygame.SRCALPHA)
        self._draw_beam()

        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y

        # Damage cooldown
        self.damage_cooldown = 0
        self.damage_cooldown_max = 10  # Faster damage ticks than boss laser

        # Animation
        self.frame = 0

    def _draw_beam(self):
        """Draw the laser beam visual."""
        self.image.fill((0, 0, 0, 0))

        center_x = (self.beam_width + 10) // 2

        # Beam color based on type
        if self.is_roving:
            core_color = (255, 200, 200)
            beam_color = (255, 50, 50)
            glow_color = (255, 100, 100, 100)
        else:
            core_color = (200, 200, 255)
            beam_color = (100, 100, 255)
            glow_color = (150, 150, 255, 100)

        # Draw outer glow
        pygame.draw.rect(self.image, glow_color,
                         (center_x - self.beam_width - 2, 0,
                          self.beam_width * 2 + 4, self.beam_height))

        # Draw main beam
        pygame.draw.rect(self.image, beam_color,
                         (center_x - self.beam_width // 2, 0,
                          self.beam_width, self.beam_height))

        # Draw bright core
        pygame.draw.rect(self.image, core_color,
                         (center_x - 1, 0, 2, self.beam_height))

    def update(self):
        """Update beam animation."""
        self.frame += 1

        # Update damage cooldown
        if self.damage_cooldown > 0:
            self.damage_cooldown -= 1

        # Redraw with flicker effect
        if self.frame % 3 == 0:
            self._draw_beam()

    def is_damaging(self):
        """Check if beam can deal damage."""
        return self.damage_cooldown <= 0

    def apply_damage(self):
        """Start damage cooldown after dealing damage."""
        self.damage_cooldown = self.damage_cooldown_max

    def get_damage_rect(self):
        """Get the hitbox for collision detection."""
        # Slightly narrower hitbox than visual
        return pygame.Rect(
            self.rect.centerx - self.beam_width // 2,
            self.rect.top,
            self.beam_width,
            self.beam_height
        )


class LaserPortManager:
    """Manages all laser ports in the game based on wave number."""

    def __init__(self):
        self.ports = pygame.sprite.Group()
        self.beams = pygame.sprite.Group()
        self.wave = 1

    def setup_for_wave(self, wave_number):
        """Set up laser ports for the given wave number."""
        self.wave = wave_number
        self.ports.empty()
        self.beams.empty()

        # Calculate number of normal lasers (1 per 10 waves, max 10)
        num_normal = min((wave_number - 1) // 10 + 1, 10) if wave_number >= 1 else 0

        # Calculate number of roving lasers (waves 101+, 1 per 10 waves, max 10)
        num_roving = 0
        if wave_number >= 101:
            num_roving = min((wave_number - 101) // 10 + 1, 10)

        # Spawn laser ports spread across the screen
        total_ports = num_normal + num_roving
        if total_ports == 0:
            return

        # Distribute ports evenly
        spacing = SCREEN_WIDTH // (total_ports + 1)

        port_positions = []
        for i in range(total_ports):
            x = spacing * (i + 1) - LASER_PORT_WIDTH // 2
            # Add some randomness
            x += random.randint(-30, 30)
            x = max(0, min(x, SCREEN_WIDTH - LASER_PORT_WIDTH))
            port_positions.append(x)

        # Shuffle and assign types
        random.shuffle(port_positions)

        for i, x in enumerate(port_positions):
            is_roving = i < num_roving
            port = LaserPort(x, is_roving)
            self.ports.add(port)

    def update(self):
        """Update all laser ports and their beams."""
        self.ports.update()

        # Collect active beams
        self.beams.empty()
        for port in self.ports:
            beam = port.get_beam()
            if beam:
                self.beams.add(beam)
                beam.update()

    def draw(self, screen):
        """Draw all laser ports and beams."""
        # Draw beams first (behind ports)
        self.beams.draw(screen)
        # Draw ports
        self.ports.draw(screen)

    def check_player_collision(self, player):
        """Check if player is hit by any laser beam. Returns damage or 0."""
        for beam in self.beams:
            if beam.is_damaging():
                damage_rect = beam.get_damage_rect()
                if damage_rect and damage_rect.colliderect(player.rect):
                    beam.apply_damage()
                    return LASER_DAMAGE
        return 0

    def get_save_data(self):
        """Return data for saving."""
        return {
            'wave': self.wave,
            'ports': [
                {
                    'x': port.rect.x,
                    'is_roving': port.is_roving,
                    'state': port.state,
                    'fire_timer': port.fire_timer,
                    'direction': port.direction
                }
                for port in self.ports
            ]
        }

    def load_save_data(self, data):
        """Load saved state."""
        self.wave = data.get('wave', 1)
        self.ports.empty()
        self.beams.empty()

        for port_data in data.get('ports', []):
            port = LaserPort(port_data['x'], port_data['is_roving'])
            port.state = port_data.get('state', 'idle')
            port.fire_timer = port_data.get('fire_timer', LASER_MIN_INTERVAL)
            port.direction = port_data.get('direction', 1)
            self.ports.add(port)
