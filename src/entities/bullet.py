"""Bullet entity."""
import pygame
import math
import random
from src.config import (
    BULLET_SPEED, BULLET_WIDTH, BULLET_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT,
    SEEKER_MISSILE_DAMAGE, SEEKER_MISSILE_SPLASH_DAMAGE, SEEKER_MISSILE_SPLASH_RADIUS,
    PLASMA_LASER_DAMAGE
)

# Explosion animation settings
EXPLOSION_COLORS = [
    (255, 255, 100),   # Yellow
    (255, 200, 50),    # Orange-yellow
    (255, 150, 50),    # Orange
    (255, 100, 50),    # Red-orange
    (255, 50, 50),     # Red
]
EXPLOSION_DURATION = 15  # Frames
EXPLOSION_PARTICLE_COUNT = 8


class Explosion(pygame.sprite.Sprite):
    """A visual explosion effect when bullets hit enemies."""

    def __init__(self, x, y, size="small"):
        super().__init__()

        # Size affects explosion radius, particle count, and duration
        if size == "tank":
            self.max_radius = 50  # Large explosion for tanks
            self.particle_count = 20
            self.max_frames = 25  # Longer duration for tank explosion
        elif size == "large":
            self.max_radius = 30
            self.particle_count = 12
            self.max_frames = EXPLOSION_DURATION
        else:  # small
            self.max_radius = 15
            self.particle_count = EXPLOSION_PARTICLE_COUNT
            self.max_frames = EXPLOSION_DURATION

        self.x = x
        self.y = y
        self.frame = 0

        # Create particles with random velocities
        self.particles = []
        for _ in range(self.particle_count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 5)
            self.particles.append({
                'x': 0,
                'y': 0,
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'color_index': random.randint(0, len(EXPLOSION_COLORS) - 1),
                'size': random.randint(2, 5)
            })

        # Create initial image
        self.image = pygame.Surface((self.max_radius * 2, self.max_radius * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        self._draw_explosion()

    def _draw_explosion(self):
        """Draw the current explosion frame."""
        self.image.fill((0, 0, 0, 0))  # Clear with transparency

        # Calculate fade factor (1.0 -> 0.0)
        progress = self.frame / self.max_frames
        alpha = int(255 * (1 - progress))

        # Draw central flash (larger at start, smaller at end)
        flash_radius = int(self.max_radius * 0.5 * (1 - progress * 0.5))
        if flash_radius > 0:
            flash_color = (*EXPLOSION_COLORS[0][:3], alpha // 2)
            pygame.draw.circle(
                self.image,
                flash_color,
                (self.max_radius, self.max_radius),
                flash_radius
            )

        # Draw particles
        for particle in self.particles:
            px = self.max_radius + particle['x']
            py = self.max_radius + particle['y']

            # Get color with fade
            color = EXPLOSION_COLORS[particle['color_index']]
            particle_alpha = max(0, alpha - 50)
            particle_color = (*color[:3], particle_alpha)

            # Particle shrinks over time
            size = max(1, int(particle['size'] * (1 - progress * 0.7)))

            pygame.draw.circle(
                self.image,
                particle_color,
                (int(px), int(py)),
                size
            )

    def update(self):
        """Update explosion animation."""
        self.frame += 1

        # Update particle positions
        for particle in self.particles:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            # Slow down particles
            particle['vx'] *= 0.92
            particle['vy'] *= 0.92

        # Redraw
        self._draw_explosion()

        # Remove when animation complete
        if self.frame >= self.max_frames:
            self.kill()


# Boss death explosion colors - more dramatic color palette
BOSS_EXPLOSION_COLORS = [
    (255, 255, 255),   # White flash
    (255, 255, 150),   # Bright yellow
    (255, 200, 50),    # Gold
    (255, 150, 0),     # Orange
    (255, 100, 50),    # Red-orange
    (255, 50, 50),     # Red
    (200, 0, 100),     # Magenta
    (150, 50, 200),    # Purple
]


class BossDeathExplosion(pygame.sprite.Sprite):
    """A dramatic multi-stage explosion effect for boss death."""

    def __init__(self, x, y, boss_color=(255, 100, 100)):
        super().__init__()

        self.center_x = x
        self.center_y = y
        self.boss_color = boss_color
        self.frame = 0
        self.max_frames = 60  # Longer duration for dramatic effect

        # Image size to contain the full explosion
        self.max_radius = 150
        self.image = pygame.Surface((self.max_radius * 2, self.max_radius * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))

        # Multi-stage explosion particles
        self.particles = []
        self.shockwave_radius = 0
        self.flash_alpha = 255

        # Create initial burst of particles
        self._spawn_particles(30, speed_range=(3, 8), size_range=(4, 10))

        # Ring expansion particles
        self.ring_particles = []
        for i in range(16):
            angle = (i / 16) * 2 * math.pi
            self.ring_particles.append({
                'angle': angle,
                'radius': 10,
                'speed': 4,
                'size': 6,
                'color_index': random.randint(0, len(BOSS_EXPLOSION_COLORS) - 1)
            })

        # Secondary explosions (delayed)
        self.secondary_explosions = [
            {'delay': 10, 'offset_x': 30, 'offset_y': -20, 'spawned': False},
            {'delay': 15, 'offset_x': -25, 'offset_y': 25, 'spawned': False},
            {'delay': 20, 'offset_x': 35, 'offset_y': 30, 'spawned': False},
            {'delay': 25, 'offset_x': -40, 'offset_y': -15, 'spawned': False},
        ]

    def _spawn_particles(self, count, speed_range=(2, 5), size_range=(2, 5), offset=(0, 0)):
        """Spawn a burst of particles."""
        for _ in range(count):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(*speed_range)
            self.particles.append({
                'x': offset[0],
                'y': offset[1],
                'vx': math.cos(angle) * speed,
                'vy': math.sin(angle) * speed,
                'color_index': random.randint(0, len(BOSS_EXPLOSION_COLORS) - 1),
                'size': random.randint(*size_range),
                'life': random.randint(30, 50)
            })

    def update(self):
        """Update the boss death explosion animation."""
        self.frame += 1

        # Spawn secondary explosions
        for explosion in self.secondary_explosions:
            if self.frame >= explosion['delay'] and not explosion['spawned']:
                explosion['spawned'] = True
                self._spawn_particles(
                    15,
                    speed_range=(2, 6),
                    size_range=(3, 7),
                    offset=(explosion['offset_x'], explosion['offset_y'])
                )

        # Update particles
        for particle in self.particles[:]:
            particle['x'] += particle['vx']
            particle['y'] += particle['vy']
            particle['vx'] *= 0.95
            particle['vy'] *= 0.95
            particle['life'] -= 1
            if particle['life'] <= 0:
                self.particles.remove(particle)

        # Update ring particles
        for ring_p in self.ring_particles:
            ring_p['radius'] += ring_p['speed']
            ring_p['speed'] *= 0.98

        # Update shockwave
        if self.frame < 30:
            self.shockwave_radius = self.frame * 5

        # Update flash
        self.flash_alpha = max(0, 255 - self.frame * 8)

        # Redraw
        self._draw_explosion()

        # Remove when complete
        if self.frame >= self.max_frames:
            self.kill()

    def _draw_explosion(self):
        """Draw the current frame of the boss death explosion."""
        self.image.fill((0, 0, 0, 0))  # Clear with transparency
        center = self.max_radius

        progress = self.frame / self.max_frames

        # Draw shockwave ring
        if self.shockwave_radius > 0 and self.shockwave_radius < self.max_radius:
            shockwave_alpha = max(0, int(150 * (1 - progress * 1.5)))
            if shockwave_alpha > 0:
                pygame.draw.circle(
                    self.image,
                    (*self.boss_color[:3], shockwave_alpha),
                    (center, center),
                    int(self.shockwave_radius),
                    max(1, int(8 * (1 - progress)))
                )

        # Draw central flash
        if self.flash_alpha > 0:
            flash_size = int(40 * (1 - progress * 0.5))
            if flash_size > 0:
                pygame.draw.circle(
                    self.image,
                    (255, 255, 255, self.flash_alpha),
                    (center, center),
                    flash_size
                )
                # Inner glow
                pygame.draw.circle(
                    self.image,
                    (255, 255, 200, min(255, self.flash_alpha)),
                    (center, center),
                    max(1, flash_size // 2)
                )

        # Draw ring particles
        ring_alpha = max(0, int(200 * (1 - progress)))
        for ring_p in self.ring_particles:
            if ring_p['radius'] < self.max_radius:
                px = center + math.cos(ring_p['angle']) * ring_p['radius']
                py = center + math.sin(ring_p['angle']) * ring_p['radius']
                color = BOSS_EXPLOSION_COLORS[ring_p['color_index']]
                size = max(1, int(ring_p['size'] * (1 - progress * 0.5)))
                pygame.draw.circle(
                    self.image,
                    (*color[:3], ring_alpha),
                    (int(px), int(py)),
                    size
                )

        # Draw scattered particles
        for particle in self.particles:
            px = center + particle['x']
            py = center + particle['y']

            if 0 <= px < self.max_radius * 2 and 0 <= py < self.max_radius * 2:
                color = BOSS_EXPLOSION_COLORS[particle['color_index']]
                life_ratio = particle['life'] / 50
                particle_alpha = int(255 * life_ratio)
                size = max(1, int(particle['size'] * life_ratio))

                pygame.draw.circle(
                    self.image,
                    (*color[:3], particle_alpha),
                    (int(px), int(py)),
                    size
                )

        # Draw debris/sparks
        if self.frame < 40:
            spark_count = max(0, 10 - self.frame // 4)
            for _ in range(spark_count):
                angle = random.uniform(0, 2 * math.pi)
                dist = random.uniform(10, self.shockwave_radius * 0.8) if self.shockwave_radius > 10 else random.uniform(5, 20)
                sx = center + math.cos(angle) * dist
                sy = center + math.sin(angle) * dist
                if 0 <= sx < self.max_radius * 2 and 0 <= sy < self.max_radius * 2:
                    spark_alpha = random.randint(100, 255)
                    pygame.draw.circle(
                        self.image,
                        (255, 255, 200, spark_alpha),
                        (int(sx), int(sy)),
                        random.randint(1, 3)
                    )


class Bullet(pygame.sprite.Sprite):
    """A bullet fired by the player."""

    def __init__(self, x, y, image=None, piercing_level=0, damage=1):
        super().__init__()
        if image:
            self.image = pygame.transform.scale(image, (BULLET_WIDTH, BULLET_HEIGHT))
        else:
            self.image = pygame.Surface((BULLET_WIDTH, BULLET_HEIGHT))
            self.image.fill((255, 255, 0))  # Yellow placeholder
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y
        self.speed = BULLET_SPEED
        # Damage per hit (can be modified by ship type and upgrades)
        self.damage = damage
        # Track enemies already hit by this bullet (for piercing)
        self.enemies_hit = set()
        # Piercing level determines how many additional enemies bullet can pass through
        # Level 1 = pierce 1 extra enemy, Level 2 = pierce 2 extra enemies, etc.
        self.piercing_level = piercing_level
        self.enemies_pierced = 0  # Count of enemies actually pierced

    def has_hit_enemy(self, enemy):
        """Check if this bullet has already hit the given enemy."""
        return id(enemy) in self.enemies_hit

    def mark_enemy_hit(self, enemy):
        """Mark an enemy as having been hit by this bullet."""
        self.enemies_hit.add(id(enemy))

    def can_pierce(self):
        """Check if bullet can still pierce through more enemies."""
        return self.enemies_pierced < self.piercing_level

    def record_pierce(self):
        """Record that bullet pierced through an enemy."""
        self.enemies_pierced += 1

    def update(self):
        """Move bullet upward."""
        self.rect.y -= self.speed
        # Remove if off screen
        if self.rect.bottom < 0:
            self.kill()


class BossProjectile(pygame.sprite.Sprite):
    """A projectile fired by the boss."""

    def __init__(self, x, y, target_x, target_y, speed=6, color=(255, 0, 0)):
        super().__init__()
        self.image = pygame.Surface((10, 10))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y

        # Calculate direction to target
        dx = target_x - x
        dy = target_y - y
        distance = math.sqrt(dx * dx + dy * dy)
        if distance > 0:
            self.vx = (dx / distance) * speed
            self.vy = (dy / distance) * speed
        else:
            self.vx = 0
            self.vy = speed

    def update(self):
        """Move projectile toward target direction."""
        self.rect.x += self.vx
        self.rect.y += self.vy
        # Remove if off screen
        if (self.rect.top > SCREEN_HEIGHT or self.rect.bottom < 0 or
                self.rect.left > SCREEN_WIDTH or self.rect.right < 0):
            self.kill()


class SpreadProjectile(pygame.sprite.Sprite):
    """A projectile that moves in a fixed direction (for spread attacks)."""

    def __init__(self, x, y, angle, speed=5, color=(255, 128, 0)):
        super().__init__()
        self.image = pygame.Surface((8, 8))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y

        # Calculate velocity from angle
        self.vx = math.cos(math.radians(angle)) * speed
        self.vy = math.sin(math.radians(angle)) * speed

    def update(self):
        """Move projectile in fixed direction."""
        self.rect.x += self.vx
        self.rect.y += self.vy
        # Remove if off screen
        if (self.rect.top > SCREEN_HEIGHT or self.rect.bottom < 0 or
                self.rect.left > SCREEN_WIDTH or self.rect.right < 0):
            self.kill()


class LaserBeam(pygame.sprite.Sprite):
    """A wide laser beam that sweeps across the screen."""

    def __init__(self, x, y, width=60, color=(255, 50, 50)):
        super().__init__()
        self.beam_width = width
        self.beam_height = SCREEN_HEIGHT
        self.color = color
        self.x = x
        self.y = y

        # Laser phases: warning, active, fade
        self.phase = "warning"
        self.frame = 0
        self.warning_duration = 30  # Frames to show warning line
        self.active_duration = 40   # Frames beam is active
        self.fade_duration = 15     # Frames to fade out

        # Damage cooldown to prevent insane damage per frame
        self.damage_cooldown = 0
        self.damage_cooldown_max = 20  # Frames between damage ticks (about 3 damage ticks per laser)

        # Create image
        self.image = pygame.Surface((self.beam_width, self.beam_height), pygame.SRCALPHA)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.top = y

        self._draw_beam()

    def _draw_beam(self):
        """Draw the current beam state."""
        self.image.fill((0, 0, 0, 0))

        if self.phase == "warning":
            # Thin warning line that pulses
            pulse = abs(math.sin(self.frame * 0.3)) * 0.5 + 0.5
            alpha = int(100 + 100 * pulse)
            line_width = 4
            center_x = self.beam_width // 2
            pygame.draw.rect(
                self.image,
                (*self.color[:3], alpha),
                (center_x - line_width // 2, 0, line_width, self.beam_height)
            )
            # Edge markers
            for i in range(0, self.beam_height, 40):
                pygame.draw.rect(
                    self.image,
                    (*self.color[:3], alpha // 2),
                    (0, i, self.beam_width, 2)
                )

        elif self.phase == "active":
            # Full beam with gradient edges
            progress = self.frame / self.active_duration
            alpha = 200

            # Core of beam (brightest)
            core_width = self.beam_width // 2
            core_x = (self.beam_width - core_width) // 2
            pygame.draw.rect(
                self.image,
                (255, 255, 255, alpha),
                (core_x, 0, core_width, self.beam_height)
            )

            # Main beam body
            pygame.draw.rect(
                self.image,
                (*self.color[:3], alpha),
                (0, 0, self.beam_width, self.beam_height)
            )

            # Glow edges
            edge_alpha = alpha // 2
            pygame.draw.rect(
                self.image,
                (*self.color[:3], edge_alpha),
                (-10, 0, 10, self.beam_height)
            )
            pygame.draw.rect(
                self.image,
                (*self.color[:3], edge_alpha),
                (self.beam_width, 0, 10, self.beam_height)
            )

        elif self.phase == "fade":
            # Fading out
            progress = self.frame / self.fade_duration
            alpha = int(200 * (1 - progress))
            if alpha > 0:
                pygame.draw.rect(
                    self.image,
                    (*self.color[:3], alpha),
                    (0, 0, self.beam_width, self.beam_height)
                )

    def update(self):
        """Update laser beam animation."""
        self.frame += 1

        # Update damage cooldown
        if self.damage_cooldown > 0:
            self.damage_cooldown -= 1

        if self.phase == "warning":
            if self.frame >= self.warning_duration:
                self.phase = "active"
                self.frame = 0
        elif self.phase == "active":
            if self.frame >= self.active_duration:
                self.phase = "fade"
                self.frame = 0
        elif self.phase == "fade":
            if self.frame >= self.fade_duration:
                self.kill()
                return

        self._draw_beam()

    def is_damaging(self):
        """Check if the laser is currently dealing damage (phase is active and cooldown is ready)."""
        return self.phase == "active" and self.damage_cooldown <= 0

    def apply_damage(self):
        """Call this when damage is applied to start the cooldown."""
        self.damage_cooldown = self.damage_cooldown_max

    def get_damage_rect(self):
        """Get the hitbox for damage detection."""
        if self.phase == "active":
            return self.rect
        return None


class HomingProjectile(pygame.sprite.Sprite):
    """A projectile that tracks and homes in on the player."""

    def __init__(self, x, y, target_x, target_y, speed=4, color=(200, 50, 255)):
        super().__init__()
        self.color = color
        self.image = pygame.Surface((12, 12), pygame.SRCALPHA)
        self._draw_projectile()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y

        self.speed = speed
        self.turn_rate = 0.08  # How fast it can turn (radians per frame)
        self.lifetime = 180  # Frames before projectile expires (3 seconds at 60fps)

        # Initial direction toward target
        dx = target_x - x
        dy = target_y - y
        self.angle = math.atan2(dy, dx)

        # Velocity based on angle
        self.vx = math.cos(self.angle) * self.speed
        self.vy = math.sin(self.angle) * self.speed

    def _draw_projectile(self):
        """Draw the homing projectile with a glowing effect."""
        self.image.fill((0, 0, 0, 0))
        # Outer glow
        pygame.draw.circle(self.image, (*self.color[:3], 100), (6, 6), 6)
        # Inner core
        pygame.draw.circle(self.image, self.color, (6, 6), 4)
        # Bright center
        pygame.draw.circle(self.image, (255, 200, 255), (6, 6), 2)

    def update(self, player_rect=None):
        """Move projectile, homing toward player if provided."""
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()
            return

        # If player position is provided, home toward them
        if player_rect is not None:
            # Calculate desired angle to player
            dx = player_rect.centerx - self.rect.centerx
            dy = player_rect.centery - self.rect.centery
            target_angle = math.atan2(dy, dx)

            # Calculate angle difference
            angle_diff = target_angle - self.angle

            # Normalize angle difference to -pi to pi
            while angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            while angle_diff < -math.pi:
                angle_diff += 2 * math.pi

            # Apply turn rate limit
            if abs(angle_diff) <= self.turn_rate:
                self.angle = target_angle
            elif angle_diff > 0:
                self.angle += self.turn_rate
            else:
                self.angle -= self.turn_rate

            # Update velocity based on new angle
            self.vx = math.cos(self.angle) * self.speed
            self.vy = math.sin(self.angle) * self.speed

        # Move projectile
        self.rect.x += self.vx
        self.rect.y += self.vy

        # Remove if off screen
        if (self.rect.top > SCREEN_HEIGHT or self.rect.bottom < 0 or
                self.rect.left > SCREEN_WIDTH or self.rect.right < 0):
            self.kill()


class SeekerMissile(pygame.sprite.Sprite):
    """A homing missile fired by the player that seeks enemies."""

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((12, 20), pygame.SRCALPHA)
        self._draw_missile()
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.bottom = y

        self.speed = 6
        self.turn_rate = 0.15  # Faster turning than boss homing projectiles
        self.angle = -math.pi / 2  # Start pointing up
        self.vx = 0
        self.vy = -self.speed

        self.target = None
        self.lifetime = 300  # 5 seconds
        self.damage = SEEKER_MISSILE_DAMAGE
        self.splash_damage = SEEKER_MISSILE_SPLASH_DAMAGE
        self.splash_radius = SEEKER_MISSILE_SPLASH_RADIUS

        # Trail particles
        self.trail = []

    def _draw_missile(self):
        """Draw the missile sprite."""
        self.image.fill((0, 0, 0, 0))
        # Missile body (orange)
        pygame.draw.polygon(self.image, (255, 150, 50), [
            (6, 0),    # Nose
            (2, 8),    # Left shoulder
            (2, 18),   # Left tail
            (10, 18),  # Right tail
            (10, 8),   # Right shoulder
        ])
        # Fins
        pygame.draw.polygon(self.image, (200, 100, 50), [
            (0, 14), (2, 10), (2, 18)
        ])
        pygame.draw.polygon(self.image, (200, 100, 50), [
            (12, 14), (10, 10), (10, 18)
        ])
        # Engine glow
        pygame.draw.circle(self.image, (255, 200, 100), (6, 16), 3)

    def find_target(self, enemies):
        """Find the nearest enemy to home in on."""
        if not enemies:
            return None

        nearest = None
        nearest_dist = float('inf')

        for enemy in enemies:
            dx = enemy.rect.centerx - self.rect.centerx
            dy = enemy.rect.centery - self.rect.centery
            dist = math.sqrt(dx*dx + dy*dy)
            if dist < nearest_dist:
                nearest_dist = dist
                nearest = enemy

        return nearest

    def update(self, enemies=None):
        """Move missile, homing toward nearest enemy."""
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()
            return

        # Add trail particle
        if random.random() < 0.5:
            self.trail.append({
                'x': self.rect.centerx + random.randint(-2, 2),
                'y': self.rect.bottom,
                'life': 10
            })

        # Update trail
        self.trail = [t for t in self.trail if t['life'] > 0]
        for t in self.trail:
            t['life'] -= 1

        # Find target if we don't have one
        if enemies and (self.target is None or self.target not in enemies):
            self.target = self.find_target(enemies)

        # Home toward target
        if self.target:
            dx = self.target.rect.centerx - self.rect.centerx
            dy = self.target.rect.centery - self.rect.centery
            target_angle = math.atan2(dy, dx)

            # Calculate angle difference
            angle_diff = target_angle - self.angle
            while angle_diff > math.pi:
                angle_diff -= 2 * math.pi
            while angle_diff < -math.pi:
                angle_diff += 2 * math.pi

            # Apply turn rate
            if abs(angle_diff) <= self.turn_rate:
                self.angle = target_angle
            elif angle_diff > 0:
                self.angle += self.turn_rate
            else:
                self.angle -= self.turn_rate

        # Update velocity
        self.vx = math.cos(self.angle) * self.speed
        self.vy = math.sin(self.angle) * self.speed

        # Move
        self.rect.x += self.vx
        self.rect.y += self.vy

        # Remove if off screen
        if (self.rect.bottom < -50 or self.rect.top > SCREEN_HEIGHT + 50 or
                self.rect.right < -50 or self.rect.left > SCREEN_WIDTH + 50):
            self.kill()

    def draw_trail(self, screen):
        """Draw the missile trail."""
        for t in self.trail:
            alpha = int(255 * (t['life'] / 10))
            size = int(3 * (t['life'] / 10))
            if size > 0:
                pygame.draw.circle(screen, (255, 200, 100), (int(t['x']), int(t['y'])), size)


class PlasmaBeam(pygame.sprite.Sprite):
    """Visual representation of the player's plasma laser beam."""

    def __init__(self, player_rect):
        super().__init__()
        self.player_rect = player_rect
        self.beam_width = 8
        self.update_beam()
        self.frame = 0
        self.damage = PLASMA_LASER_DAMAGE

    def update_beam(self):
        """Update beam position and image based on player position."""
        beam_height = self.player_rect.top
        self.image = pygame.Surface((self.beam_width + 10, max(1, beam_height)), pygame.SRCALPHA)
        self._draw_beam(beam_height)
        self.rect = self.image.get_rect()
        self.rect.centerx = self.player_rect.centerx
        self.rect.top = 0

    def _draw_beam(self, height):
        """Draw the plasma beam visual."""
        if height <= 0:
            return
        self.image.fill((0, 0, 0, 0))
        center_x = (self.beam_width + 10) // 2

        # Outer glow (purple)
        pygame.draw.rect(self.image, (200, 50, 200, 80),
                         (center_x - self.beam_width, 0, self.beam_width * 2, height))

        # Main beam (magenta)
        pygame.draw.rect(self.image, (255, 100, 255, 200),
                         (center_x - self.beam_width // 2, 0, self.beam_width, height))

        # Core (white/pink)
        pygame.draw.rect(self.image, (255, 200, 255),
                         (center_x - 1, 0, 2, height))

    def update(self, player_rect=None):
        """Update beam position."""
        if player_rect:
            self.player_rect = player_rect
        self.update_beam()
        self.frame += 1

    def get_damage_rect(self):
        """Get the hitbox for collision detection."""
        return pygame.Rect(
            self.player_rect.centerx - self.beam_width // 2,
            0,
            self.beam_width,
            self.player_rect.top
        )


class RefractorWave(pygame.sprite.Sprite):
    """Visual representation of the refractor wave shield."""

    def __init__(self, player_rect):
        super().__init__()
        self.player_rect = player_rect
        self.radius = 60
        self.image = pygame.Surface((self.radius * 2, self.radius * 2), pygame.SRCALPHA)
        self.frame = 0
        self._draw_wave()
        self.rect = self.image.get_rect()
        self.update_position()

    def _draw_wave(self):
        """Draw the refractor wave visual."""
        self.image.fill((0, 0, 0, 0))

        # Pulsing effect
        pulse = (math.sin(self.frame * 0.2) + 1) / 2
        alpha = int(100 + pulse * 80)

        # Draw arc (half circle in front)
        center = (self.radius, self.radius)

        # Outer glow
        for r in range(self.radius, self.radius - 10, -2):
            a = int(alpha * (r - (self.radius - 10)) / 10)
            pygame.draw.arc(self.image, (100, 200, 255, a),
                            (self.radius - r, self.radius - r, r * 2, r * 2),
                            math.pi, 2 * math.pi, 3)

        # Main arc
        pygame.draw.arc(self.image, (150, 220, 255, alpha),
                        (0, 0, self.radius * 2, self.radius * 2),
                        math.pi, 2 * math.pi, 4)

        # Highlight
        pygame.draw.arc(self.image, (200, 240, 255, min(255, alpha + 50)),
                        (5, 5, self.radius * 2 - 10, self.radius * 2 - 10),
                        math.pi, 2 * math.pi, 2)

    def update_position(self):
        """Update wave position to center on player."""
        self.rect.centerx = self.player_rect.centerx
        self.rect.centery = self.player_rect.centery

    def update(self, player_rect=None):
        """Update wave animation and position."""
        if player_rect:
            self.player_rect = player_rect
        self.frame += 1
        self._draw_wave()
        self.update_position()
