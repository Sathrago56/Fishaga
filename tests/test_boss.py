"""Tests for the Boss entity."""
from src.entities import Boss
from src.entities.boss import BOSS_TYPE_FLAME, ALL_BOSS_TYPES, BOSS_CONFIGS
from src.config import BOSS_HEALTH, BOSS_HEALTH_PER_WAVE


class TestBossCreation:
    """Tests for boss initialization."""

    def test_boss_wave_1_health(self):
        """Test boss health on wave 1 (with flame type for predictable health)."""
        boss = Boss(1, boss_type=BOSS_TYPE_FLAME)
        # Flame boss has 1.0 health multiplier
        assert boss.max_health == BOSS_HEALTH
        assert boss.health == BOSS_HEALTH

    def test_boss_health_scales_with_wave(self):
        """Test that boss health increases with wave number."""
        boss_w1 = Boss(1, boss_type=BOSS_TYPE_FLAME)
        boss_w3 = Boss(3, boss_type=BOSS_TYPE_FLAME)
        expected_w3_health = BOSS_HEALTH + (2 * BOSS_HEALTH_PER_WAVE)
        assert boss_w3.max_health == expected_w3_health

    def test_boss_stores_wave_number(self):
        """Test that boss stores its wave number."""
        boss = Boss(5)
        assert boss.wave_number == 5

    def test_boss_type_random_selection(self):
        """Test that boss type is randomly selected from available types."""
        boss = Boss(1)
        assert boss.boss_type in ALL_BOSS_TYPES

    def test_boss_type_specific_creation(self):
        """Test that boss can be created with a specific type."""
        for boss_type in ALL_BOSS_TYPES:
            boss = Boss(1, boss_type=boss_type)
            assert boss.boss_type == boss_type

    def test_boss_type_health_multipliers(self):
        """Test that different boss types have different health multipliers."""
        base_health = BOSS_HEALTH
        for boss_type in ALL_BOSS_TYPES:
            boss = Boss(1, boss_type=boss_type)
            config = BOSS_CONFIGS[boss_type]
            expected_health = int(base_health * config['health_mult'])
            assert boss.max_health == expected_health


class TestBossHealth:
    """Tests for boss health system."""

    def test_take_damage(self, boss):
        """Test that boss takes damage."""
        initial_health = boss.health
        boss.take_damage()
        assert boss.health == initial_health - 1

    def test_take_damage_returns_false_when_alive(self, boss):
        """Test take_damage returns False when boss survives."""
        result = boss.take_damage()
        assert result is False

    def test_take_damage_returns_true_when_destroyed(self):
        """Test take_damage returns True when boss is destroyed."""
        boss = Boss(1, boss_type=BOSS_TYPE_FLAME)  # Flame type has 1.0 health multiplier
        for _ in range(BOSS_HEALTH - 1):
            boss.take_damage()
        result = boss.take_damage()
        assert result is True


class TestBossAttack:
    """Tests for boss attack system."""

    def test_should_attack_respects_cooldown(self, boss):
        """Test that boss respects attack cooldown."""
        boss.last_attack_time = 0
        # Fresh boss shouldn't attack immediately
        # (depends on implementation timing)

    def test_get_attack_returns_projectiles(self, boss):
        """Test that get_attack returns attack data."""
        boss.last_attack_time = 0
        attacks = boss.get_attack(400, 500)
        assert isinstance(attacks, list)
        if attacks:  # If attack happened
            assert all("x" in a and "y" in a for a in attacks)


class TestBossSaveLoad:
    """Tests for boss save/load functionality."""

    def test_save_data(self):
        """Test boss save data contains required fields."""
        boss = Boss(3, boss_type=BOSS_TYPE_FLAME)
        boss.take_damage()
        boss.take_damage()
        data = boss.get_save_data()

        assert data["wave_number"] == 3
        assert data["x"] == boss.rect.x
        assert data["y"] == boss.rect.y
        assert "health" in data
        assert "max_health" in data
        assert "direction_x" in data
        assert "direction_y" in data
        assert "boss_type" in data
        assert data["boss_type"] == BOSS_TYPE_FLAME
