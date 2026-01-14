"""Pause menu UI."""
import pygame
from src.config import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK
from .button import Button


class PauseMenu:
    """The pause menu screen overlay."""

    def __init__(self):
        self.title_font = pygame.font.Font(None, 72)
        self.button_width = 200
        self.button_height = 50
        center_x = SCREEN_WIDTH // 2 - self.button_width // 2

        self.resume_button = Button(
            center_x, 250, self.button_width, self.button_height, "Resume"
        )
        self.save_button = Button(
            center_x, 330, self.button_width, self.button_height, "Save Game"
        )
        self.quit_button = Button(
            center_x, 410, self.button_width, self.button_height, "Quit to Menu"
        )
        self.save_message = None
        self.save_message_timer = 0

    def draw(self, screen):
        """Draw the pause menu overlay."""
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        # Draw title
        title_surface = self.title_font.render("PAUSED", True, WHITE)
        title_rect = title_surface.get_rect(center=(SCREEN_WIDTH // 2, 150))
        screen.blit(title_surface, title_rect)

        # Draw buttons
        self.resume_button.draw(screen)
        self.save_button.draw(screen)
        self.quit_button.draw(screen)

        # Draw save message if active
        if self.save_message and self.save_message_timer > 0:
            msg_font = pygame.font.Font(None, 28)
            msg_surface = msg_font.render(self.save_message, True, (0, 255, 0))
            msg_rect = msg_surface.get_rect(center=(SCREEN_WIDTH // 2, 380))
            screen.blit(msg_surface, msg_rect)

    def update(self, mouse_pos):
        """Update menu elements."""
        self.resume_button.update(mouse_pos)
        self.save_button.update(mouse_pos)
        self.quit_button.update(mouse_pos)

        # Decrease save message timer
        if self.save_message_timer > 0:
            self.save_message_timer -= 1
            if self.save_message_timer <= 0:
                self.save_message = None

    def handle_click(self, mouse_pos, mouse_clicked):
        """Handle mouse clicks and return action."""
        if self.resume_button.is_clicked(mouse_pos, mouse_clicked):
            return "resume"
        if self.save_button.is_clicked(mouse_pos, mouse_clicked):
            return "save"
        if self.quit_button.is_clicked(mouse_pos, mouse_clicked):
            return "quit_to_menu"
        return None

    def show_save_message(self, success):
        """Show a message indicating save success or failure."""
        if success:
            self.save_message = "Game Saved!"
        else:
            self.save_message = "Save Failed!"
        self.save_message_timer = 120  # Show for 2 seconds at 60fps
