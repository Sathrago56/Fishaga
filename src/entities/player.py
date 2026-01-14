"""Player ship entity."""
import pygame
import math
from src.config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, PLAYER_SPEED, PLAYER_WIDTH, PLAYER_HEIGHT,
    UPGRADE_DOUBLE_SHOT, UPGRADE_TRIPLE_SHOT, UPGRADE_RAPID_FIRE,
    UPGRADE_PIERCING, UPGRADE_DAMAGE_BOOST, UPGRADE_SHIELD, UPGRADE_SPEED_BOOST, UPGRADE_HP_REGEN,
    PLAYER_MAX_HP, PLAYER_INVINCIBILITY_TIME, RED, GREEN,
    POINTS_PER_UPGRADE, ALL_UPGRADES,
    BOOSTER_MAX_FUEL, BOOSTER_REGEN_RATE, BOOSTER_SPEED_MULT,
    SEEKER_MISSILE_AMMO, SEEKER_MISSILE_DAMAGE, SEEKER_MISSILE_SPLASH_DAMAGE, SEEKER_MISSILE_SPLASH_RADIUS,
    PLASMA_LASER_DURATION, PLASMA_LASER_DAMAGE, PLASMA_LASER_TICK,
    REFRACTOR_WAVE_DURATION, REFRACTOR_WAVE_CHARGES,
    UPGRADE_MISSILE_CAPACITY, UPGRADE_MISSILE_DAMAGE, UPGRADE_MISSILE_SPLASH,
    UPGRADE_PLASMA_DURATION, UPGRADE_PLASMA_DAMAGE, UPGRADE_PLASMA_WIDTH,
    UPGRADE_REFRACTOR_CHARGES, UPGRADE_REFRACTOR_DURATION, UPGRADE_REFRACTOR_RADIUS,
    UPGRADE_BOOSTER_CAPACITY, UPGRADE_BOOSTER_REGEN, UPGRADE_BOOSTER_POWER,
    SHIP_STANDARD, SHIP_CONFIGS
)


class Player(pygame.sprite.Sprite):
    """The player's ship."""

    def __init__(self, image=None, ship_type=None):
        super().__init__()

        # Ship type configuration
        self.ship_type = ship_type or SHIP_STANDARD
        self.ship_config = SHIP_CONFIGS.get(self.ship_type, SHIP_CONFIGS[SHIP_STANDARD])

        # Get ship color for tinting
        ship_color = self.ship_config.get('color', (100, 200, 100))

        if image:
            self.base_image = pygame.transform.scale(image, (PLAYER_WIDTH, PLAYER_HEIGHT))
            # Tint the image with ship color
            self.base_image = self._tint_image(self.base_image, ship_color)
        else:
            self.base_image = pygame.Surface((PLAYER_WIDTH, PLAYER_HEIGHT), pygame.SRCALPHA)
            # Draw a basic ship shape with the ship color
            self._draw_ship_shape(self.base_image, ship_color)

        self.original_image = self.base_image.copy()
        self.image = self.original_image.copy()
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 20

        # Apply stat modifications from ship type
        stat_mods = self.ship_config.get('stat_mods', {})
        base_speed = PLAYER_SPEED + stat_mods.get('speed', 0)
        self.speed = base_speed
        self.gun_upgrade = None
        self.upgrade_shots_remaining = 0  # Legacy, kept for backwards compatibility
        self.upgrade_duration = 0  # Duration in frames (new system)
        self.upgrade_duration_max = 600  # 10 seconds at 60 FPS

        # HP system (with ship modifications)
        self.max_hp = PLAYER_MAX_HP + stat_mods.get('hp', 0)
        self.hp = self.max_hp
        self.invincible = False
        self.invincible_timer = 0
        self.flash_timer = 0

        # Ship turret properties
        self.turret_type = self.ship_config.get('turret_type', 'normal')
        self.turret_damage = self.ship_config.get('turret_damage', 1)
        self.turret_speed_mult = self.ship_config.get('turret_speed', 1.0)
        self.turret_count = self.ship_config.get('turret_count', 1)
        self.preferred_upgrades = self.ship_config.get('preferred_upgrades', [])

        # Base piercing from ship type (piercer ship starts with 1)
        self.base_piercing = stat_mods.get('pierce', 0)

        # Persistent upgrades (cumulative levels)
        self.permanent_upgrades = {
            # Basic Turret upgrades
            UPGRADE_DOUBLE_SHOT: 0,  # Level: 0 = none, 1+ = active
            UPGRADE_TRIPLE_SHOT: 0,
            UPGRADE_RAPID_FIRE: 0,
            UPGRADE_PIERCING: 0,
            UPGRADE_DAMAGE_BOOST: 0,
            # Defensive upgrades
            UPGRADE_SHIELD: 0,
            UPGRADE_SPEED_BOOST: 0,
            UPGRADE_HP_REGEN: 0,
            # Seeker Missile upgrades
            UPGRADE_MISSILE_CAPACITY: 0,
            UPGRADE_MISSILE_DAMAGE: 0,
            UPGRADE_MISSILE_SPLASH: 0,
            # Plasma Laser upgrades
            UPGRADE_PLASMA_DURATION: 0,
            UPGRADE_PLASMA_DAMAGE: 0,
            UPGRADE_PLASMA_WIDTH: 0,
            # Refractor Wave upgrades
            UPGRADE_REFRACTOR_CHARGES: 0,
            UPGRADE_REFRACTOR_DURATION: 0,
            UPGRADE_REFRACTOR_RADIUS: 0,
            # Booster upgrades
            UPGRADE_BOOSTER_CAPACITY: 0,
            UPGRADE_BOOSTER_REGEN: 0,
            UPGRADE_BOOSTER_POWER: 0
        }

        # HP regen timer
        self.regen_timer = 0
        self.regen_interval = 60  # frames between regen ticks

        # Track last upgrade state to avoid unnecessary redraws
        self._last_upgrade_state = None

        # Animation timers for visual effects
        self.engine_glow_timer = 0
        self.shield_pulse_timer = 0
        self.exhaust_particles = []  # List of (x, y, lifetime, alpha) tuples

        # New weapon systems (with ship stat mods)
        # Booster system (Left Shift)
        booster_bonus = stat_mods.get('booster', 0)
        self.booster_fuel = BOOSTER_MAX_FUEL + booster_bonus
        self.booster_max_fuel = BOOSTER_MAX_FUEL + booster_bonus
        self.booster_active = False
        self.booster_regen_timer = 0

        # Seeker missiles (Spacebar)
        missile_bonus = stat_mods.get('missiles', 0)
        self.seeker_missiles = SEEKER_MISSILE_AMMO + missile_bonus
        self.seeker_missile_max = SEEKER_MISSILE_AMMO + missile_bonus
        self.seeker_cooldown = 0
        self.seeker_cooldown_max = 30  # 0.5 second between missiles

        # Plasma laser (Left Click)
        plasma_bonus = stat_mods.get('plasma', 0)
        self.plasma_fuel = PLASMA_LASER_DURATION + plasma_bonus
        self.plasma_max_fuel = PLASMA_LASER_DURATION + plasma_bonus
        self.plasma_active = False
        self.plasma_damage_timer = 0

        # Refractor wave (Right Click)
        refractor_bonus = stat_mods.get('refractor', 0)
        self.refractor_charges = REFRACTOR_WAVE_CHARGES + refractor_bonus
        self.refractor_max_charges = REFRACTOR_WAVE_CHARGES + refractor_bonus
        self.refractor_active = False
        self.refractor_timer = 0
        self.reflected_projectiles = []  # Track projectiles that have been reflected

        # Apply initial regen upgrade if healer ship
        if stat_mods.get('regen', 0) > 0:
            self.permanent_upgrades[UPGRADE_HP_REGEN] = stat_mods['regen']

    def _tint_image(self, image, color):
        """Tint an image with a color."""
        tinted = image.copy()
        tint_surf = pygame.Surface(tinted.get_size(), pygame.SRCALPHA)
        tint_surf.fill((*color, 80))  # Semi-transparent tint
        tinted.blit(tint_surf, (0, 0), special_flags=pygame.BLEND_RGBA_ADD)
        return tinted

    def _draw_ship_shape(self, surface, color):
        """Draw a basic ship shape on a surface."""
        width = surface.get_width()
        height = surface.get_height()
        # Draw a triangle ship
        points = [
            (width // 2, 0),  # Nose
            (0, height),      # Left wing
            (width // 4, height - 10),
            (width // 2, height - 5),  # Center rear
            (3 * width // 4, height - 10),
            (width, height),  # Right wing
        ]
        pygame.draw.polygon(surface, color, points)
        # Add cockpit
        pygame.draw.ellipse(surface, (200, 200, 255), (width // 2 - 5, 10, 10, 15))

    def update(self, keys, mouse_buttons=None):
        """Update player position based on key input."""
        if mouse_buttons is None:
            mouse_buttons = (False, False, False)

        # Calculate effective speed with speed boost
        speed_level = self.get_permanent_upgrade_level(UPGRADE_SPEED_BOOST)
        effective_speed = self.speed + (speed_level * 1)  # +1 speed per level

        # Handle booster (Left Shift)
        self.booster_active = False
        booster_max = self.get_booster_max()
        booster_regen = self.get_booster_regen_rate()
        booster_speed = self.get_booster_speed_mult()
        if keys[pygame.K_LSHIFT] and self.booster_fuel > 0:
            self.booster_active = True
            self.booster_fuel -= 1
            effective_speed = int(effective_speed * booster_speed)
            self.booster_regen_timer = 0  # Reset regen timer while boosting
        else:
            # Regenerate booster fuel when not in use
            self.booster_regen_timer += 1
            if self.booster_regen_timer >= booster_regen and self.booster_fuel < booster_max:
                self.booster_fuel += 1
                self.booster_regen_timer = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= effective_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += effective_speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.rect.y -= effective_speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.rect.y += effective_speed

        # Keep player on screen
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
        if self.rect.top < SCREEN_HEIGHT // 2:
            self.rect.top = SCREEN_HEIGHT // 2
        if self.rect.bottom > SCREEN_HEIGHT:
            self.rect.bottom = SCREEN_HEIGHT

        # Handle invincibility
        if self.invincible:
            current_time = pygame.time.get_ticks()
            if current_time - self.invincible_timer >= PLAYER_INVINCIBILITY_TIME:
                self.invincible = False
                self.image = self.original_image.copy()
            else:
                # Flash effect during invincibility
                self.flash_timer += 1
                if self.flash_timer % 10 < 5:
                    self.image.set_alpha(100)
                else:
                    self.image.set_alpha(255)

        # HP regeneration
        regen_level = self.get_permanent_upgrade_level(UPGRADE_HP_REGEN)
        if regen_level > 0 and self.hp < self.max_hp:
            self.regen_timer += 1
            if self.regen_timer >= self.regen_interval:
                self.regen_timer = 0
                self.hp = min(self.hp + regen_level, self.max_hp)  # +1 HP per level per tick

        # Update temporary upgrade duration
        if self.gun_upgrade and self.upgrade_duration > 0:
            self.upgrade_duration -= 1
            if self.upgrade_duration <= 0:
                self.gun_upgrade = None
                self.upgrade_shots_remaining = 0

        # Update animation timers for visual effects
        self.engine_glow_timer = (self.engine_glow_timer + 1) % 60
        self.shield_pulse_timer = (self.shield_pulse_timer + 1) % 90

        # Update exhaust particles
        self._update_exhaust_particles()

        # Update weapon cooldowns
        if self.seeker_cooldown > 0:
            self.seeker_cooldown -= 1

        # Update plasma laser state
        if self.plasma_active:
            self.plasma_fuel -= 1
            self.plasma_damage_timer += 1
            if self.plasma_fuel <= 0:
                self.plasma_active = False
                self.plasma_damage_timer = 0

        # Handle plasma laser activation (Left Click)
        if mouse_buttons[0] and self.plasma_fuel > 0 and not self.plasma_active:
            self.plasma_active = True
            self.plasma_damage_timer = 0
        elif not mouse_buttons[0]:
            self.plasma_active = False

        # Update refractor wave
        if self.refractor_active:
            self.refractor_timer -= 1
            if self.refractor_timer <= 0:
                self.refractor_active = False
                self.reflected_projectiles = []

        # Handle refractor wave activation (Right Click)
        if mouse_buttons[2] and not self.refractor_active and self.refractor_charges > 0:
            self.refractor_active = True
            self.refractor_timer = self.get_refractor_duration()
            self.refractor_charges -= 1
            self.reflected_projectiles = []

    def take_damage(self, damage):
        """Take damage and return True if player is still alive."""
        if self.invincible:
            return True

        # Apply shield damage reduction (15% reduction per level)
        shield_level = self.get_permanent_upgrade_level(UPGRADE_SHIELD)
        if shield_level > 0:
            reduction = min(0.15 * shield_level, 0.75)  # Cap at 75% reduction
            damage = int(damage * (1 - reduction))
            damage = max(damage, 1)  # Minimum 1 damage

        self.hp -= damage
        if self.hp <= 0:
            self.hp = 0
            return False

        # Become invincible after taking damage
        self.invincible = True
        self.invincible_timer = pygame.time.get_ticks()
        self.flash_timer = 0
        return True

    def is_alive(self):
        """Check if player is still alive."""
        return self.hp > 0

    def draw_hp_bar(self, screen):
        """Draw the HP bar and weapon status on screen."""
        bar_width = 200
        bar_height = 20
        bar_x = 10
        bar_y = SCREEN_HEIGHT - 30

        # Background (empty bar)
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))

        # Foreground (HP bar)
        hp_width = int((self.hp / self.max_hp) * bar_width)
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, hp_width, bar_height))

        # Border
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)

        # HP text
        font = pygame.font.Font(None, 24)
        hp_text = font.render(f"HP: {self.hp}/{self.max_hp}", True, (255, 255, 255))
        screen.blit(hp_text, (bar_x + bar_width + 10, bar_y + 2))

        # Draw weapon status bars
        self._draw_weapon_ui(screen)

    def _draw_weapon_ui(self, screen):
        """Draw weapon status UI elements."""
        font = pygame.font.Font(None, 20)

        # Use upgraded max values
        booster_max = self.get_booster_max()
        missile_max = self.get_missile_max()
        plasma_max = self.get_plasma_max()
        refractor_max = self.get_refractor_max()

        # Booster fuel bar (left side, above HP)
        boost_bar_width = 100
        boost_bar_height = 12
        boost_x = 10
        boost_y = SCREEN_HEIGHT - 50

        # Background
        pygame.draw.rect(screen, (50, 50, 80), (boost_x, boost_y, boost_bar_width, boost_bar_height))
        # Fuel level (cyan when active, blue when not)
        fuel_width = int((self.booster_fuel / booster_max) * boost_bar_width) if booster_max > 0 else 0
        fuel_color = (0, 255, 255) if self.booster_active else (100, 150, 255)
        pygame.draw.rect(screen, fuel_color, (boost_x, boost_y, fuel_width, boost_bar_height))
        # Border
        pygame.draw.rect(screen, (255, 255, 255), (boost_x, boost_y, boost_bar_width, boost_bar_height), 1)
        # Label
        boost_label = font.render("BOOST", True, (255, 255, 255))
        screen.blit(boost_label, (boost_x + boost_bar_width + 5, boost_y - 2))

        # Right side weapon indicators
        right_x = SCREEN_WIDTH - 150
        small_bar_width = 80
        small_bar_height = 10

        # Seeker missiles indicator
        missile_y = SCREEN_HEIGHT - 80
        max_display = min(missile_max, 6)  # Cap visual display at 6
        for i in range(max_display):
            color = (255, 150, 50) if i < self.seeker_missiles else (50, 50, 50)
            pygame.draw.rect(screen, color, (right_x + i * 20, missile_y, 16, 15))
            pygame.draw.rect(screen, (255, 255, 255), (right_x + i * 20, missile_y, 16, 15), 1)
        # Show count if more than 6
        if missile_max > 6:
            count_text = font.render(f"+{missile_max - 6}", True, (255, 150, 50))
            screen.blit(count_text, (right_x + 6 * 20 + 5, missile_y))
        missile_label = font.render("MISSILES [SPACE]", True, (255, 150, 50))
        screen.blit(missile_label, (right_x, missile_y - 15))

        # Plasma laser fuel bar
        plasma_y = SCREEN_HEIGHT - 50
        pygame.draw.rect(screen, (50, 30, 50), (right_x, plasma_y, small_bar_width, small_bar_height))
        plasma_width = int((self.plasma_fuel / plasma_max) * small_bar_width) if plasma_max > 0 else 0
        plasma_color = (255, 100, 255) if self.plasma_active else (200, 50, 200)
        pygame.draw.rect(screen, plasma_color, (right_x, plasma_y, plasma_width, small_bar_height))
        pygame.draw.rect(screen, (255, 255, 255), (right_x, plasma_y, small_bar_width, small_bar_height), 1)
        plasma_label = font.render("PLASMA [LMB]", True, (200, 50, 200))
        screen.blit(plasma_label, (right_x, plasma_y - 15))

        # Refractor charges
        refract_y = SCREEN_HEIGHT - 25
        max_refract_display = min(refractor_max, 5)  # Cap visual display at 5
        for i in range(max_refract_display):
            color = (100, 200, 255) if i < self.refractor_charges else (50, 50, 50)
            pygame.draw.circle(screen, color, (right_x + 10 + i * 20, refract_y + 5), 7)
            pygame.draw.circle(screen, (255, 255, 255), (right_x + 10 + i * 20, refract_y + 5), 7, 1)
        if refractor_max > 5:
            count_text = font.render(f"+{refractor_max - 5}", True, (100, 200, 255))
            screen.blit(count_text, (right_x + 5 * 20 + 5, refract_y))
        refract_label = font.render("REFRACT [RMB]", True, (100, 200, 255))
        screen.blit(refract_label, (right_x, refract_y - 15))

    def apply_upgrade(self, upgrade_type):
        """Apply a temporary gun upgrade to the player (duration-based)."""
        self.gun_upgrade = upgrade_type
        self.upgrade_duration = self.upgrade_duration_max  # 10 seconds
        self.upgrade_shots_remaining = 999  # Keep high for backwards compatibility

    def apply_permanent_upgrade(self, upgrade_type):
        """Apply a permanent gun upgrade (cumulative)."""
        if upgrade_type in self.permanent_upgrades:
            self.permanent_upgrades[upgrade_type] += 1
            self._update_ship_appearance()

    def has_permanent_upgrade(self, upgrade_type):
        """Check if player has a specific permanent upgrade."""
        return self.permanent_upgrades.get(upgrade_type, 0) > 0

    def get_permanent_upgrade_level(self, upgrade_type):
        """Get the level of a specific permanent upgrade."""
        return self.permanent_upgrades.get(upgrade_type, 0)

    def _update_ship_appearance(self):
        """Update ship appearance based on active upgrades."""
        # Create upgrade state tuple for comparison
        upgrade_state = tuple(sorted(self.permanent_upgrades.items()))
        if upgrade_state == self._last_upgrade_state:
            return  # No changes needed
        self._last_upgrade_state = upgrade_state

        # Start with base image
        width = PLAYER_WIDTH
        height = PLAYER_HEIGHT

        # Calculate extra width needed for additional guns
        double_level = self.get_permanent_upgrade_level(UPGRADE_DOUBLE_SHOT)
        triple_level = self.get_permanent_upgrade_level(UPGRADE_TRIPLE_SHOT)
        total_guns = 1 + double_level + (triple_level * 2)

        # Expand width for multiple guns
        extra_width = max(0, (total_guns - 1) * 8)
        new_width = width + extra_width

        # Create new surface for the modified ship
        self.original_image = pygame.Surface((new_width, height), pygame.SRCALPHA)

        # Center the base ship image
        base_x = (new_width - PLAYER_WIDTH) // 2
        self.original_image.blit(self.base_image, (base_x, 0))

        # Draw upgrade visual elements
        center_x = new_width // 2

        # Double Shot: Draw side cannons (cyan)
        if double_level > 0:
            gun_color = (0, 255, 255)  # Cyan
            for i in range(double_level):
                offset = 12 + (i * 6)
                # Left gun
                pygame.draw.rect(self.original_image, gun_color,
                                 (center_x - offset - 4, 0, 4, 12))
                # Right gun
                pygame.draw.rect(self.original_image, gun_color,
                                 (center_x + offset, 0, 4, 12))

        # Triple Shot: Draw angled wing cannons (orange)
        if triple_level > 0:
            gun_color = (255, 165, 0)  # Orange
            for i in range(triple_level):
                offset = 18 + (i * 8)
                # Left wing gun (angled)
                pygame.draw.polygon(self.original_image, gun_color, [
                    (center_x - offset, 8),
                    (center_x - offset - 6, 18),
                    (center_x - offset + 2, 18)
                ])
                # Right wing gun (angled)
                pygame.draw.polygon(self.original_image, gun_color, [
                    (center_x + offset, 8),
                    (center_x + offset - 2, 18),
                    (center_x + offset + 6, 18)
                ])

        # Rapid Fire: Draw engine glow (magenta)
        if self.get_permanent_upgrade_level(UPGRADE_RAPID_FIRE) > 0:
            rapid_level = self.get_permanent_upgrade_level(UPGRADE_RAPID_FIRE)
            glow_intensity = min(200, 100 + rapid_level * 30)
            glow_color = (255, 0, glow_intensity, 150)
            pygame.draw.ellipse(self.original_image, glow_color,
                                (center_x - 8, height - 10, 16, 12))

        # Piercing: Draw glowing bullet indicator (yellow)
        if self.get_permanent_upgrade_level(UPGRADE_PIERCING) > 0:
            pierce_color = (255, 255, 0)  # Yellow
            pygame.draw.circle(self.original_image, pierce_color,
                               (center_x, 6), 4)
            pygame.draw.line(self.original_image, pierce_color,
                             (center_x, 2), (center_x, 10), 2)

        # Damage Boost: Draw power indicator (red marks)
        if self.get_permanent_upgrade_level(UPGRADE_DAMAGE_BOOST) > 0:
            damage_level = self.get_permanent_upgrade_level(UPGRADE_DAMAGE_BOOST)
            damage_color = (255, 50, 50)
            for i in range(min(damage_level, 3)):
                pygame.draw.circle(self.original_image, damage_color,
                                   (center_x - 10 + (i * 10), height - 5), 3)

        # Shield: Draw shield bubble effect (blue outline)
        if self.get_permanent_upgrade_level(UPGRADE_SHIELD) > 0:
            shield_level = self.get_permanent_upgrade_level(UPGRADE_SHIELD)
            shield_alpha = min(180, 60 + shield_level * 30)
            shield_color = (100, 150, 255, shield_alpha)
            # Draw shield arc at top
            pygame.draw.arc(self.original_image, shield_color[:3],
                            (center_x - 20, -10, 40, 30), 0, 3.14159, 2)

        # Speed Boost: Draw speed lines (white trailing lines)
        if self.get_permanent_upgrade_level(UPGRADE_SPEED_BOOST) > 0:
            speed_level = self.get_permanent_upgrade_level(UPGRADE_SPEED_BOOST)
            speed_color = (200, 200, 255, 150)
            for i in range(min(speed_level, 3)):
                y_offset = height - 4 - (i * 4)
                pygame.draw.line(self.original_image, speed_color[:3],
                                 (center_x - 15, y_offset), (center_x - 20, y_offset + 6), 1)
                pygame.draw.line(self.original_image, speed_color[:3],
                                 (center_x + 15, y_offset), (center_x + 20, y_offset + 6), 1)

        # HP Regen: Draw healing aura (green glow)
        if self.get_permanent_upgrade_level(UPGRADE_HP_REGEN) > 0:
            regen_level = self.get_permanent_upgrade_level(UPGRADE_HP_REGEN)
            regen_color = (50, 255, 100)
            # Small healing crosses
            for i in range(min(regen_level, 2)):
                x_offset = 8 + (i * 6)
                pygame.draw.line(self.original_image, regen_color,
                                 (center_x + x_offset, height // 2 - 3),
                                 (center_x + x_offset, height // 2 + 3), 2)
                pygame.draw.line(self.original_image, regen_color,
                                 (center_x + x_offset - 3, height // 2),
                                 (center_x + x_offset + 3, height // 2), 2)

        # Update the display image
        self.image = self.original_image.copy()

        # Update rect to new size while preserving position
        old_center = self.rect.center
        self.rect = self.image.get_rect()
        self.rect.center = old_center

    def use_upgrade_shot(self):
        """Use one shot of the upgrade. Returns True if upgrade is still active."""
        if self.upgrade_shots_remaining > 0:
            self.upgrade_shots_remaining -= 1
            if self.upgrade_shots_remaining <= 0:
                self.gun_upgrade = None
            return True
        return False

    def can_fire_missile(self):
        """Check if player can fire a seeker missile."""
        return self.seeker_missiles > 0 and self.seeker_cooldown <= 0

    def fire_missile(self):
        """Fire a seeker missile. Returns True if successful."""
        if self.can_fire_missile():
            self.seeker_missiles -= 1
            self.seeker_cooldown = self.seeker_cooldown_max
            return True
        return False

    def should_deal_plasma_damage(self):
        """Check if plasma laser should deal damage this frame."""
        if not self.plasma_active:
            return False
        # Damage every PLASMA_LASER_TICK frames
        return self.plasma_damage_timer % PLASMA_LASER_TICK == 0

    def get_plasma_beam_rect(self):
        """Get the rect for the plasma beam for collision detection."""
        if not self.plasma_active:
            return None
        # Beam from player to top of screen
        beam_width = 8
        return pygame.Rect(
            self.rect.centerx - beam_width // 2,
            0,
            beam_width,
            self.rect.top
        )

    def get_refractor_arc(self):
        """Get the refractor wave arc for collision detection."""
        if not self.refractor_active:
            return None
        # Half-circle in front of player
        radius = 60
        return {
            'center': (self.rect.centerx, self.rect.centery),
            'radius': radius,
            'active': True
        }

    def can_reflect_projectile(self, projectile):
        """Check if a projectile can be reflected."""
        if not self.refractor_active:
            return False
        if id(projectile) in self.reflected_projectiles:
            return False  # Already reflected this one
        # Check if projectile is within the arc
        arc = self.get_refractor_arc()
        if not arc:
            return False
        # Check distance
        dx = projectile.rect.centerx - arc['center'][0]
        dy = projectile.rect.centery - arc['center'][1]
        dist = math.sqrt(dx*dx + dy*dy)
        if dist > arc['radius']:
            return False
        # Check if in front of player (above the ship)
        if projectile.rect.centery > self.rect.centery:
            return False
        return True

    def reflect_projectile(self, projectile):
        """Mark a projectile as reflected."""
        self.reflected_projectiles.append(id(projectile))

    def refill_missiles(self):
        """Refill seeker missiles to max."""
        self.seeker_missiles = self.get_missile_max()

    def refill_plasma(self):
        """Refill plasma laser fuel to max."""
        self.plasma_fuel = self.get_plasma_max()

    def refill_refractor(self):
        """Refill refractor wave charges to max."""
        self.refractor_charges = self.get_refractor_max()

    # Weapon stat calculation methods (affected by upgrades)
    def get_missile_max(self):
        """Get max missiles based on upgrades."""
        base = SEEKER_MISSILE_AMMO
        bonus = self.get_permanent_upgrade_level(UPGRADE_MISSILE_CAPACITY)
        return base + bonus

    def get_missile_damage(self):
        """Get missile damage based on upgrades."""
        base = SEEKER_MISSILE_DAMAGE
        bonus = self.get_permanent_upgrade_level(UPGRADE_MISSILE_DAMAGE) * 2
        return base + bonus

    def get_missile_splash_radius(self):
        """Get missile splash radius based on upgrades."""
        base = SEEKER_MISSILE_SPLASH_RADIUS
        bonus_mult = 1.0 + self.get_permanent_upgrade_level(UPGRADE_MISSILE_SPLASH) * 0.2
        return int(base * bonus_mult)

    def get_plasma_max(self):
        """Get max plasma fuel based on upgrades."""
        base = PLASMA_LASER_DURATION
        bonus = self.get_permanent_upgrade_level(UPGRADE_PLASMA_DURATION) * 30  # +0.5 sec per level
        return base + bonus

    def get_plasma_damage(self):
        """Get plasma damage per tick based on upgrades."""
        base = PLASMA_LASER_DAMAGE
        bonus = self.get_permanent_upgrade_level(UPGRADE_PLASMA_DAMAGE)
        return base + bonus

    def get_plasma_width(self):
        """Get plasma beam width based on upgrades."""
        base = 8
        bonus = self.get_permanent_upgrade_level(UPGRADE_PLASMA_WIDTH) * 2
        return base + bonus

    def get_refractor_max(self):
        """Get max refractor charges based on upgrades."""
        base = REFRACTOR_WAVE_CHARGES
        bonus = self.get_permanent_upgrade_level(UPGRADE_REFRACTOR_CHARGES)
        return base + bonus

    def get_refractor_duration(self):
        """Get refractor wave duration based on upgrades."""
        base = REFRACTOR_WAVE_DURATION
        bonus = self.get_permanent_upgrade_level(UPGRADE_REFRACTOR_DURATION) * 15  # +0.25 sec per level
        return base + bonus

    def get_refractor_radius(self):
        """Get refractor wave radius based on upgrades."""
        base = 60
        bonus = self.get_permanent_upgrade_level(UPGRADE_REFRACTOR_RADIUS) * 15
        return base + bonus

    def get_booster_max(self):
        """Get max booster fuel based on upgrades."""
        base = BOOSTER_MAX_FUEL
        bonus = self.get_permanent_upgrade_level(UPGRADE_BOOSTER_CAPACITY) * 60  # +1 sec per level
        return base + bonus

    def get_booster_regen_rate(self):
        """Get booster regen rate based on upgrades."""
        base = BOOSTER_REGEN_RATE
        bonus_mult = 1.0 - self.get_permanent_upgrade_level(UPGRADE_BOOSTER_REGEN) * 0.15
        return max(6, int(base * bonus_mult))  # Minimum 6 frames

    def get_booster_speed_mult(self):
        """Get booster speed multiplier based on upgrades."""
        base = BOOSTER_SPEED_MULT
        bonus = self.get_permanent_upgrade_level(UPGRADE_BOOSTER_POWER) * 0.1
        return base + bonus

    def get_save_data(self):
        """Return data for saving."""
        return {
            "x": self.rect.x,
            "y": self.rect.y,
            "ship_type": self.ship_type,
            "gun_upgrade": self.gun_upgrade,
            "upgrade_shots_remaining": self.upgrade_shots_remaining,
            "upgrade_duration": self.upgrade_duration,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "permanent_upgrades": self.permanent_upgrades,
            # New weapon state
            "booster_fuel": self.booster_fuel,
            "seeker_missiles": self.seeker_missiles,
            "plasma_fuel": self.plasma_fuel,
            "refractor_charges": self.refractor_charges
        }

    def load_save_data(self, data):
        """Load saved position."""
        self.gun_upgrade = data.get("gun_upgrade")
        self.upgrade_shots_remaining = data.get("upgrade_shots_remaining", 0)
        self.upgrade_duration = data.get("upgrade_duration", 0)
        self.hp = data.get("hp", PLAYER_MAX_HP)
        self.max_hp = data.get("max_hp", PLAYER_MAX_HP)
        if "permanent_upgrades" in data:
            self.permanent_upgrades = data["permanent_upgrades"]
            # Update ship appearance after loading upgrades
            self._update_ship_appearance()
        # Load new weapon state
        self.booster_fuel = data.get("booster_fuel", BOOSTER_MAX_FUEL)
        self.seeker_missiles = data.get("seeker_missiles", SEEKER_MISSILE_AMMO)
        self.plasma_fuel = data.get("plasma_fuel", PLASMA_LASER_DURATION)
        self.refractor_charges = data.get("refractor_charges", REFRACTOR_WAVE_CHARGES)
        # Set position after appearance update to preserve saved coordinates
        self.rect.x = data["x"]
        self.rect.y = data["y"]

    def _update_exhaust_particles(self):
        """Update exhaust particle positions and lifetimes."""
        import random
        import math

        # Remove dead particles
        self.exhaust_particles = [(x, y, life - 1, alpha) for x, y, life, alpha in self.exhaust_particles if life > 0]

        # Add new particles based on speed boost level
        speed_level = self.get_permanent_upgrade_level(UPGRADE_SPEED_BOOST)
        rapid_level = self.get_permanent_upgrade_level(UPGRADE_RAPID_FIRE)

        # Engine particles (based on rapid fire - engine glow)
        if rapid_level > 0 and random.random() < 0.3 * rapid_level:
            center_x = self.rect.centerx
            for _ in range(rapid_level):
                offset_x = random.randint(-6, 6)
                offset_y = random.randint(0, 4)
                lifetime = random.randint(8, 15)
                self.exhaust_particles.append((center_x + offset_x, self.rect.bottom + offset_y, lifetime, 255))

        # Speed trail particles (based on speed boost)
        if speed_level > 0 and random.random() < 0.2 * speed_level:
            for _ in range(speed_level):
                side = random.choice([-1, 1])
                offset_x = side * random.randint(10, 20)
                offset_y = random.randint(-5, 5)
                lifetime = random.randint(5, 12)
                self.exhaust_particles.append((self.rect.centerx + offset_x, self.rect.centery + offset_y, lifetime, 200))

    def draw_effects(self, screen):
        """Draw dynamic visual effects on top of the ship sprite."""
        import math

        center_x = self.rect.centerx
        center_y = self.rect.centery

        # Draw exhaust particles
        for px, py, life, alpha in self.exhaust_particles:
            rapid_level = self.get_permanent_upgrade_level(UPGRADE_RAPID_FIRE)
            speed_level = self.get_permanent_upgrade_level(UPGRADE_SPEED_BOOST)

            if rapid_level > 0 and py > self.rect.bottom - 5:
                # Engine exhaust (orange/red)
                intensity = int((life / 15) * 255)
                color = (255, max(100, 255 - intensity), 0)
                radius = max(1, int(life / 5) + rapid_level)
                pygame.draw.circle(screen, color, (int(px), int(py)), radius)
            elif speed_level > 0:
                # Speed trail (white/cyan)
                intensity = int((life / 12) * alpha)
                color = (200, 200, 255)
                pygame.draw.circle(screen, color, (int(px), int(py)), max(1, int(life / 4)))

        # Draw animated engine glow (pulsating effect)
        rapid_level = self.get_permanent_upgrade_level(UPGRADE_RAPID_FIRE)
        if rapid_level > 0:
            # Pulsating glow intensity
            pulse = (math.sin(self.engine_glow_timer * 0.2) + 1) / 2  # 0 to 1
            glow_size = int(10 + rapid_level * 4 + pulse * 6)
            glow_alpha = int(100 + pulse * 80)

            # Create glow surface
            glow_surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            for r in range(glow_size, 0, -2):
                alpha = int((r / glow_size) * glow_alpha * 0.5)
                color = (255, 100 + int(pulse * 100), 0, alpha)
                pygame.draw.circle(glow_surf, color, (glow_size, glow_size), r)

            screen.blit(glow_surf, (center_x - glow_size, self.rect.bottom - glow_size // 2))

        # Draw animated shield bubble effect
        shield_level = self.get_permanent_upgrade_level(UPGRADE_SHIELD)
        if shield_level > 0:
            # Pulsating shield
            pulse = (math.sin(self.shield_pulse_timer * 0.1) + 1) / 2
            shield_alpha = int(40 + shield_level * 20 + pulse * 30)
            shield_radius = int(max(self.rect.width, self.rect.height) // 2 + 8 + pulse * 4)

            # Draw shield rings
            for i in range(shield_level):
                ring_radius = shield_radius + i * 3
                ring_alpha = max(20, shield_alpha - i * 15)
                color = (100, 150, 255, ring_alpha)

                # Draw as arc segments for effect
                shield_surf = pygame.Surface((ring_radius * 2 + 4, ring_radius * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(shield_surf, (*color[:3], ring_alpha), (ring_radius + 2, ring_radius + 2), ring_radius, 2)
                screen.blit(shield_surf, (center_x - ring_radius - 2, center_y - ring_radius - 2))

            # Shield highlight (moves around)
            highlight_angle = self.shield_pulse_timer * 0.08
            highlight_x = center_x + int(math.cos(highlight_angle) * shield_radius * 0.8)
            highlight_y = center_y + int(math.sin(highlight_angle) * shield_radius * 0.8)
            pygame.draw.circle(screen, (200, 220, 255), (highlight_x, highlight_y), 3 + shield_level)

        # Draw HP regen healing aura
        regen_level = self.get_permanent_upgrade_level(UPGRADE_HP_REGEN)
        if regen_level > 0 and self.hp < self.max_hp:
            # Pulsating green aura when regenerating
            pulse = (math.sin(self.engine_glow_timer * 0.15) + 1) / 2
            aura_alpha = int(30 + pulse * 40)
            aura_radius = int(max(self.rect.width, self.rect.height) // 2 + 5 + pulse * 3)

            aura_surf = pygame.Surface((aura_radius * 2, aura_radius * 2), pygame.SRCALPHA)
            for r in range(aura_radius, aura_radius - 4, -1):
                alpha = int((1 - (aura_radius - r) / 4) * aura_alpha)
                pygame.draw.circle(aura_surf, (50, 255, 100, alpha), (aura_radius, aura_radius), r, 1)
            screen.blit(aura_surf, (center_x - aura_radius, center_y - aura_radius))

        # Draw damage boost power indicator (glowing red marks)
        damage_level = self.get_permanent_upgrade_level(UPGRADE_DAMAGE_BOOST)
        if damage_level > 0:
            pulse = (math.sin(self.engine_glow_timer * 0.25) + 1) / 2
            for i in range(min(damage_level, 5)):
                glow_radius = int(4 + pulse * 2)
                x_pos = center_x - 15 + (i * 8)
                y_pos = self.rect.top + 5
                # Outer glow
                pygame.draw.circle(screen, (255, 100, 100), (x_pos, y_pos), glow_radius)
                # Inner bright core
                pygame.draw.circle(screen, (255, 200, 200), (x_pos, y_pos), max(1, glow_radius - 2))
