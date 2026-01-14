#!/usr/bin/env python3
"""Script to generate basic game assets."""
import pygame
import os

# Initialize pygame
pygame.init()

# Create assets directory
assets_dir = os.path.join(os.path.dirname(__file__), "assets")
os.makedirs(assets_dir, exist_ok=True)


def create_background():
    """Create a starfield background."""
    import random
    surface = pygame.Surface((800, 600))
    surface.fill((0, 0, 30))  # Dark blue

    # Add stars
    for _ in range(100):
        x = random.randint(0, 799)
        y = random.randint(0, 599)
        brightness = random.randint(100, 255)
        size = random.randint(1, 3)
        pygame.draw.circle(surface, (brightness, brightness, brightness), (x, y), size)

    pygame.image.save(surface, os.path.join(assets_dir, "background.png"))
    print("Created background.png")


def create_player_ship():
    """Create a player ship sprite."""
    surface = pygame.Surface((50, 40), pygame.SRCALPHA)

    # Main body (green triangle shape)
    points = [(25, 0), (0, 40), (50, 40)]
    pygame.draw.polygon(surface, (0, 200, 0), points)

    # Cockpit
    pygame.draw.circle(surface, (100, 255, 100), (25, 20), 8)

    # Wings
    pygame.draw.rect(surface, (0, 150, 0), (5, 25, 15, 10))
    pygame.draw.rect(surface, (0, 150, 0), (30, 25, 15, 10))

    # Engine glow
    pygame.draw.rect(surface, (255, 200, 0), (20, 35, 10, 5))

    pygame.image.save(surface, os.path.join(assets_dir, "player.png"))
    print("Created player.png")


def create_enemy_ship():
    """Create an enemy ship sprite."""
    surface = pygame.Surface((40, 30), pygame.SRCALPHA)

    # Main body (red inverted triangle)
    points = [(20, 30), (0, 0), (40, 0)]
    pygame.draw.polygon(surface, (200, 0, 0), points)

    # Eye
    pygame.draw.circle(surface, (255, 255, 0), (20, 10), 5)
    pygame.draw.circle(surface, (0, 0, 0), (20, 10), 2)

    # Wings
    pygame.draw.rect(surface, (150, 0, 0), (0, 5, 10, 8))
    pygame.draw.rect(surface, (150, 0, 0), (30, 5, 10, 8))

    pygame.image.save(surface, os.path.join(assets_dir, "enemy.png"))
    print("Created enemy.png")


def create_bullet():
    """Create a bullet sprite."""
    surface = pygame.Surface((5, 15), pygame.SRCALPHA)

    # Bullet body (yellow/orange gradient effect)
    pygame.draw.rect(surface, (255, 255, 0), (1, 0, 3, 15))
    pygame.draw.rect(surface, (255, 200, 0), (0, 2, 5, 11))

    # Bright tip
    pygame.draw.rect(surface, (255, 255, 255), (1, 0, 3, 3))

    pygame.image.save(surface, os.path.join(assets_dir, "bullet.png"))
    print("Created bullet.png")


def create_boss():
    """Create an anime girl boss sprite."""
    surface = pygame.Surface((120, 100), pygame.SRCALPHA)

    # Body/dress (pink/magenta)
    pygame.draw.ellipse(surface, (255, 100, 150), (20, 50, 80, 50))

    # Head
    pygame.draw.circle(surface, (255, 220, 200), (60, 35), 25)

    # Hair (long flowing purple)
    # Back hair
    pygame.draw.ellipse(surface, (150, 50, 200), (10, 15, 40, 70))
    pygame.draw.ellipse(surface, (150, 50, 200), (70, 15, 40, 70))
    # Top hair
    pygame.draw.ellipse(surface, (150, 50, 200), (35, 5, 50, 35))
    # Bangs
    pygame.draw.ellipse(surface, (170, 70, 220), (40, 15, 40, 20))

    # Face outline (redraw face over hair)
    pygame.draw.circle(surface, (255, 220, 200), (60, 35), 22)

    # Eyes (big anime eyes)
    # Left eye
    pygame.draw.ellipse(surface, (255, 255, 255), (45, 28, 12, 14))
    pygame.draw.ellipse(surface, (100, 50, 200), (47, 30, 8, 10))
    pygame.draw.circle(surface, (0, 0, 0), (50, 34), 3)
    pygame.draw.circle(surface, (255, 255, 255), (48, 32), 2)
    # Right eye
    pygame.draw.ellipse(surface, (255, 255, 255), (63, 28, 12, 14))
    pygame.draw.ellipse(surface, (100, 50, 200), (65, 30, 8, 10))
    pygame.draw.circle(surface, (0, 0, 0), (68, 34), 3)
    pygame.draw.circle(surface, (255, 255, 255), (66, 32), 2)

    # Blush
    pygame.draw.circle(surface, (255, 150, 150), (43, 42), 5)
    pygame.draw.circle(surface, (255, 150, 150), (77, 42), 5)

    # Small smile
    pygame.draw.arc(surface, (200, 100, 100), (52, 42, 16, 8), 3.14, 0, 2)

    # Cat ears (on top of hair)
    pygame.draw.polygon(surface, (150, 50, 200), [(35, 15), (45, 5), (50, 20)])
    pygame.draw.polygon(surface, (150, 50, 200), (70, 20), (75, 5), (85, 15)) if False else \
        pygame.draw.polygon(surface, (150, 50, 200), [(70, 20), (75, 5), (85, 15)])
    # Inner ears
    pygame.draw.polygon(surface, (255, 180, 200), [(40, 15), (45, 8), (48, 18)])
    pygame.draw.polygon(surface, (255, 180, 200), [(72, 18), (75, 8), (80, 15)])

    # Arms
    pygame.draw.ellipse(surface, (255, 220, 200), (15, 55, 15, 25))
    pygame.draw.ellipse(surface, (255, 220, 200), (90, 55, 15, 25))

    # Sparkle effects around boss
    sparkle_color = (255, 255, 100)
    pygame.draw.polygon(surface, sparkle_color, [(5, 10), (8, 15), (5, 20), (10, 15)])
    pygame.draw.polygon(surface, sparkle_color, [(110, 15), (113, 20), (110, 25), (115, 20)])
    pygame.draw.polygon(surface, sparkle_color, [(8, 85), (11, 90), (8, 95), (13, 90)])
    pygame.draw.polygon(surface, sparkle_color, [(107, 80), (110, 85), (107, 90), (112, 85)])

    pygame.image.save(surface, os.path.join(assets_dir, "boss.png"))
    print("Created boss.png (anime girl)")


if __name__ == "__main__":
    create_background()
    create_player_ship()
    create_enemy_ship()
    create_bullet()
    create_boss()
    print("\nAll assets created successfully in the 'assets' folder!")
    pygame.quit()
