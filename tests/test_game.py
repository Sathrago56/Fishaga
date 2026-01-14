"""Tests for the main Game class."""
import pytest
import os
import json
from src.game import Game
from src.config import (
    STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER, STATE_UPGRADE_SELECT,
    SAVE_FILE, POINTS_PER_UPGRADE
)


class TestGameInitialization:
    """Tests for game initialization."""

    def test_game_starts_in_menu(self):
        """Test that game starts in menu state."""
        game = Game()
        assert game.state == STATE_MENU

    def test_game_assets_loaded(self):
        """Test that game attempts to load assets."""
        game = Game()
        assert "background" in game.assets
        assert "player" in game.assets
        assert "enemy" in game.assets
        assert "bullet" in game.assets
        assert "boss" in game.assets


class TestGameStates:
    """Tests for game state management."""

    def test_start_new_game_changes_state(self):
        """Test that starting new game changes state to playing."""
        game = Game()
        game.start_new_game()
        assert game.state == STATE_PLAYING

    def test_start_new_game_creates_player(self):
        """Test that starting new game creates player."""
        game = Game()
        game.start_new_game()
        assert game.player is not None

    def test_start_new_game_creates_enemies(self):
        """Test that starting new game creates enemies."""
        game = Game()
        game.start_new_game()
        assert len(game.enemies) > 0

    def test_start_new_game_resets_score(self):
        """Test that starting new game resets score."""
        game = Game()
        game.start_new_game()
        game.score = 5000
        game.start_new_game()
        assert game.score == 0


class TestUpgradeSelection:
    """Tests for upgrade selection system."""

    def test_upgrade_threshold_triggers_selection(self):
        """Test that reaching score threshold triggers upgrade selection."""
        game = Game()
        game.start_new_game()
        game.score = POINTS_PER_UPGRADE
        game.update()
        assert game.state == STATE_UPGRADE_SELECT

    def test_upgrade_threshold_increments(self):
        """Test that upgrade threshold increments after selection."""
        game = Game()
        game.start_new_game()
        game.score = POINTS_PER_UPGRADE
        game.update()
        assert game.last_upgrade_threshold == POINTS_PER_UPGRADE


class TestSaveLoad:
    """Tests for save/load functionality."""

    @pytest.fixture(autouse=True)
    def cleanup_save_file(self):
        """Clean up save file after each test."""
        yield
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)

    def test_save_game_creates_file(self):
        """Test that saving creates a save file."""
        game = Game()
        game.start_new_game()
        result = game.save_game()
        assert result is True
        assert os.path.exists(SAVE_FILE)

    def test_save_game_contains_score(self):
        """Test that save file contains score."""
        game = Game()
        game.start_new_game()
        game.score = 12345
        game.save_game()

        with open(SAVE_FILE, "r") as f:
            data = json.load(f)
        assert data["score"] == 12345

    def test_save_game_contains_wave(self):
        """Test that save file contains wave number."""
        game = Game()
        game.start_new_game()
        game.wave = 3
        game.save_game()

        with open(SAVE_FILE, "r") as f:
            data = json.load(f)
        assert data["wave"] == 3

    def test_save_game_contains_upgrade_threshold(self):
        """Test that save file contains upgrade threshold."""
        game = Game()
        game.start_new_game()
        game.last_upgrade_threshold = 20000
        game.save_game()

        with open(SAVE_FILE, "r") as f:
            data = json.load(f)
        assert data["last_upgrade_threshold"] == 20000

    def test_load_game_restores_score(self):
        """Test that loading restores score."""
        game = Game()
        game.start_new_game()
        game.score = 9999
        game.save_game()

        game2 = Game()
        result = game2.load_game()
        assert result is True
        assert game2.score == 9999

    def test_load_game_restores_wave(self):
        """Test that loading restores wave number."""
        game = Game()
        game.start_new_game()
        game.wave = 5
        game.save_game()

        game2 = Game()
        game2.load_game()
        assert game2.wave == 5

    def test_load_game_returns_false_without_save(self):
        """Test that load returns False when no save exists."""
        game = Game()
        result = game.load_game()
        assert result is False


class TestScrollingBackground:
    """Tests for scrolling background."""

    def test_background_positions_initialized(self):
        """Test that background positions are initialized."""
        game = Game()
        assert game.bg_y1 == 0
        assert game.bg_y2 < 0

    def test_background_resets_on_new_game(self):
        """Test that background resets when starting new game."""
        game = Game()
        game.bg_y1 = 100
        game.bg_y2 = 50
        game.start_new_game()
        assert game.bg_y1 == 0
