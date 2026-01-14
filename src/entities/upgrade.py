"""Gun upgrade pickup entity."""
import pygame
import random
import math
from src.config import (
    UPGRADE_WIDTH, UPGRADE_HEIGHT, UPGRADE_SPEED,
    UPGRADE_DOUBLE_SHOT, UPGRADE_TRIPLE_SHOT, UPGRADE_RAPID_FIRE,
    SCREEN_HEIGHT, SCREEN_WIDTH, AMMO_DROP_DURATION, AMMO_DROP_CHANCE
)

# Ammo types
AMMO_SEEKER_MISSILE = "ammo_seeker"
AMMO_PLASMA_FUEL = "ammo_plasma"
AMMO_REFRACTOR_CHARGE = "ammo_refractor"

AMMO_TYPES = [AMMO_SEEKER_MISSILE, AMMO_PLASMA_FUEL, AMMO_REFRACTOR_CHARGE]

AMMO_COLORS = {
    AMMO_SEEKER_MISSILE: (255, 150, 50),    # Orange
    AMMO_PLASMA_FUEL: (200, 50, 200),        # Purple
    AMMO_REFRACTOR_CHARGE: (100, 200, 255)   # Light blue
}

AMMO_NAMES = {
    AMMO_SEEKER_MISSILE: "Missile",
    AMMO_PLASMA_FUEL: "Plasma",
    AMMO_REFRACTOR_CHARGE: "Refract"
}


class Upgrade(pygame.sprite.Sprite):
    """A gun upgrade pickup that drops from enemies."""

    UPGRADE_TYPES = [UPGRADE_DOUBLE_SHOT, UPGRADE_TRIPLE_SHOT, UPGRADE_RAPID_FIRE]
    UPGRADE_COLORS = {
        UPGRADE_DOUBLE_SHOT: (0, 255, 255),    # Cyan
        UPGRADE_TRIPLE_SHOT: (255, 165, 0),     # Orange
        UPGRADE_RAPID_FIRE: (255, 0, 255)       # Magenta
    }

    def __init__(self, x, y, upgrade_type=None, image=None):
        super().__init__()
        self.upgrade_type = upgrade_type or random.choice(self.UPGRADE_TYPES)

        if image:
            self.image = pygame.transform.scale(image, (UPGRADE_WIDTH, UPGRADE_HEIGHT))
        else:
            self.image = pygame.Surface((UPGRADE_WIDTH, UPGRADE_HEIGHT), pygame.SRCALPHA)
            color = self.UPGRADE_COLORS.get(self.upgrade_type, (255, 255, 255))
            pygame.draw.rect(self.image, color, (0, 0, UPGRADE_WIDTH, UPGRADE_HEIGHT))
            pygame.draw.rect(self.image, (255, 255, 255), (0, 0, UPGRADE_WIDTH, UPGRADE_HEIGHT), 2)

            # Draw icon based on type
            if self.upgrade_type == UPGRADE_DOUBLE_SHOT:
                pygame.draw.line(self.image, (255, 255, 255), (10, 5), (10, 25), 3)
                pygame.draw.line(self.image, (255, 255, 255), (20, 5), (20, 25), 3)
            elif self.upgrade_type == UPGRADE_TRIPLE_SHOT:
                pygame.draw.line(self.image, (255, 255, 255), (8, 5), (8, 25), 2)
                pygame.draw.line(self.image, (255, 255, 255), (15, 5), (15, 25), 2)
                pygame.draw.line(self.image, (255, 255, 255), (22, 5), (22, 25), 2)
            elif self.upgrade_type == UPGRADE_RAPID_FIRE:
                pygame.draw.polygon(self.image, (255, 255, 255), [(15, 5), (5, 25), (25, 25)])

        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = UPGRADE_SPEED

    def update(self):
        """Move upgrade downward."""
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class AmmoDrop(pygame.sprite.Sprite):
    """An ammo pickup that spawns in the player's area and disappears after a duration."""

    def __init__(self, ammo_type=None):
        super().__init__()
        self.ammo_type = ammo_type or random.choice(AMMO_TYPES)

        # Size
        self.width = 35
        self.height = 35

        # Create image
        self.image = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        self.color = AMMO_COLORS.get(self.ammo_type, (255, 255, 255))
        self._draw_ammo()

        self.rect = self.image.get_rect()

        # Spawn in player's movable area (bottom half of screen)
        margin = 50
        self.rect.x = random.randint(margin, SCREEN_WIDTH - margin - self.width)
        self.rect.y = random.randint(SCREEN_HEIGHT // 2 + margin, SCREEN_HEIGHT - margin - self.height)

        # Duration system
        self.lifetime = AMMO_DROP_DURATION
        self.flash_threshold = 60  # Start flashing in last second

        # Animation
        self.frame = 0
        self.bob_offset = random.uniform(0, 2 * math.pi)

    def _draw_ammo(self):
        """Draw the ammo pickup visual."""
        self.image.fill((0, 0, 0, 0))

        # Draw based on type
        if self.ammo_type == AMMO_SEEKER_MISSILE:
            # Missile shape
            pygame.draw.polygon(self.image, self.color, [
                (self.width // 2, 5),
                (8, 20),
                (8, 28),
                (self.width - 8, 28),
                (self.width - 8, 20)
            ])
            # Fins
            pygame.draw.polygon(self.image, (200, 100, 50), [
                (5, 25), (8, 20), (8, 30)
            ])
            pygame.draw.polygon(self.image, (200, 100, 50), [
                (self.width - 5, 25), (self.width - 8, 20), (self.width - 8, 30)
            ])
        elif self.ammo_type == AMMO_PLASMA_FUEL:
            # Energy cell shape
            pygame.draw.rect(self.image, self.color, (8, 5, self.width - 16, self.height - 10))
            pygame.draw.rect(self.image, (255, 150, 255), (12, 8, self.width - 24, self.height - 16))
            # Lightning bolt
            pygame.draw.polygon(self.image, (255, 255, 255), [
                (self.width // 2 + 3, 10),
                (self.width // 2 - 2, 18),
                (self.width // 2 + 2, 18),
                (self.width // 2 - 3, 26)
            ])
        elif self.ammo_type == AMMO_REFRACTOR_CHARGE:
            # Crystal shape
            center_x = self.width // 2
            center_y = self.height // 2
            pygame.draw.polygon(self.image, self.color, [
                (center_x, 3),
                (self.width - 5, center_y),
                (center_x, self.height - 3),
                (5, center_y)
            ])
            # Inner shine
            pygame.draw.polygon(self.image, (200, 240, 255), [
                (center_x, 8),
                (self.width - 10, center_y),
                (center_x, self.height - 8),
                (10, center_y)
            ])

        # Draw border glow
        pygame.draw.rect(self.image, (255, 255, 255, 100), (0, 0, self.width, self.height), 2)

    def update(self):
        """Update ammo drop animation and lifetime."""
        self.lifetime -= 1
        self.frame += 1

        # Bob up and down
        bob = math.sin(self.frame * 0.1 + self.bob_offset) * 2
        # Store original y if not set
        if not hasattr(self, 'base_y'):
            self.base_y = self.rect.y
        self.rect.y = int(self.base_y + bob)

        # Flash when about to disappear
        if self.lifetime < self.flash_threshold:
            if self.lifetime % 10 < 5:
                self.image.set_alpha(100)
            else:
                self.image.set_alpha(255)

        # Remove when lifetime expires
        if self.lifetime <= 0:
            self.kill()

    @staticmethod
    def should_drop():
        """Check if ammo should drop based on chance."""
        return random.random() < AMMO_DROP_CHANCE

    @staticmethod
    def get_random_type():
        """Get a random ammo type."""
        return random.choice(AMMO_TYPES)
