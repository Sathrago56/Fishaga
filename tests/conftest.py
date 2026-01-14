"""Pytest configuration and fixtures for game tests."""
import pytest
import pygame
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session", autouse=True)
def init_pygame():
    """Initialize pygame for all tests."""
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"
    pygame.init()
    pygame.display.set_mode((800, 600))
    yield
    pygame.quit()


@pytest.fixture
def player():
    """Create a test player instance."""
    from src.entities import Player
    return Player()


@pytest.fixture
def enemy():
    """Create a test enemy instance."""
    from src.entities import Enemy
    return Enemy(100, 100)


@pytest.fixture
def boss():
    """Create a test boss instance."""
    from src.entities import Boss
    return Boss(1)


@pytest.fixture
def bullet():
    """Create a test bullet instance."""
    from src.entities import Bullet
    return Bullet(100, 100)
