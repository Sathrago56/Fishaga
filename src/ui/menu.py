"""Main menu UI."""
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK
from .button import Button


class MainMenu:
    """The main menu screen."""

    def __init__(self):
        self.title_font = pygame.font.Font(None, 72)
        self.button_width = 200
        self.button_height = 50
        center_x = SCREEN_WIDTH // 2 - self.button_width // 2

        self.new_game_button = Button(
            center_x, 300, self.button_width, self.button_height, "New Game"
        )
        self.load_game_button = Button(
            center_x, 380, self.button_width, self.button_height, "Load Game"
        )
        self.quit_button = Button(
            center_x, 460, self.button_width, self.button_height, "Quit"
        )

    def draw(self, screen):
        """Draw the main menu."""
        screen.fill(BLACK)

        # Draw title
        title_surface = self.title_font.render("GALAGA CLONE", True, WHITE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title_surface, title_rect)

        # Draw buttons
        self.new_game_button.draw(screen)
        self.load_game_button.draw(screen)
        self.quit_button.draw(screen)

    def update(self, mouse_pos):
        """Update menu elements."""
        self.new_game_button.update(mouse_pos)
        self.load_game_button.update(mouse_pos)
        self.quit_button.update(mouse_pos)

    def handle_click(self, mouse_pos, mouse_clicked):
        """Handle mouse clicks and return action."""
        if self.new_game_button.is_clicked(mouse_pos, mouse_clicked):
            return "new_game"
        if self.load_game_button.is_clicked(mouse_pos, mouse_clicked):
            return "load_game"
        if self.quit_button.is_clicked(mouse_pos, mouse_clicked):
            return "quit"
        return None
