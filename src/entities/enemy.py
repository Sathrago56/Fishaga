"""Enemy ship entity."""
import pygame
import math
import random
from src.config import ENEMY_WIDTH, ENEMY_HEIGHT, ENEMY_SPEED, SCREEN_WIDTH, SCREEN_HEIGHT

# Enemy type constants
ENEMY_BASIC = "basic"
ENEMY_ZIGZAG = "zigzag"
ENEMY_TANK = "tank"
ENEMY_FAST = "fast"
ENEMY_DIVER = "diver"

# Enemy configurations
# Drop chances reduced to make upgrades less common
ENEMY_CONFIGS = {
    ENEMY_BASIC: {
        'color': (255, 0, 0),       # Red
        'health': 1,
        'damage': 1,
        'speed_mult': 1.0,
        'drop_chance': 0.03,        # Reduced from 0.1 (3% instead of 10%)
        'score': 100
    },
    ENEMY_ZIGZAG: {
        'color': (255, 165, 0),     # Orange
        'health': 1,
        'damage': 1,
        'speed_mult': 1.2,
        'drop_chance': 0.05,        # Reduced from 0.15 (5% instead of 15%)
        'score': 150
    },
    ENEMY_TANK: {
        'color': (128, 128, 128),   # Gray
        'health': 5,                # Increased from 3 - tanks are much tougher
        'damage': 2,
        'speed_mult': 0.6,
        'drop_chance': 0.10,        # Reduced from 0.25 (10% instead of 25%)
        'score': 400                # Increased score to match higher health
    },
    ENEMY_FAST: {
        'color': (0, 255, 255),     # Cyan
        'health': 1,
        'damage': 1,
        'speed_mult': 2.0,
        'drop_chance': 0.06,        # Reduced from 0.2 (6% instead of 20%)
        'score': 200
    },
    ENEMY_DIVER: {
        'color': (255, 0, 255),     # Magenta
        'health': 2,
        'damage': 2,
        'speed_mult': 1.0,
        'drop_chance': 0.08,        # Reduced from 0.3 (8% instead of 30%)
        'score': 250
    }
}


class Enemy(pygame.sprite.Sprite):
    """An enemy ship."""

    def __init__(self, x, y, image=None, enemy_type=ENEMY_BASIC, wave_number=1):
        super().__init__()
        self.enemy_type = enemy_type
        self.wave_number = wave_number
        config = ENEMY_CONFIGS.get(enemy_type, ENEMY_CONFIGS[ENEMY_BASIC])

        # Stats from config
        self.health = config['health']
        self.max_health = config['health']
        self.damage = config['damage']
        self.speed_mult = config['speed_mult']
        self.drop_chance = config['drop_chance']
        self.score_value = config['score']

        # Create image
        if image and enemy_type == ENEMY_BASIC:
            self.image = pygame.transform.scale(image, (ENEMY_WIDTH, ENEMY_HEIGHT))
        else:
            self._create_type_image(config['color'])

        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.speed = ENEMY_SPEED
        self.direction = 1  # 1 = right, -1 = left

        # Type-specific movement vars
        self.zigzag_timer = 0
        self.zigzag_amplitude = 30
        self.start_y = y  # Base y position for zigzag oscillation
        self.dive_triggered = False
        self.dive_speed = 5
        self.dive_count = 0  # Track number of dives to prevent infinite diving

        # Entry animation state
        self.entering = False
        self.target_y = y
        self.entry_speed = 3  # Speed for entering the screen

        # Attack system for triangle (zigzag) enemies
        self.attack_timer = 0
        self.attack_cooldown = 120 + random.randint(0, 60)  # 2-3 seconds between attacks
        self.can_attack = (enemy_type == ENEMY_ZIGZAG)  # Only zigzag enemies can attack

    def _create_type_image(self, color):
        """Create a visual image based on enemy type."""
        width = ENEMY_WIDTH
        height = ENEMY_HEIGHT

        if self.enemy_type == ENEMY_TANK:
            # Tank size scales with wave number
            # Start at 1.3x, max at 2.5x (enough for 5 tanks to nearly fill screen with tiny gaps)
            # SCREEN_WIDTH is 800, so 5 tanks at max size = 5 * 100 = 500, leaving 300 for gaps and margins
            scale_factor = 1.3 + min((self.wave_number - 3) * 0.05, 1.2)  # 1.3 to 2.5
            width = int(ENEMY_WIDTH * scale_factor)
            height = int(ENEMY_HEIGHT * (scale_factor * 0.9))

        self.image = pygame.Surface((width, height), pygame.SRCALPHA)

        if self.enemy_type == ENEMY_BASIC:
            pygame.draw.rect(self.image, color, (0, 0, width, height))
        elif self.enemy_type == ENEMY_ZIGZAG:
            # Triangle shape
            points = [(width // 2, 0), (0, height), (width, height)]
            pygame.draw.polygon(self.image, color, points)
        elif self.enemy_type == ENEMY_TANK:
            # Larger rectangle with border
            pygame.draw.rect(self.image, color, (0, 0, width, height))
            pygame.draw.rect(self.image, (200, 200, 200), (0, 0, width, height), 3)
        elif self.enemy_type == ENEMY_FAST:
            # Smaller, sleek shape
            points = [(width // 2, 0), (0, height), (width // 2, height - 5), (width, height)]
            pygame.draw.polygon(self.image, color, points)
        elif self.enemy_type == ENEMY_DIVER:
            # Diamond shape
            points = [(width // 2, 0), (0, height // 2), (width // 2, height), (width, height // 2)]
            pygame.draw.polygon(self.image, color, points)

    def update(self):
        """Move enemy based on type behavior."""
        # Handle entry animation - enemies descend from top of screen
        if self.entering:
            self.rect.y += self.entry_speed
            if self.rect.y >= self.target_y:
                self.rect.y = self.target_y
                self.entering = False
                # Update start_y for zigzag enemies after entry
                if self.enemy_type == ENEMY_ZIGZAG:
                    self.start_y = self.rect.y
            return  # Skip normal movement during entry

        if self.enemy_type == ENEMY_ZIGZAG:
            # Zigzag movement - oscillate around current position while moving horizontally
            self.zigzag_timer += 0.1
            offset = math.sin(self.zigzag_timer) * self.zigzag_amplitude
            # Move horizontally at normal speed, oscillate perpendicular to movement
            self.rect.x += self.speed * self.direction * self.speed_mult
            # Apply zigzag offset relative to base y position
            self.rect.y = self.start_y + offset
        elif self.enemy_type == ENEMY_DIVER and self.dive_triggered:
            # Dive toward bottom - use dive_speed directly, not affected by speed_mult
            # to prevent erratic speed increases
            self.rect.y += self.dive_speed
        else:
            # Standard horizontal movement
            self.rect.x += self.speed * self.direction * self.speed_mult

        # Update attack timer for enemies that can attack
        if self.can_attack:
            self.attack_timer += 1

        # Wraparound: if enemy reaches bottom, reappear at top
        if self.rect.top >= SCREEN_HEIGHT:
            self.rect.bottom = 0
            # Reset start_y for zigzag enemies at new position
            if self.enemy_type == ENEMY_ZIGZAG:
                self.start_y = self.rect.y
                self.zigzag_timer = 0
            # Reset dive state for diver enemies
            if self.enemy_type == ENEMY_DIVER:
                self.dive_triggered = False
                self.dive_count = 0  # Reset dive count on wraparound

    def should_attack(self):
        """Check if enemy should fire a projectile."""
        if not self.can_attack or self.entering:
            return False
        return self.attack_timer >= self.attack_cooldown

    def get_projectile(self, player_x, player_y):
        """Get projectile parameters for this enemy's attack. Returns dict with projectile data."""
        if not self.should_attack():
            return None

        self.attack_timer = 0
        self.attack_cooldown = 120 + random.randint(0, 60)  # Reset with some randomness

        # Triangle (zigzag) enemies fire aimed shots
        return {
            'x': self.rect.centerx,
            'y': self.rect.bottom,
            'target_x': player_x,
            'target_y': player_y,
            'speed': 4,
            'color': (255, 165, 0)  # Orange - matches zigzag enemy color
        }

    def reverse_direction(self, drop_amount):
        """Reverse horizontal direction and drop down."""
        self.direction *= -1
        # Only drop down if not already diving
        if not (self.enemy_type == ENEMY_DIVER and self.dive_triggered):
            self.rect.y += drop_amount

        # Update start_y for zigzag enemies (base y position for oscillation)
        if self.enemy_type == ENEMY_ZIGZAG:
            self.start_y = self.rect.y
            self.zigzag_timer = 0

        # Trigger dive for diver enemies at certain depth (limited dives per wraparound)
        if self.enemy_type == ENEMY_DIVER and not self.dive_triggered and self.rect.y > SCREEN_HEIGHT // 3:
            if self.dive_count < 1:  # Only allow one dive per pass through screen
                self.dive_triggered = True
                self.dive_count += 1

    def take_damage(self, amount=1):
        """Take damage. Returns True if enemy is destroyed."""
        self.health -= amount
        return self.health <= 0

    def should_drop_upgrade(self):
        """Check if this enemy should drop an upgrade."""
        return random.random() < self.drop_chance

    def get_save_data(self):
        """Return data for saving."""
        return {
            "x": self.rect.x,
            "y": self.rect.y,
            "direction": self.direction,
            "enemy_type": self.enemy_type,
            "health": self.health,
            "max_health": self.max_health,
            "wave_number": self.wave_number
        }


def create_enemy_wave(wave_number, base_speed, image=None):
    """Create a varied wave of enemies based on wave number.

    Enemies spawn above the screen and move down to their starting positions.
    Tank enemies are placed in the front row (row 0) when they spawn.
    Tank count and width scales with wave number.
    """
    enemies = []
    rows = 4
    cols = 8
    start_x = 50
    # Spawn enemies above the screen (negative y)
    # They will move down during initial entry
    start_y = -rows * 60 - 20  # Start above screen
    target_y = 50  # Where they should end up
    padding = 60

    # Health scaling: enemies get 10% more health per wave (compounding)
    health_multiplier = 1.0 + (wave_number - 1) * 0.1

    # Calculate number of tanks for this wave (scales with wave number)
    # Start with 2 tanks at wave 3, gradually increase up to 5 (full front row)
    tanks_in_front = 0
    if wave_number >= 3:
        tanks_in_front = min(2 + (wave_number - 3) // 5, 5)  # 2 at wave 3, +1 every 5 waves, max 5

    # Calculate which columns get tanks (spread evenly across front)
    tank_columns = []
    if tanks_in_front > 0:
        spacing = cols // (tanks_in_front + 1)
        for i in range(tanks_in_front):
            tank_columns.append(spacing * (i + 1))

    for row in range(rows):
        for col in range(cols):
            x = start_x + col * padding
            y = start_y + row * padding

            # Determine enemy type based on position and wave
            enemy_type = ENEMY_BASIC

            if wave_number >= 2:
                # Introduce zigzag enemies - place in back rows
                if row >= 2 and col % 3 == 0:
                    enemy_type = ENEMY_ZIGZAG

            if wave_number >= 3:
                # Introduce tank enemies - place at the FRONT (row 0) for defense
                # Number scales with wave
                if row == 0 and col in tank_columns:
                    enemy_type = ENEMY_TANK

            if wave_number >= 4:
                # Introduce fast enemies - middle rows (but not where tanks would be)
                if row == 1 and col % 2 == 0:
                    enemy_type = ENEMY_FAST

            if wave_number >= 5:
                # Introduce diver enemies - back rows
                if row == 3 and col % 3 == 2:
                    enemy_type = ENEMY_DIVER

            enemy = Enemy(x, y, image, enemy_type, wave_number)
            enemy.speed = base_speed
            # Scale health by wave number
            enemy.health = max(1, int(enemy.max_health * health_multiplier))
            enemy.max_health = enemy.health
            # Store target y for entry animation
            enemy.target_y = target_y + row * padding
            enemy.entering = True  # Flag to track entry state
            enemies.append(enemy)

    return enemies
