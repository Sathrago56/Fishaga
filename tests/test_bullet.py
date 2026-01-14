"""Tests for the Bullet entity."""
from src.entities import Bullet, BossProjectile, SpreadProjectile
from src.config import BULLET_SPEED


class TestBulletCreation:
    """Tests for bullet initialization."""

    def test_bullet_position(self):
        """Test that bullet is created at specified position."""
        bullet = Bullet(100, 200)
        assert bullet.rect.centerx == 100
        assert bullet.rect.bottom == 200

    def test_bullet_speed(self):
        """Test that bullet has correct speed."""
        bullet = Bullet(100, 200)
        assert bullet.speed == BULLET_SPEED


class TestBulletMovement:
    """Tests for bullet movement."""

    def test_bullet_moves_up(self):
        """Test that bullet moves upward."""
        bullet = Bullet(100, 200)
        initial_y = bullet.rect.y
        bullet.update()
        assert bullet.rect.y < initial_y

    def test_bullet_killed_off_screen(self):
        """Test that bullet is killed when it goes off screen."""
        bullet = Bullet(100, 0)
        bullet.rect.bottom = -10
        bullet.update()
        assert not bullet.alive()


class TestBossProjectile:
    """Tests for boss projectile."""

    def test_boss_projectile_creation(self):
        """Test boss projectile initialization."""
        proj = BossProjectile(100, 100, 400, 500, 5, (255, 0, 0))
        assert proj.rect.centerx == 100
        assert proj.rect.centery == 100

    def test_boss_projectile_moves_toward_target(self):
        """Test that boss projectile moves toward target."""
        proj = BossProjectile(100, 100, 100, 500, 5, (255, 0, 0))
        initial_y = proj.rect.y
        proj.update()
        assert proj.rect.y > initial_y  # Moving down toward target


class TestSpreadProjectile:
    """Tests for spread projectile."""

    def test_spread_projectile_creation(self):
        """Test spread projectile initialization."""
        # SpreadProjectile uses degrees, not radians
        proj = SpreadProjectile(100, 100, 90, 5, (255, 0, 0))
        assert proj.rect.centerx == 100
        assert proj.rect.centery == 100

    def test_spread_projectile_moves_at_angle(self):
        """Test that spread projectile moves at specified angle."""
        # Angle 90 degrees points straight down in pygame coordinate system
        proj = SpreadProjectile(100, 100, 90, 10, (255, 0, 0))  # Higher speed for visible movement
        initial_y = proj.rect.centery
        proj.update()
        assert proj.rect.centery > initial_y  # Moving down
