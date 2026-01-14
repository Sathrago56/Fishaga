"""Ship selection menu UI component."""
import pygame
import random
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK,
    SHIP_STANDARD, SHIP_CONFIGS, VARIANT_SHIPS
)
from .button import Button


class ShipSelectMenu:
    """Menu for selecting ship type at game start."""

    def __init__(self):
        self.buttons = []
        self.selected_ship = None
        self.available_ships = []
        self.button_width = 150
        self.button_height = 100
        self.spacing = 20

    def select_ships(self):
        """Select ships to display: standard + 3 random variants."""
        # Always include standard ship
        self.available_ships = [SHIP_STANDARD]

        # Add 3 random variant ships
        variants = random.sample(VARIANT_SHIPS, 3)
        self.available_ships.extend(variants)

        self._create_buttons()

    def _create_buttons(self):
        """Create buttons for ship selection."""
        self.buttons = []

        # Calculate total width of all buttons
        total_width = len(self.available_ships) * self.button_width + (len(self.available_ships) - 1) * self.spacing
        start_x = (SCREEN_WIDTH - total_width) // 2

        for i, ship_type in enumerate(self.available_ships):
            config = SHIP_CONFIGS[ship_type]
            x = start_x + i * (self.button_width + self.spacing)
            y = SCREEN_HEIGHT // 2 - 30

            button = Button(x, y, self.button_width, self.button_height, config['name'], 24)
            button.ship_type = ship_type
            button.config = config
            self.buttons.append(button)

    def update(self, mouse_pos):
        """Update button hover states."""
        for button in self.buttons:
            button.update(mouse_pos)

    def handle_click(self, mouse_pos, mouse_clicked):
        """Handle button clicks and return selected ship type or None."""
        if not mouse_clicked:
            return None

        for button in self.buttons:
            if button.is_clicked(mouse_pos, mouse_clicked):
                return button.ship_type
        return None

    def draw(self, screen):
        """Draw the ship selection menu."""
        # Draw semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(200)
        screen.blit(overlay, (0, 0))

        # Draw title
        title_font = pygame.font.Font(None, 56)
        title_text = title_font.render("Choose Your Ship", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        screen.blit(title_text, title_rect)

        # Draw subtitle
        subtitle_font = pygame.font.Font(None, 28)
        subtitle_text = subtitle_font.render("Each ship has unique abilities and upgrade preferences", True, (180, 180, 180))
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, 120))
        screen.blit(subtitle_text, subtitle_rect)

        # Draw ship buttons with preview and stats
        desc_font = pygame.font.Font(None, 18)
        stat_font = pygame.font.Font(None, 16)

        for button in self.buttons:
            # Draw custom button background with ship color
            config = button.config
            color = config['color']

            # Highlight if hovered
            if button.rect.collidepoint(pygame.mouse.get_pos()):
                border_color = WHITE
                bg_alpha = 180
            else:
                border_color = color
                bg_alpha = 120

            # Draw button background
            bg_surf = pygame.Surface((button.rect.width, button.rect.height), pygame.SRCALPHA)
            bg_surf.fill((*BLACK[:3], bg_alpha))
            screen.blit(bg_surf, button.rect)

            # Draw ship preview (simple shape)
            ship_preview_rect = pygame.Rect(
                button.rect.centerx - 20,
                button.rect.top + 10,
                40, 30
            )
            # Draw ship triangle
            points = [
                (button.rect.centerx, button.rect.top + 15),
                (button.rect.centerx - 15, button.rect.top + 40),
                (button.rect.centerx + 15, button.rect.top + 40)
            ]
            pygame.draw.polygon(screen, color, points)

            # Draw ship name
            name_text = desc_font.render(config['name'], True, WHITE)
            name_rect = name_text.get_rect(center=(button.rect.centerx, button.rect.top + 55))
            screen.blit(name_text, name_rect)

            # Draw border
            pygame.draw.rect(screen, border_color, button.rect, 2)

            # Draw description below button
            desc_text = desc_font.render(config['description'], True, (160, 160, 160))
            desc_rect = desc_text.get_rect(center=(button.rect.centerx, button.rect.bottom + 15))
            screen.blit(desc_text, desc_rect)

            # Draw stats below description
            stats = []
            if config['turret_speed'] != 1.0:
                speed_pct = int((config['turret_speed'] - 1) * 100)
                if speed_pct > 0:
                    stats.append(f"+{speed_pct}% Fire Rate")
                else:
                    stats.append(f"{speed_pct}% Fire Rate")
            if config['turret_damage'] != 1:
                stats.append(f"+{config['turret_damage'] - 1} Damage")
            if config['turret_count'] > 1:
                stats.append(f"{config['turret_count']} Bullets")
            if config.get('stat_mods'):
                mods = config['stat_mods']
                if 'speed' in mods:
                    if mods['speed'] > 0:
                        stats.append(f"+{mods['speed']} Speed")
                    else:
                        stats.append(f"{mods['speed']} Speed")
                if 'hp' in mods:
                    stats.append(f"+{mods['hp']} HP")
                if 'missiles' in mods:
                    stats.append(f"+{mods['missiles']} Missiles")
                if 'plasma' in mods:
                    stats.append(f"+{mods['plasma']//60}s Plasma")
                if 'refractor' in mods:
                    stats.append(f"+{mods['refractor']} Refract")
                if 'booster' in mods:
                    stats.append(f"+{mods['booster']//60}s Boost")

            # Draw up to 2 stats
            for j, stat in enumerate(stats[:2]):
                stat_text = stat_font.render(stat, True, color)
                stat_rect = stat_text.get_rect(center=(button.rect.centerx, button.rect.bottom + 30 + j * 14))
                screen.blit(stat_text, stat_rect)

        # Draw hint at bottom
        hint_font = pygame.font.Font(None, 24)
        hint_text = hint_font.render("Click to select your ship", True, (120, 120, 120))
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        screen.blit(hint_text, hint_rect)
