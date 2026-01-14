"""Tests for the Enemy entity."""
from src.entities import Enemy
from src.config import ENEMY_SPEED


class TestEnemyCreation:
    """Tests for enemy initialization."""

    def test_enemy_position(self):
        """Test that enemy is created at specified position."""
        enemy = Enemy(100, 50)
        assert enemy.rect.x == 100
        assert enemy.rect.y == 50

    def test_basic_enemy_type(self):
        """Test basic enemy type defaults."""
        enemy = Enemy(0, 0, enemy_type="basic")
        assert enemy.enemy_type == "basic"
        assert enemy.max_health == 1
        assert enemy.score_value == 100

    def test_tank_enemy_type(self):
        """Test tank enemy type properties."""
        enemy = Enemy(0, 0, enemy_type="tank")
        assert enemy.enemy_type == "tank"
        assert enemy.max_health == 5  # Tanks are very tough
        assert enemy.score_value == 400  # Higher score for tougher enemy

    def test_fast_enemy_type(self):
        """Test fast enemy type properties."""
        enemy = Enemy(0, 0, enemy_type="fast")
        assert enemy.enemy_type == "fast"
        # Fast enemies have 2.0 speed multiplier which is applied during movement
        assert enemy.speed_mult == 2.0

    def test_zigzag_enemy_type(self):
        """Test zigzag enemy type properties."""
        enemy = Enemy(0, 0, enemy_type="zigzag")
        assert enemy.enemy_type == "zigzag"
        assert enemy.score_value == 150

    def test_diver_enemy_type(self):
        """Test diver enemy type properties."""
        enemy = Enemy(0, 0, enemy_type="diver")
        assert enemy.enemy_type == "diver"
        assert enemy.max_health == 2
        assert enemy.score_value == 250


class TestEnemyHealth:
    """Tests for enemy health system."""

    def test_take_damage_basic(self):
        """Test basic enemy dies in one hit."""
        enemy = Enemy(0, 0, enemy_type="basic")
        result = enemy.take_damage()
        assert result is True  # Enemy destroyed

    def test_take_damage_tank(self):
        """Test tank enemy survives multiple hits."""
        enemy = Enemy(0, 0, enemy_type="tank")
        result = enemy.take_damage()
        assert result is False  # Enemy still alive
        assert enemy.health == 4  # 5 - 1 = 4

    def test_tank_dies_after_five_hits(self):
        """Test tank enemy dies after five hits."""
        enemy = Enemy(0, 0, enemy_type="tank")
        for _ in range(4):
            result = enemy.take_damage()
            assert result is False  # Enemy still alive
        result = enemy.take_damage()
        assert result is True  # Enemy destroyed on 5th hit


class TestEnemyMovement:
    """Tests for enemy movement."""

    def test_enemy_moves_horizontally(self, enemy):
        """Test that enemy moves in its direction."""
        initial_x = enemy.rect.x
        enemy.update()
        assert enemy.rect.x != initial_x

    def test_reverse_direction(self, enemy):
        """Test that enemy reverses direction and drops."""
        initial_y = enemy.rect.y
        initial_direction = enemy.direction
        enemy.reverse_direction(20)
        assert enemy.direction == -initial_direction
        assert enemy.rect.y == initial_y + 20


class TestEnemySaveLoad:
    """Tests for enemy save/load functionality."""

    def test_save_data(self):
        """Test enemy save data contains required fields."""
        enemy = Enemy(100, 200, enemy_type="tank")
        enemy.take_damage()  # Reduce health
        data = enemy.get_save_data()

        assert data["x"] == 100
        assert data["y"] == 200
        assert data["enemy_type"] == "tank"
        assert data["health"] == 4  # 5 - 1 = 4
        assert "direction" in data
