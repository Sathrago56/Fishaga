"""Button UI component."""
import pygame
from src.config import WHITE, BLACK


class Button:
    """A clickable button."""

    def __init__(self, x, y, width, height, text, font_size=32):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.font = pygame.font.Font(None, font_size)
        self.color = WHITE
        self.hover_color = (200, 200, 200)
        self.text_color = BLACK
        self.is_hovered = False

    def draw(self, screen):
        """Draw the button."""
        color = self.hover_color if self.is_hovered else self.color
        pygame.draw.rect(screen, color, self.rect)
        pygame.draw.rect(screen, BLACK, self.rect, 2)

        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def update(self, mouse_pos):
        """Update button hover state."""
        self.is_hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, mouse_pos, mouse_clicked):
        """Check if button was clicked."""
        return self.rect.collidepoint(mouse_pos) and mouse_clicked
