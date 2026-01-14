"""Main game logic and game loop."""
import pygame
import json
import os
import random
from src.resource_path import get_assets_path
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, BLACK, WHITE,
    ENEMY_ROWS, ENEMY_COLS, ENEMY_PADDING, ENEMY_DROP_SPEED, ENEMY_SPEED,
    STATE_MENU, STATE_PLAYING, STATE_PAUSED, STATE_GAME_OVER, STATE_UPGRADE_SELECT, STATE_SHIP_SELECT,
    SAVE_FILE, WAVE_DIFFICULTY_MULTIPLIER, MAX_ENEMY_SPEED,
    UPGRADE_DROP_CHANCE, UPGRADE_DOUBLE_SHOT, UPGRADE_TRIPLE_SHOT, UPGRADE_RAPID_FIRE,
    UPGRADE_PIERCING, UPGRADE_DAMAGE_BOOST,
    ENEMY_COLLISION_DAMAGE, ENEMY_PROJECTILE_DAMAGE, BOSS_COLLISION_DAMAGE, BOSS_PROJECTILE_DAMAGE,
    BOSS_LASER_DAMAGE, POINTS_PER_UPGRADE, SHIP_STANDARD, SHIP_CONFIGS
)
from src.entities import Player, Bullet, Enemy, Boss, Upgrade, BossProjectile, SpreadProjectile, HomingProjectile, LaserBeam, Explosion, BossDeathExplosion, create_enemy_wave, LaserPortManager, SeekerMissile, PlasmaBeam, RefractorWave, AmmoDrop, AMMO_SEEKER_MISSILE, AMMO_PLASMA_FUEL, AMMO_REFRACTOR_CHARGE
from src.entities.enemy import ENEMY_TANK
from src.config import LASER_DAMAGE, PLASMA_LASER_DAMAGE, SEEKER_MISSILE_SPLASH_RADIUS, SEEKER_MISSILE_SPLASH_DAMAGE, BOSS_AMMO_DROP_GUARANTEED
from src.ui import MainMenu, PauseMenu, UpgradeMenu, ShipSelectMenu
from src.sound_manager import SoundManager


class Game:
    """Main game class handling the game loop and state."""

    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Galaga Clone")
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        self.state = STATE_MENU

        # Load assets
        self.load_assets()

        # Initialize sound manager
        self.sound_manager = SoundManager()

        # Initialize UI
        self.main_menu = MainMenu()
        self.pause_menu = PauseMenu()
        self.upgrade_menu = UpgradeMenu()
        self.ship_select_menu = ShipSelectMenu()

        # Selected ship type
        self.selected_ship_type = SHIP_STANDARD

        # Game objects will be initialized when starting a new game
        self.player = None
        self.all_sprites = None
        self.bullets = None
        self.enemies = None
        self.upgrades = None
        self.boss = None
        self.score = 0
        self.wave = 1
        self.boss_active = False
        self.current_enemy_speed = ENEMY_SPEED

        # Shooting cooldown
        self.last_shot_time = 0
        self.shot_cooldown = 250  # milliseconds
        self.base_shot_cooldown = 250

        # Scrolling background
        self.bg_y1 = 0
        self.bg_y2 = -SCREEN_HEIGHT
        self.bg_scroll_speed = 2

        # Upgrade tracking
        self.last_upgrade_threshold = 0  # Score threshold when last upgrade was earned
        self.upgrade_count = 0  # Number of upgrades earned (for cumulative requirements)

        # Laser port manager (wave-based hazard)
        self.laser_port_manager = None

    def load_assets(self):
        """Load game assets."""
        self.assets = {}
        asset_path = get_assets_path()

        # Try to load images, fall back to None if not found
        try:
            self.assets["background"] = pygame.image.load(
                os.path.join(asset_path, "background.png")
            ).convert()
            self.assets["background"] = pygame.transform.scale(
                self.assets["background"], (SCREEN_WIDTH, SCREEN_HEIGHT)
            )
        except (pygame.error, FileNotFoundError):
            self.assets["background"] = None

        try:
            self.assets["player"] = pygame.image.load(
                os.path.join(asset_path, "player.png")
            ).convert_alpha()
        except (pygame.error, FileNotFoundError):
            self.assets["player"] = None

        try:
            self.assets["enemy"] = pygame.image.load(
                os.path.join(asset_path, "enemy.png")
            ).convert_alpha()
        except (pygame.error, FileNotFoundError):
            self.assets["enemy"] = None

        try:
            self.assets["bullet"] = pygame.image.load(
                os.path.join(asset_path, "bullet.png")
            ).convert_alpha()
        except (pygame.error, FileNotFoundError):
            self.assets["bullet"] = None

        try:
            self.assets["boss"] = pygame.image.load(
                os.path.join(asset_path, "boss.png")
            ).convert_alpha()
        except (pygame.error, FileNotFoundError):
            self.assets["boss"] = None

        # Load boss sprite sheets for animation
        self.assets["boss_sheets"] = []
        for sheet_name in ["boss1.png", "boss2.png"]:
            try:
                sheet = pygame.image.load(
                    os.path.join(asset_path, sheet_name)
                ).convert_alpha()
                self.assets["boss_sheets"].append(sheet)
            except (pygame.error, FileNotFoundError):
                pass  # Sprite sheet not available

    def start_new_game(self):
        """Initialize a new game."""
        self.all_sprites = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.upgrades = pygame.sprite.Group()
        self.boss_projectiles = pygame.sprite.Group()
        self.homing_projectiles = pygame.sprite.Group()  # Separate group for homing projectiles
        self.laser_beams = pygame.sprite.Group()  # Separate group for laser beams
        self.explosions = pygame.sprite.Group()
        self.enemy_projectiles = pygame.sprite.Group()  # Projectiles fired by enemies
        self.seeker_missiles = pygame.sprite.Group()  # Player seeker missiles
        self.ammo_drops = pygame.sprite.Group()  # Ammo pickups for new weapons

        # Player special weapon visuals
        self.plasma_beam = None
        self.refractor_wave = None

        # Create player with selected ship type
        ship_type = getattr(self, 'selected_ship_type', None)
        self.player = Player(self.assets.get("player"), ship_type=ship_type)
        self.all_sprites.add(self.player)

        # Reset wave system
        self.wave = 1
        self.boss_active = False
        self.boss = None
        self.current_enemy_speed = ENEMY_SPEED
        self.shot_cooldown = self.base_shot_cooldown

        # Create enemies
        self.spawn_enemies()

        self.score = 0
        self.state = STATE_PLAYING

        # Reset background scroll position
        self.bg_y1 = 0
        self.bg_y2 = -SCREEN_HEIGHT

        # Reset upgrade tracking
        self.last_upgrade_threshold = 0
        self.upgrade_count = 0

        # Initialize laser port manager
        self.laser_port_manager = LaserPortManager()
        self.laser_port_manager.setup_for_wave(self.wave)

    def spawn_enemies(self):
        """Spawn a grid of enemies with wave-based speed and varied types."""
        # Calculate enemy speed based on wave
        self.current_enemy_speed = min(
            ENEMY_SPEED * (WAVE_DIFFICULTY_MULTIPLIER ** (self.wave - 1)),
            MAX_ENEMY_SPEED
        )
        # Create wave with varied enemy types
        enemies = create_enemy_wave(
            self.wave,
            self.current_enemy_speed,
            self.assets.get("enemy")
        )
        for enemy in enemies:
            self.enemies.add(enemy)
            self.all_sprites.add(enemy)

        # Update laser ports for new wave
        if self.laser_port_manager:
            self.laser_port_manager.setup_for_wave(self.wave)

    def spawn_boss(self):
        """Spawn a boss for the current wave."""
        self.boss = Boss(
            self.wave,
            self.assets.get("boss"),
            sprite_sheets=self.assets.get("boss_sheets", [])
        )
        self.all_sprites.add(self.boss)
        self.boss_active = True

    def handle_events(self):
        """Handle pygame events."""
        mouse_pos = pygame.mouse.get_pos()
        mouse_clicked = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_clicked = True
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.state == STATE_PLAYING:
                        self.state = STATE_PAUSED
                    elif self.state == STATE_PAUSED:
                        self.state = STATE_PLAYING

        # Handle menu interactions
        if self.state == STATE_MENU:
            self.main_menu.update(mouse_pos)
            action = self.main_menu.handle_click(mouse_pos, mouse_clicked)
            if action == "new_game":
                # Show ship selection screen instead of starting immediately
                self.ship_select_menu.select_ships()
                self.state = STATE_SHIP_SELECT
            elif action == "load_game":
                if self.load_game():
                    self.state = STATE_PLAYING
            elif action == "quit":
                self.running = False
        elif self.state == STATE_SHIP_SELECT:
            # Handle ship selection
            self.ship_select_menu.update(mouse_pos)
            selected_ship = self.ship_select_menu.handle_click(mouse_pos, mouse_clicked)
            if selected_ship:
                self.selected_ship_type = selected_ship
                self.start_new_game()
        elif self.state == STATE_PAUSED:
            self.pause_menu.update(mouse_pos)
            action = self.pause_menu.handle_click(mouse_pos, mouse_clicked)
            if action == "resume":
                self.state = STATE_PLAYING
            elif action == "save":
                success = self.save_game()
                self.pause_menu.show_save_message(success)
            elif action == "quit_to_menu":
                self.state = STATE_MENU
        elif self.state == STATE_UPGRADE_SELECT:
            self.upgrade_menu.update(mouse_pos)
            selected = self.upgrade_menu.handle_click(mouse_pos, mouse_clicked)
            if selected:
                self.player.apply_permanent_upgrade(selected)
                self.state = STATE_PLAYING

    def update(self):
        """Update game state."""
        if self.state != STATE_PLAYING:
            return

        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()

        # Update player with mouse buttons for new weapons
        self.player.update(keys, mouse_buttons)

        # Auto-fire: Handle automatic shooting with ship turret speed and rapid fire upgrade
        current_time = pygame.time.get_ticks()
        rapid_level = self.player.get_permanent_upgrade_level(UPGRADE_RAPID_FIRE)
        if self.player.gun_upgrade == UPGRADE_RAPID_FIRE:
            rapid_level += 1
        # Apply ship's turret speed multiplier first (higher = faster = shorter cooldown)
        effective_cooldown = int(self.shot_cooldown / self.player.turret_speed_mult)
        # Each rapid fire level reduces cooldown by 30% (multiplicative)
        for _ in range(rapid_level):
            effective_cooldown = int(effective_cooldown * 0.7)

        # Auto-fire: Player automatically fires
        if current_time - self.last_shot_time > effective_cooldown:
            self.shoot()
            self.last_shot_time = current_time

        # Handle seeker missile (Spacebar)
        if keys[pygame.K_SPACE] and self.player.can_fire_missile():
            if self.player.fire_missile():
                missile = SeekerMissile(self.player.rect.centerx, self.player.rect.top)
                self.seeker_missiles.add(missile)
                self.all_sprites.add(missile)
                self.sound_manager.play('player_shoot')

        # Update seeker missiles
        targets = list(self.enemies) + ([self.boss] if self.boss else [])
        for missile in self.seeker_missiles:
            missile.update(targets)

        # Check seeker missile collisions
        self._handle_seeker_missile_collisions()

        # Handle plasma beam visual
        if self.player.plasma_active:
            if self.plasma_beam is None:
                self.plasma_beam = PlasmaBeam(self.player.rect)
            self.plasma_beam.update(self.player.rect)
            # Check plasma damage
            if self.player.should_deal_plasma_damage():
                self._handle_plasma_damage()
        else:
            self.plasma_beam = None

        # Handle refractor wave visual
        if self.player.refractor_active:
            if self.refractor_wave is None:
                self.refractor_wave = RefractorWave(self.player.rect)
            self.refractor_wave.update(self.player.rect)
            # Handle projectile reflection
            self._handle_projectile_reflection()
        else:
            self.refractor_wave = None

        # Update bullets
        self.bullets.update()

        # Update upgrades
        self.upgrades.update()

        # Update explosions
        self.explosions.update()

        # Check player-upgrade collision
        upgrade_hits = pygame.sprite.spritecollide(self.player, self.upgrades, True)
        for upgrade in upgrade_hits:
            self.player.apply_upgrade(upgrade.upgrade_type)
            self.sound_manager.play('upgrade_pickup')

        # Update ammo drops
        self.ammo_drops.update()

        # Check player-ammo collision
        ammo_hits = pygame.sprite.spritecollide(self.player, self.ammo_drops, True)
        for ammo in ammo_hits:
            if ammo.ammo_type == AMMO_SEEKER_MISSILE:
                self.player.refill_missiles()
            elif ammo.ammo_type == AMMO_PLASMA_FUEL:
                self.player.refill_plasma()
            elif ammo.ammo_type == AMMO_REFRACTOR_CHARGE:
                self.player.refill_refractor()
            self.sound_manager.play('upgrade_pickup')

        # Update laser ports (wave-based hazard system)
        if self.laser_port_manager:
            self.laser_port_manager.update()
            # Check player collision with laser port beams
            laser_damage = self.laser_port_manager.check_player_collision(self.player)
            if laser_damage > 0:
                if not self.player.take_damage(laser_damage):
                    self.sound_manager.play('game_over')
                    self.state = STATE_GAME_OVER
                else:
                    self.sound_manager.play('player_hit')

        if self.boss_active and self.boss:
            # Boss phase
            self.boss.update()

            # Boss attacks
            if self.boss.should_attack():
                attacks = self.boss.get_attack(
                    self.player.rect.centerx,
                    self.player.rect.centery
                )
                for attack in attacks:
                    if attack['type'] == 'aimed':
                        proj = BossProjectile(
                            attack['x'], attack['y'],
                            attack['target_x'], attack['target_y'],
                            attack['speed'], attack['color']
                        )
                        self.boss_projectiles.add(proj)
                        self.all_sprites.add(proj)
                    elif attack['type'] == 'homing':
                        proj = HomingProjectile(
                            attack['x'], attack['y'],
                            attack['target_x'], attack['target_y'],
                            attack['speed'], attack['color']
                        )
                        self.homing_projectiles.add(proj)
                        self.all_sprites.add(proj)
                    elif attack['type'] == 'laser':
                        laser = LaserBeam(
                            attack['x'], attack['y'],
                            attack['width'], attack['color']
                        )
                        self.laser_beams.add(laser)
                        self.all_sprites.add(laser)
                    else:  # spread
                        proj = SpreadProjectile(
                            attack['x'], attack['y'],
                            attack['angle'], attack['speed'], attack['color']
                        )
                        self.boss_projectiles.add(proj)
                        self.all_sprites.add(proj)

            # Update boss projectiles
            self.boss_projectiles.update()

            # Update homing projectiles (they need player position for tracking)
            for homing in self.homing_projectiles:
                homing.update(self.player.rect)

            # Update laser beams
            self.laser_beams.update()

            # Check bullet-boss collision
            # Damage boost adds extra damage per level
            damage_boost = self.player.get_permanent_upgrade_level(UPGRADE_DAMAGE_BOOST)
            boss_damage = 1 + damage_boost

            # Check collisions manually to support piercing with single-hit tracking
            for bullet in list(self.bullets):
                if not self.boss or not pygame.sprite.collide_rect(bullet, self.boss):
                    continue

                # Skip if bullet already hit this boss
                if bullet.has_hit_enemy(self.boss):
                    continue

                # Mark boss as hit
                bullet.mark_enemy_hit(self.boss)

                # Spawn explosion at hit location
                explosion = Explosion(bullet.rect.centerx, bullet.rect.centery, "small")
                self.explosions.add(explosion)
                self.all_sprites.add(explosion)

                # Check if bullet can pierce through boss
                if bullet.can_pierce():
                    bullet.record_pierce()
                else:
                    bullet.kill()

                if self.boss.take_damage(boss_damage):
                    # Boss defeated - spawn dramatic boss death explosion
                    self.sound_manager.play('boss_killed')
                    boss_color = self.boss.config.get('color', (255, 100, 100))
                    boss_death_explosion = BossDeathExplosion(
                        self.boss.rect.centerx,
                        self.boss.rect.centery,
                        boss_color
                    )
                    self.explosions.add(boss_death_explosion)
                    self.all_sprites.add(boss_death_explosion)

                    self.score += 1000 * self.wave

                    # Guaranteed ammo drops on boss defeat
                    if BOSS_AMMO_DROP_GUARANTEED:
                        for ammo_type in [AMMO_SEEKER_MISSILE, AMMO_PLASMA_FUEL, AMMO_REFRACTOR_CHARGE]:
                            ammo = AmmoDrop(ammo_type)
                            self.ammo_drops.add(ammo)
                            self.all_sprites.add(ammo)

                    self.all_sprites.remove(self.boss)
                    # Clear boss projectiles
                    for proj in self.boss_projectiles:
                        self.all_sprites.remove(proj)
                    self.boss_projectiles.empty()
                    # Clear homing projectiles
                    for proj in self.homing_projectiles:
                        self.all_sprites.remove(proj)
                    self.homing_projectiles.empty()
                    # Clear laser beams
                    for laser in self.laser_beams:
                        self.all_sprites.remove(laser)
                    self.laser_beams.empty()
                    self.boss = None
                    self.boss_active = False
                    self.wave += 1
                    self.spawn_enemies()
                    break
                else:
                    # Boss was hit but not killed
                    self.sound_manager.play('boss_hit')

            # Check player-boss collision
            if self.boss and self.boss.rect.colliderect(self.player.rect):
                if not self.player.take_damage(BOSS_COLLISION_DAMAGE):
                    self.sound_manager.play('game_over')
                    self.state = STATE_GAME_OVER
                else:
                    self.sound_manager.play('player_hit')

            # Check player-projectile collision (boss projectiles)
            hit_projectiles = pygame.sprite.spritecollide(self.player, self.boss_projectiles, True)
            for proj in hit_projectiles:
                if not self.player.take_damage(BOSS_PROJECTILE_DAMAGE):
                    self.sound_manager.play('game_over')
                    self.state = STATE_GAME_OVER
                    break
                else:
                    self.sound_manager.play('player_hit')

            # Check player-homing projectile collision
            hit_homing = pygame.sprite.spritecollide(self.player, self.homing_projectiles, True)
            for proj in hit_homing:
                if not self.player.take_damage(BOSS_PROJECTILE_DAMAGE):
                    self.sound_manager.play('game_over')
                    self.state = STATE_GAME_OVER
                    break
                else:
                    self.sound_manager.play('player_hit')

            # Check player-laser collision
            for laser in self.laser_beams:
                if laser.is_damaging():
                    damage_rect = laser.get_damage_rect()
                    if damage_rect and damage_rect.colliderect(self.player.rect):
                        # Laser does high damage with a cooldown between hits
                        laser.apply_damage()  # Start cooldown
                        if not self.player.take_damage(BOSS_LASER_DAMAGE):
                            self.sound_manager.play('game_over')
                            self.state = STATE_GAME_OVER
                            break
                        else:
                            self.sound_manager.play('player_hit')
        else:
            # Normal enemy phase
            self.enemies.update()

            # Check if enemies should reverse direction
            for enemy in self.enemies:
                if enemy.rect.right >= SCREEN_WIDTH or enemy.rect.left <= 0:
                    for e in self.enemies:
                        e.reverse_direction(ENEMY_DROP_SPEED)
                    break

            # Handle enemy attacks (triangle/zigzag enemies)
            for enemy in self.enemies:
                projectile_data = enemy.get_projectile(
                    self.player.rect.centerx,
                    self.player.rect.centery
                )
                if projectile_data:
                    proj = BossProjectile(
                        projectile_data['x'],
                        projectile_data['y'],
                        projectile_data['target_x'],
                        projectile_data['target_y'],
                        projectile_data['speed'],
                        projectile_data['color']
                    )
                    self.enemy_projectiles.add(proj)
                    self.all_sprites.add(proj)

            # Update enemy projectiles
            self.enemy_projectiles.update()

            # Check player-enemy projectile collision
            hit_enemy_projs = pygame.sprite.spritecollide(self.player, self.enemy_projectiles, True)
            for proj in hit_enemy_projs:
                if not self.player.take_damage(ENEMY_PROJECTILE_DAMAGE):
                    self.sound_manager.play('game_over')
                    self.state = STATE_GAME_OVER
                    break
                else:
                    self.sound_manager.play('player_hit')

            # Check bullet-enemy collisions
            # Damage boost adds extra damage per level
            # Check collisions manually to support piercing with single-hit tracking
            for bullet in list(self.bullets):
                collided_enemies = pygame.sprite.spritecollide(bullet, self.enemies, False)
                for enemy in collided_enemies:
                    # Skip enemies already hit by this bullet (piercing protection)
                    if bullet.has_hit_enemy(enemy):
                        continue

                    # Mark this enemy as hit by this bullet
                    bullet.mark_enemy_hit(enemy)

                    # Spawn explosion at hit location
                    explosion = Explosion(bullet.rect.centerx, bullet.rect.centery, "small")
                    self.explosions.add(explosion)
                    self.all_sprites.add(explosion)

                    # Use bullet's damage (includes ship turret damage and upgrades)
                    if enemy.take_damage(bullet.damage):
                        # Enemy destroyed
                        self.score += enemy.score_value
                        self.sound_manager.play('enemy_killed')

                        # Spawn death explosion - larger for tanks
                        if enemy.enemy_type == ENEMY_TANK:
                            death_explosion = Explosion(enemy.rect.centerx, enemy.rect.centery, "tank")
                        else:
                            death_explosion = Explosion(enemy.rect.centerx, enemy.rect.centery, "large")
                        self.explosions.add(death_explosion)
                        self.all_sprites.add(death_explosion)

                        # Use enemy's drop chance
                        if enemy.should_drop_upgrade():
                            upgrade = Upgrade(enemy.rect.centerx, enemy.rect.centery)
                            self.upgrades.add(upgrade)
                            self.all_sprites.add(upgrade)

                        # Chance to drop ammo
                        if AmmoDrop.should_drop():
                            ammo = AmmoDrop()
                            self.ammo_drops.add(ammo)
                            self.all_sprites.add(ammo)

                        enemy.kill()
                    else:
                        # Enemy was hit but not killed
                        self.sound_manager.play('enemy_hit')

                    # Check if bullet can pierce through this enemy
                    if bullet.can_pierce():
                        bullet.record_pierce()
                        # Continue to next enemy (bullet pierces through)
                    else:
                        # Bullet cannot pierce (or has pierced max enemies), destroy it
                        bullet.kill()
                        break  # Bullet is gone, stop checking enemies

            # Check if all enemies are destroyed - spawn boss
            if len(self.enemies) == 0:
                self.spawn_boss()

            # Check player-enemy collision
            enemy_hit = pygame.sprite.spritecollideany(self.player, self.enemies)
            if enemy_hit:
                if not self.player.take_damage(ENEMY_COLLISION_DAMAGE):
                    self.sound_manager.play('game_over')
                    self.state = STATE_GAME_OVER
                else:
                    self.sound_manager.play('player_hit')
                # Also destroy the enemy on collision
                enemy_hit.kill()

            # Enemies now wraparound to top when reaching bottom (handled in Enemy.update)

        # Check if player earned a new upgrade (cumulative requirements: 10k, 30k, 60k, 100k...)
        # Each upgrade requires progressively more points:
        # Upgrade 1: 10k, Upgrade 2: 10k + 20k = 30k, Upgrade 3: 30k + 30k = 60k, etc.
        # Formula: threshold = sum(10k * i for i in 1 to n) = 10k * n * (n+1) / 2
        next_upgrade_num = self.upgrade_count + 1
        next_threshold = POINTS_PER_UPGRADE * next_upgrade_num * (next_upgrade_num + 1) // 2
        if self.score >= next_threshold:
            self.upgrade_count += 1
            self.last_upgrade_threshold = next_threshold
            self.upgrade_menu.select_random_upgrades()  # Select 3 random upgrades
            self.state = STATE_UPGRADE_SELECT

    def shoot(self):
        """Fire bullet(s) from the player based on gun upgrade (permanent + temporary) and ship type."""
        bullets_to_create = []

        # Calculate total upgrade levels (permanent + temporary)
        double_level = self.player.get_permanent_upgrade_level(UPGRADE_DOUBLE_SHOT)
        triple_level = self.player.get_permanent_upgrade_level(UPGRADE_TRIPLE_SHOT)
        piercing_level = self.player.get_permanent_upgrade_level(UPGRADE_PIERCING)

        # Add base piercing from ship type (e.g., piercer ship)
        piercing_level += self.player.base_piercing

        # Add 1 level if temporary upgrade is active
        if self.player.gun_upgrade == UPGRADE_DOUBLE_SHOT:
            double_level += 1
        elif self.player.gun_upgrade == UPGRADE_TRIPLE_SHOT:
            triple_level += 1

        # Calculate bullet positions based on combined upgrade levels
        # Start with ship's base turret count
        total_bullets = self.player.turret_count
        if triple_level > 0:
            total_bullets += triple_level * 2  # Triple adds 2 bullets per level
        if double_level > 0:
            total_bullets += double_level  # Double adds 1 bullet per level

        # Create bullets spread horizontally
        if total_bullets == 1:
            bullets_to_create.append((self.player.rect.centerx, self.player.rect.top))
        else:
            spacing = 15
            total_width = (total_bullets - 1) * spacing
            start_x = self.player.rect.centerx - total_width // 2
            for i in range(total_bullets):
                x = start_x + i * spacing
                bullets_to_create.append((x, self.player.rect.top))

        # Calculate damage with ship's turret damage modifier
        base_damage = self.player.turret_damage
        damage_upgrade = self.player.get_permanent_upgrade_level(UPGRADE_DAMAGE_BOOST)
        total_damage = base_damage + damage_upgrade

        for x, y in bullets_to_create:
            bullet = Bullet(x, y, self.assets.get("bullet"), piercing_level, damage=total_damage)
            self.bullets.add(bullet)
            self.all_sprites.add(bullet)

        # Play shooting sound
        self.sound_manager.play('player_shoot')

    def _handle_seeker_missile_collisions(self):
        """Handle seeker missile collisions with enemies and boss."""
        import math

        for missile in list(self.seeker_missiles):
            hit_enemy = None
            hit_boss = False

            # Check enemy collision
            for enemy in self.enemies:
                if missile.rect.colliderect(enemy.rect):
                    # Check if close enough (within 5 pixels)
                    dx = missile.rect.centerx - enemy.rect.centerx
                    dy = missile.rect.centery - enemy.rect.centery
                    dist = math.sqrt(dx*dx + dy*dy)
                    if dist <= 20:  # Close enough for explosion
                        hit_enemy = enemy
                        break

            # Check boss collision
            if not hit_enemy and self.boss:
                if missile.rect.colliderect(self.boss.rect):
                    hit_boss = True

            if hit_enemy or hit_boss:
                # Create explosion
                explosion = Explosion(missile.rect.centerx, missile.rect.centery, "large")
                self.explosions.add(explosion)
                self.all_sprites.add(explosion)

                # Deal primary damage
                if hit_enemy:
                    if hit_enemy.take_damage(missile.damage):
                        self.score += hit_enemy.score_value
                        self.sound_manager.play('enemy_killed')
                        death_explosion = Explosion(hit_enemy.rect.centerx, hit_enemy.rect.centery, "large")
                        self.explosions.add(death_explosion)
                        self.all_sprites.add(death_explosion)
                        hit_enemy.kill()
                    else:
                        self.sound_manager.play('enemy_hit')
                elif hit_boss:
                    if self.boss.take_damage(missile.damage):
                        # Boss killed
                        self.sound_manager.play('boss_killed')
                        self.score += 1000 * self.wave
                        # Boss death handled elsewhere
                    else:
                        self.sound_manager.play('boss_hit')

                # Deal splash damage to nearby enemies
                for enemy in self.enemies:
                    if enemy == hit_enemy:
                        continue
                    dx = missile.rect.centerx - enemy.rect.centerx
                    dy = missile.rect.centery - enemy.rect.centery
                    dist = math.sqrt(dx*dx + dy*dy)
                    if dist <= SEEKER_MISSILE_SPLASH_RADIUS:
                        if enemy.take_damage(SEEKER_MISSILE_SPLASH_DAMAGE):
                            self.score += enemy.score_value
                            death_explosion = Explosion(enemy.rect.centerx, enemy.rect.centery, "small")
                            self.explosions.add(death_explosion)
                            self.all_sprites.add(death_explosion)
                            enemy.kill()

                # Remove missile
                missile.kill()

    def _handle_plasma_damage(self):
        """Handle plasma laser damage to enemies and boss."""
        beam_rect = self.player.get_plasma_beam_rect()
        if not beam_rect:
            return

        # Check enemies
        for enemy in self.enemies:
            if beam_rect.colliderect(enemy.rect):
                if enemy.take_damage(PLASMA_LASER_DAMAGE):
                    self.score += enemy.score_value
                    self.sound_manager.play('enemy_killed')
                    death_explosion = Explosion(enemy.rect.centerx, enemy.rect.centery, "small")
                    self.explosions.add(death_explosion)
                    self.all_sprites.add(death_explosion)
                    enemy.kill()
                else:
                    self.sound_manager.play('enemy_hit')

        # Check boss
        if self.boss and beam_rect.colliderect(self.boss.rect):
            if self.boss.take_damage(PLASMA_LASER_DAMAGE):
                self.sound_manager.play('boss_killed')
                self.score += 1000 * self.wave
            else:
                self.sound_manager.play('boss_hit')

    def _handle_projectile_reflection(self):
        """Handle refractor wave reflecting enemy projectiles."""
        import math

        # Check boss projectiles
        for proj in list(self.boss_projectiles):
            if self.player.can_reflect_projectile(proj):
                self.player.reflect_projectile(proj)
                # Reverse projectile direction
                proj.vx = -proj.vx
                proj.vy = -proj.vy
                # Change color to indicate reflected
                proj.image.fill((100, 200, 255))

        # Check enemy projectiles
        for proj in list(self.enemy_projectiles):
            if self.player.can_reflect_projectile(proj):
                self.player.reflect_projectile(proj)
                # Reverse projectile direction
                proj.vx = -proj.vx
                proj.vy = -proj.vy
                proj.image.fill((100, 200, 255))

        # Check homing projectiles
        for proj in list(self.homing_projectiles):
            if self.player.can_reflect_projectile(proj):
                self.player.reflect_projectile(proj)
                proj.vx = -proj.vx
                proj.vy = -proj.vy
                proj.image.fill((100, 200, 255))

    def draw(self):
        """Draw the game."""
        if self.state == STATE_MENU:
            self.main_menu.draw(self.screen)
        elif self.state == STATE_SHIP_SELECT:
            # Draw background
            self.screen.fill(BLACK)
            if self.assets.get("background"):
                self.screen.blit(self.assets["background"], (0, 0))
            # Draw ship selection menu
            self.ship_select_menu.draw(self.screen)
        elif self.state == STATE_PLAYING or self.state == STATE_PAUSED or self.state == STATE_UPGRADE_SELECT:
            # Draw scrolling background
            if self.assets.get("background"):
                # Draw two copies of the background for seamless scrolling
                self.screen.blit(self.assets["background"], (0, int(self.bg_y1)))
                self.screen.blit(self.assets["background"], (0, int(self.bg_y2)))

                # Only scroll when playing
                if self.state == STATE_PLAYING:
                    self.bg_y1 += self.bg_scroll_speed
                    self.bg_y2 += self.bg_scroll_speed

                    # Reset positions for seamless loop
                    if self.bg_y1 >= SCREEN_HEIGHT:
                        self.bg_y1 = self.bg_y2 - SCREEN_HEIGHT
                    if self.bg_y2 >= SCREEN_HEIGHT:
                        self.bg_y2 = self.bg_y1 - SCREEN_HEIGHT
            else:
                self.screen.fill(BLACK)

            # Draw all sprites
            self.all_sprites.draw(self.screen)

            # Draw seeker missile trails
            for missile in self.seeker_missiles:
                missile.draw_trail(self.screen)

            # Draw plasma beam if active
            if self.plasma_beam:
                self.screen.blit(self.plasma_beam.image, self.plasma_beam.rect)

            # Draw refractor wave if active
            if self.refractor_wave:
                self.screen.blit(self.refractor_wave.image, self.refractor_wave.rect)

            # Draw laser ports and their beams
            if self.laser_port_manager:
                self.laser_port_manager.draw(self.screen)

            # Draw player visual effects (engine glow, shield, etc.)
            if self.player:
                self.player.draw_effects(self.screen)

            # Draw score and wave
            font = pygame.font.Font(None, 36)
            score_text = font.render(f"Score: {self.score}", True, WHITE)
            self.screen.blit(score_text, (10, 10))

            wave_text = font.render(f"Wave: {self.wave}", True, WHITE)
            self.screen.blit(wave_text, (SCREEN_WIDTH - 120, 10))

            # Draw boss health bar if boss is active
            if self.boss_active and self.boss:
                self.boss.draw_health_bar(self.screen)

            # Draw upgrade indicator if player has upgrade
            if self.player.gun_upgrade:
                upgrade_font = pygame.font.Font(None, 24)
                upgrade_name = self.player.gun_upgrade.replace("_", " ").title()
                # Show duration in seconds instead of shots
                duration_secs = self.player.upgrade_duration / 60.0
                upgrade_text = upgrade_font.render(
                    f"Upgrade: {upgrade_name} ({duration_secs:.1f}s)",
                    True, (0, 255, 255)
                )
                self.screen.blit(upgrade_text, (10, 40))

            # Draw player HP bar
            self.player.draw_hp_bar(self.screen)

            # Draw pause menu
            if self.state == STATE_PAUSED:
                self.pause_menu.draw(self.screen)

            # Draw upgrade selection menu
            if self.state == STATE_UPGRADE_SELECT:
                self.upgrade_menu.draw(self.screen, self.player.permanent_upgrades)

        elif self.state == STATE_GAME_OVER:
            self.screen.fill(BLACK)
            font = pygame.font.Font(None, 72)
            game_over_text = font.render("GAME OVER", True, WHITE)
            text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(game_over_text, text_rect)

            score_font = pygame.font.Font(None, 48)
            final_score = score_font.render(f"Final Score: {self.score}", True, WHITE)
            score_rect = final_score.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
            self.screen.blit(final_score, score_rect)

            restart_font = pygame.font.Font(None, 36)
            restart_text = restart_font.render("Press ENTER to return to menu", True, WHITE)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
            self.screen.blit(restart_text, restart_rect)

            # Handle return to menu
            keys = pygame.key.get_pressed()
            if keys[pygame.K_RETURN]:
                self.state = STATE_MENU

        pygame.display.flip()

    def save_game(self):
        """Save the current game state."""
        if not self.player or self.state != STATE_PLAYING:
            return False

        save_data = {
            "score": self.score,
            "wave": self.wave,
            "boss_active": self.boss_active,
            "player": self.player.get_save_data(),
            "enemies": [e.get_save_data() for e in self.enemies],
            "last_upgrade_threshold": self.last_upgrade_threshold,
            "upgrade_count": self.upgrade_count
        }

        if self.boss_active and self.boss:
            save_data["boss"] = self.boss.get_save_data()

        if self.laser_port_manager:
            save_data["laser_ports"] = self.laser_port_manager.get_save_data()

        try:
            with open(SAVE_FILE, "w") as f:
                json.dump(save_data, f)
            return True
        except IOError:
            return False

    def load_game(self):
        """Load a saved game."""
        if not os.path.exists(SAVE_FILE):
            return False

        try:
            with open(SAVE_FILE, "r") as f:
                save_data = json.load(f)

            # Initialize game objects
            self.all_sprites = pygame.sprite.Group()
            self.bullets = pygame.sprite.Group()
            self.enemies = pygame.sprite.Group()
            self.upgrades = pygame.sprite.Group()
            self.boss_projectiles = pygame.sprite.Group()
            self.homing_projectiles = pygame.sprite.Group()
            self.laser_beams = pygame.sprite.Group()
            self.explosions = pygame.sprite.Group()
            self.enemy_projectiles = pygame.sprite.Group()
            self.seeker_missiles = pygame.sprite.Group()
            self.ammo_drops = pygame.sprite.Group()

            # Reset weapon visuals
            self.plasma_beam = None
            self.refractor_wave = None

            # Load player with saved ship type
            player_data = save_data["player"]
            ship_type = player_data.get("ship_type")
            self.player = Player(self.assets.get("player"), ship_type=ship_type)
            self.player.load_save_data(player_data)
            self.all_sprites.add(self.player)

            # Load wave info
            self.wave = save_data.get("wave", 1)
            self.boss_active = save_data.get("boss_active", False)
            self.current_enemy_speed = min(
                ENEMY_SPEED * (WAVE_DIFFICULTY_MULTIPLIER ** (self.wave - 1)),
                MAX_ENEMY_SPEED
            )

            # Load enemies
            for enemy_data in save_data["enemies"]:
                enemy_type = enemy_data.get("enemy_type", "basic")
                wave_num = enemy_data.get("wave_number", self.wave)
                enemy = Enemy(
                    enemy_data["x"],
                    enemy_data["y"],
                    self.assets.get("enemy"),
                    enemy_type,
                    wave_num
                )
                enemy.direction = enemy_data["direction"]
                enemy.health = enemy_data.get("health", enemy.max_health)
                enemy.max_health = enemy_data.get("max_health", enemy.health)
                enemy.speed = self.current_enemy_speed
                self.enemies.add(enemy)
                self.all_sprites.add(enemy)

            # Load boss if active
            if self.boss_active and "boss" in save_data:
                boss_data = save_data["boss"]
                boss_type = boss_data.get("boss_type")  # May be None for old saves
                self.boss = Boss(
                    boss_data["wave_number"],
                    self.assets.get("boss"),
                    boss_type,
                    sprite_sheets=self.assets.get("boss_sheets", [])
                )
                self.boss.rect.x = boss_data["x"]
                self.boss.rect.y = boss_data["y"]
                # Handle both old (direction) and new (direction_x/y) save formats
                if "direction_x" in boss_data:
                    self.boss.direction_x = boss_data["direction_x"]
                    self.boss.direction_y = boss_data.get("direction_y", 1)
                else:
                    self.boss.direction_x = boss_data.get("direction", 1)
                self.boss.health = boss_data["health"]
                self.boss.max_health = boss_data["max_health"]
                self.all_sprites.add(self.boss)
            else:
                self.boss = None

            self.score = save_data["score"]
            self.last_upgrade_threshold = save_data.get("last_upgrade_threshold", 0)
            self.upgrade_count = save_data.get("upgrade_count", 0)

            # Load laser port manager
            self.laser_port_manager = LaserPortManager()
            if "laser_ports" in save_data:
                self.laser_port_manager.load_save_data(save_data["laser_ports"])
            else:
                self.laser_port_manager.setup_for_wave(self.wave)

            return True
        except (IOError, json.JSONDecodeError, KeyError):
            return False

    def run(self):
        """Main game loop."""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
