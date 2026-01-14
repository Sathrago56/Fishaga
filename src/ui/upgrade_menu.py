"""Upgrade selection menu UI component."""
import pygame
import random
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK,
    UPGRADE_DOUBLE_SHOT, UPGRADE_TRIPLE_SHOT, UPGRADE_RAPID_FIRE,
    UPGRADE_PIERCING, UPGRADE_DAMAGE_BOOST, UPGRADE_SHIELD,
    UPGRADE_SPEED_BOOST, UPGRADE_HP_REGEN, ALL_UPGRADES,
    UPGRADE_MISSILE_CAPACITY, UPGRADE_MISSILE_DAMAGE, UPGRADE_MISSILE_SPLASH,
    UPGRADE_PLASMA_DURATION, UPGRADE_PLASMA_DAMAGE, UPGRADE_PLASMA_WIDTH,
    UPGRADE_REFRACTOR_CHARGES, UPGRADE_REFRACTOR_DURATION, UPGRADE_REFRACTOR_RADIUS,
    UPGRADE_BOOSTER_CAPACITY, UPGRADE_BOOSTER_REGEN, UPGRADE_BOOSTER_POWER
)
from .button import Button

# Upgrade display names and descriptions
UPGRADE_INFO = {
    # Basic Turret upgrades
    UPGRADE_DOUBLE_SHOT: ("Double Shot", "+1 bullet per shot"),
    UPGRADE_TRIPLE_SHOT: ("Triple Shot", "+2 bullets per shot"),
    UPGRADE_RAPID_FIRE: ("Rapid Fire", "30% faster shooting"),
    UPGRADE_PIERCING: ("Piercing", "+1 enemy pierce per level"),
    UPGRADE_DAMAGE_BOOST: ("Damage Boost", "+1 damage per bullet"),
    # Defensive upgrades
    UPGRADE_SHIELD: ("Shield", "15% damage reduction"),
    UPGRADE_SPEED_BOOST: ("Speed Boost", "+1 movement speed"),
    UPGRADE_HP_REGEN: ("HP Regen", "Regenerate HP over time"),
    # Seeker Missile upgrades
    UPGRADE_MISSILE_CAPACITY: ("Missile Capacity", "+1 max missiles"),
    UPGRADE_MISSILE_DAMAGE: ("Missile Damage", "+2 damage per missile"),
    UPGRADE_MISSILE_SPLASH: ("Missile Splash", "+20% splash radius"),
    # Plasma Laser upgrades
    UPGRADE_PLASMA_DURATION: ("Plasma Duration", "+0.5 seconds"),
    UPGRADE_PLASMA_DAMAGE: ("Plasma Damage", "+1 damage per tick"),
    UPGRADE_PLASMA_WIDTH: ("Plasma Width", "+2 pixels width"),
    # Refractor Wave upgrades
    UPGRADE_REFRACTOR_CHARGES: ("Refractor Charges", "+1 charge"),
    UPGRADE_REFRACTOR_DURATION: ("Refractor Duration", "+0.25 seconds"),
    UPGRADE_REFRACTOR_RADIUS: ("Refractor Radius", "+15 pixels"),
    # Booster upgrades
    UPGRADE_BOOSTER_CAPACITY: ("Booster Capacity", "+1 second fuel"),
    UPGRADE_BOOSTER_REGEN: ("Booster Regen", "15% faster regen"),
    UPGRADE_BOOSTER_POWER: ("Booster Power", "+10% speed boost")
}


class UpgradeMenu:
    """Menu for selecting permanent upgrades."""

    def __init__(self):
        self.buttons = []
        self.selected_upgrade = None
        self.current_upgrades = []  # Currently displayed upgrades
        self.button_width = 200
        self.button_height = 60
        self.spacing = 30
        self.start_y = SCREEN_HEIGHT // 2 - 50

    def select_random_upgrades(self):
        """Select 3 random upgrades from all available upgrades."""
        self.current_upgrades = random.sample(ALL_UPGRADES, 3)
        self._create_buttons()

    def _create_buttons(self):
        """Create buttons for the currently selected upgrades."""
        self.buttons = []
        for i, upgrade_type in enumerate(self.current_upgrades):
            name, _ = UPGRADE_INFO.get(upgrade_type, (upgrade_type.replace("_", " ").title(), ""))
            x = SCREEN_WIDTH // 2 - self.button_width // 2
            y = self.start_y + i * (self.button_height + self.spacing)
            button = Button(x, y, self.button_width, self.button_height, name, 28)
            button.upgrade_type = upgrade_type
            self.buttons.append(button)

    def update(self, mouse_pos):
        """Update button hover states."""
        for button in self.buttons:
            button.update(mouse_pos)

    def handle_click(self, mouse_pos, mouse_clicked):
        """Handle button clicks and return selected upgrade type or None."""
        if not mouse_clicked:
            return None

        for button in self.buttons:
            if button.is_clicked(mouse_pos, mouse_clicked):
                return button.upgrade_type
        return None

    def draw(self, screen, player_upgrades=None):
        """Draw the upgrade menu."""
        # Draw semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(180)
        screen.blit(overlay, (0, 0))

        # Draw title
        title_font = pygame.font.Font(None, 48)
        title_text = title_font.render("Choose Your Upgrade!", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4))
        screen.blit(title_text, title_rect)

        # Draw subtitle
        subtitle_font = pygame.font.Font(None, 28)
        subtitle_text = subtitle_font.render("Upgrades are permanent and stack!", True, (200, 200, 200))
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + 40))
        screen.blit(subtitle_text, subtitle_rect)

        # Draw buttons with current levels and descriptions
        desc_font = pygame.font.Font(None, 22)
        for button in self.buttons:
            button.draw(screen)

            # Draw description below button
            _, description = UPGRADE_INFO.get(button.upgrade_type, ("", ""))
            desc_text = desc_font.render(description, True, (180, 180, 180))
            desc_rect = desc_text.get_rect(
                center=(button.rect.centerx, button.rect.bottom + 12)
            )
            screen.blit(desc_text, desc_rect)

            # Show current level if player has upgrades
            if player_upgrades:
                level = player_upgrades.get(button.upgrade_type, 0)
                if level > 0:
                    level_font = pygame.font.Font(None, 24)
                    level_text = level_font.render(f"Lv.{level}", True, (0, 255, 255))
                    level_rect = level_text.get_rect(
                        midleft=(button.rect.right + 10, button.rect.centery)
                    )
                    screen.blit(level_text, level_rect)
