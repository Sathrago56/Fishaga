"""Tests for the Player entity."""
import pygame
from src.entities import Player
from src.config import (
    PLAYER_MAX_HP, PLAYER_SPEED, SCREEN_WIDTH, SCREEN_HEIGHT,
    UPGRADE_DOUBLE_SHOT, UPGRADE_TRIPLE_SHOT, UPGRADE_RAPID_FIRE
)


class TestPlayerCreation:
    """Tests for player initialization."""

    def test_player_initial_position(self, player):
        """Test that player starts at correct position."""
        assert player.rect.centerx == SCREEN_WIDTH // 2
        assert player.rect.bottom == SCREEN_HEIGHT - 20

    def test_player_initial_hp(self, player):
        """Test that player starts with full HP."""
        assert player.hp == PLAYER_MAX_HP
        assert player.max_hp == PLAYER_MAX_HP

    def test_player_initial_speed(self, player):
        """Test that player has correct speed."""
        assert player.speed == PLAYER_SPEED

    def test_player_no_initial_upgrades(self, player):
        """Test that player starts with no upgrades."""
        assert player.gun_upgrade is None
        assert player.upgrade_shots_remaining == 0


class TestPlayerHP:
    """Tests for player HP system."""

    def test_take_damage_reduces_hp(self, player):
        """Test that taking damage reduces HP."""
        initial_hp = player.hp
        player.take_damage(20)
        assert player.hp == initial_hp - 20

    def test_take_damage_returns_true_when_alive(self, player):
        """Test that take_damage returns True when player survives."""
        result = player.take_damage(10)
        assert result is True
        assert player.is_alive() is True

    def test_take_damage_returns_false_when_dead(self, player):
        """Test that take_damage returns False when player dies."""
        result = player.take_damage(PLAYER_MAX_HP)
        assert result is False
        assert player.is_alive() is False

    def test_invincibility_after_damage(self, player):
        """Test that player becomes invincible after taking damage."""
        player.take_damage(10)
        assert player.invincible is True

    def test_invincibility_prevents_damage(self, player):
        """Test that invincibility prevents damage."""
        player.take_damage(10)
        hp_after_first_hit = player.hp
        player.take_damage(10)  # Should be blocked by invincibility
        assert player.hp == hp_after_first_hit


class TestPlayerUpgrades:
    """Tests for player upgrade system."""

    def test_apply_temporary_upgrade(self, player):
        """Test applying a temporary upgrade."""
        player.apply_upgrade(UPGRADE_DOUBLE_SHOT)
        assert player.gun_upgrade == UPGRADE_DOUBLE_SHOT
        assert player.upgrade_shots_remaining == 20

    def test_use_upgrade_shot(self, player):
        """Test using upgrade shots."""
        player.apply_upgrade(UPGRADE_DOUBLE_SHOT)
        initial_shots = player.upgrade_shots_remaining
        player.use_upgrade_shot()
        assert player.upgrade_shots_remaining == initial_shots - 1

    def test_upgrade_expires_after_shots(self, player):
        """Test that upgrade expires after all shots used."""
        player.apply_upgrade(UPGRADE_DOUBLE_SHOT)
        for _ in range(20):
            player.use_upgrade_shot()
        assert player.gun_upgrade is None
        assert player.upgrade_shots_remaining == 0

    def test_apply_permanent_upgrade(self, player):
        """Test applying a permanent upgrade."""
        assert player.get_permanent_upgrade_level(UPGRADE_DOUBLE_SHOT) == 0
        player.apply_permanent_upgrade(UPGRADE_DOUBLE_SHOT)
        assert player.get_permanent_upgrade_level(UPGRADE_DOUBLE_SHOT) == 1

    def test_permanent_upgrades_stack(self, player):
        """Test that permanent upgrades stack."""
        player.apply_permanent_upgrade(UPGRADE_DOUBLE_SHOT)
        player.apply_permanent_upgrade(UPGRADE_DOUBLE_SHOT)
        assert player.get_permanent_upgrade_level(UPGRADE_DOUBLE_SHOT) == 2

    def test_has_permanent_upgrade(self, player):
        """Test checking for permanent upgrades."""
        assert player.has_permanent_upgrade(UPGRADE_DOUBLE_SHOT) is False
        player.apply_permanent_upgrade(UPGRADE_DOUBLE_SHOT)
        assert player.has_permanent_upgrade(UPGRADE_DOUBLE_SHOT) is True


class TestPlayerMovement:
    """Tests for player movement."""

    def test_move_left(self, player):
        """Test player moves left."""
        initial_x = player.rect.x
        keys = {pygame.K_LEFT: True, pygame.K_a: False, pygame.K_RIGHT: False,
                pygame.K_d: False, pygame.K_UP: False, pygame.K_w: False,
                pygame.K_DOWN: False, pygame.K_s: False}
        mock_keys = MockKeys(keys)
        player.update(mock_keys)
        assert player.rect.x == initial_x - PLAYER_SPEED

    def test_move_right(self, player):
        """Test player moves right."""
        initial_x = player.rect.x
        keys = {pygame.K_LEFT: False, pygame.K_a: False, pygame.K_RIGHT: True,
                pygame.K_d: False, pygame.K_UP: False, pygame.K_w: False,
                pygame.K_DOWN: False, pygame.K_s: False}
        mock_keys = MockKeys(keys)
        player.update(mock_keys)
        assert player.rect.x == initial_x + PLAYER_SPEED

    def test_boundary_left(self, player):
        """Test player cannot move past left boundary."""
        player.rect.x = 0
        keys = {pygame.K_LEFT: True, pygame.K_a: False, pygame.K_RIGHT: False,
                pygame.K_d: False, pygame.K_UP: False, pygame.K_w: False,
                pygame.K_DOWN: False, pygame.K_s: False}
        mock_keys = MockKeys(keys)
        player.update(mock_keys)
        assert player.rect.left >= 0

    def test_boundary_right(self, player):
        """Test player cannot move past right boundary."""
        player.rect.right = SCREEN_WIDTH
        keys = {pygame.K_LEFT: False, pygame.K_a: False, pygame.K_RIGHT: True,
                pygame.K_d: False, pygame.K_UP: False, pygame.K_w: False,
                pygame.K_DOWN: False, pygame.K_s: False}
        mock_keys = MockKeys(keys)
        player.update(mock_keys)
        assert player.rect.right <= SCREEN_WIDTH


class TestPlayerSaveLoad:
    """Tests for player save/load functionality."""

    def test_save_data_contains_all_fields(self, player):
        """Test that save data includes all necessary fields."""
        player.apply_permanent_upgrade(UPGRADE_DOUBLE_SHOT)
        player.take_damage(30)
        data = player.get_save_data()

        assert "x" in data
        assert "y" in data
        assert "hp" in data
        assert "max_hp" in data
        assert "gun_upgrade" in data
        assert "upgrade_shots_remaining" in data
        assert "permanent_upgrades" in data

    def test_load_save_data(self, player):
        """Test loading saved data."""
        save_data = {
            "x": 100,
            "y": 200,
            "hp": 50,
            "max_hp": 100,
            "gun_upgrade": UPGRADE_TRIPLE_SHOT,
            "upgrade_shots_remaining": 15,
            "permanent_upgrades": {
                UPGRADE_DOUBLE_SHOT: 2,
                UPGRADE_TRIPLE_SHOT: 1,
                UPGRADE_RAPID_FIRE: 0
            }
        }
        player.load_save_data(save_data)

        assert player.rect.x == 100
        assert player.rect.y == 200
        assert player.hp == 50
        assert player.gun_upgrade == UPGRADE_TRIPLE_SHOT
        assert player.upgrade_shots_remaining == 15
        assert player.get_permanent_upgrade_level(UPGRADE_DOUBLE_SHOT) == 2


class MockKeys:
    """Mock object for pygame key state."""
    def __init__(self, keys):
        self.keys = keys

    def __getitem__(self, key):
        return self.keys.get(key, False)
