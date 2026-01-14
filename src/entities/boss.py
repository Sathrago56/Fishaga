"""Boss entity."""
import pygame
import random
import os
from src.config import (
    BOSS_WIDTH, BOSS_HEIGHT, BOSS_SPEED, BOSS_HEALTH,
    BOSS_HEALTH_PER_WAVE, SCREEN_WIDTH, SCREEN_HEIGHT
)

# Attack pattern constants
PATTERN_AIMED = 0       # Fire at player position
PATTERN_SPREAD = 1      # Fire spread of projectiles
PATTERN_BARRAGE = 2     # Rapid fire burst
PATTERN_SPIRAL = 3      # Spiral pattern outward
PATTERN_CIRCLE = 4      # 360-degree circle burst
PATTERN_SIGNATURE = 5   # Boss-specific signature attack
PATTERN_LASER = 6       # Wide laser beam attack
PATTERN_CHARGE = 7      # Charge at player

# Boss type constants
BOSS_TYPE_FLAME = "flame"       # Red - Fire-based attacks
BOSS_TYPE_FROST = "frost"       # Blue - Ice/slow attacks
BOSS_TYPE_VOID = "void"         # Purple - Dark/chaos attacks
BOSS_TYPE_STORM = "storm"       # Yellow - Electric/fast attacks
BOSS_TYPE_NATURE = "nature"     # Green - Poison/spread attacks

# Boss type configurations
BOSS_CONFIGS = {
    BOSS_TYPE_FLAME: {
        'color': (255, 50, 50),          # Bright red
        'name': 'Flame Guardian',
        'health_mult': 1.0,
        'speed_mult': 1.0,
        'attack_cooldown_mult': 1.0,
        'projectile_color': (255, 100, 0),
        'spread_color': (255, 200, 0),
        'preferred_pattern': PATTERN_BARRAGE,  # Aggressive rapid fire
        'signature_name': 'Inferno Burst',
        'signature_desc': 'Multiple rings of fire expanding outward'
    },
    BOSS_TYPE_FROST: {
        'color': (100, 150, 255),         # Ice blue
        'name': 'Frost Queen',
        'health_mult': 1.2,               # Tankier
        'speed_mult': 0.8,                # Slower
        'attack_cooldown_mult': 1.2,      # Slower attacks
        'projectile_color': (150, 200, 255),
        'spread_color': (200, 230, 255),
        'preferred_pattern': PATTERN_SPREAD,  # Wide spread attacks
        'signature_name': 'Blizzard Storm',
        'signature_desc': 'Dense wave of ice shards covering the screen'
    },
    BOSS_TYPE_VOID: {
        'color': (150, 50, 200),          # Dark purple
        'name': 'Void Empress',
        'health_mult': 1.1,
        'speed_mult': 1.1,
        'attack_cooldown_mult': 0.9,
        'projectile_color': (200, 100, 255),
        'spread_color': (150, 0, 200),
        'preferred_pattern': PATTERN_AIMED,  # Precise aimed shots
        'signature_name': 'Void Rift',
        'signature_desc': 'Homing projectiles that track the player'
    },
    BOSS_TYPE_STORM: {
        'color': (255, 255, 100),         # Electric yellow
        'name': 'Storm Goddess',
        'health_mult': 0.9,               # Less health
        'speed_mult': 1.3,                # Very fast
        'attack_cooldown_mult': 0.7,      # Rapid attacks
        'projectile_color': (255, 255, 150),
        'spread_color': (200, 200, 50),
        'preferred_pattern': PATTERN_BARRAGE,
        'signature_name': 'Lightning Strike',
        'signature_desc': 'Fast vertical lightning bolts across the screen'
    },
    BOSS_TYPE_NATURE: {
        'color': (50, 200, 100),          # Forest green
        'name': 'Nature Spirit',
        'health_mult': 1.15,
        'speed_mult': 0.9,
        'attack_cooldown_mult': 1.1,
        'projectile_color': (100, 255, 100),
        'spread_color': (150, 255, 50),
        'preferred_pattern': PATTERN_SPREAD,  # Wide nature attacks
        'signature_name': 'Thorn Spiral',
        'signature_desc': 'Spiraling vines of thorns expanding outward'
    }
}

# List of all boss types for random selection
ALL_BOSS_TYPES = [BOSS_TYPE_FLAME, BOSS_TYPE_FROST, BOSS_TYPE_VOID, BOSS_TYPE_STORM, BOSS_TYPE_NATURE]

# Animation settings
ANIMATION_FRAME_DELAY = 8  # Frames to wait before advancing animation
SPRITE_SHEET_COLS = 3  # Columns in sprite sheet (512px per frame)
SPRITE_SHEET_ROWS = 3  # Rows in sprite sheet (1024px per frame)


def load_sprite_frames(sprite_sheet, cols=SPRITE_SHEET_COLS, rows=SPRITE_SHEET_ROWS, target_size=(BOSS_WIDTH, BOSS_HEIGHT)):
    """Extract individual frames from a sprite sheet."""
    frames = []
    if sprite_sheet is None:
        return frames

    sheet_width = sprite_sheet.get_width()
    sheet_height = sprite_sheet.get_height()
    frame_width = sheet_width // cols
    frame_height = sheet_height // rows

    for row in range(rows):
        for col in range(cols):
            # Extract frame from sprite sheet
            frame_rect = pygame.Rect(
                col * frame_width,
                row * frame_height,
                frame_width,
                frame_height
            )
            frame = sprite_sheet.subsurface(frame_rect).copy()
            # Scale to target size
            frame = pygame.transform.scale(frame, target_size)
            # Convert to format with alpha channel
            frame = frame.convert_alpha()
            # Treat pure white pixels as transparent
            frame.set_colorkey((255, 255, 255))
            frames.append(frame)

    return frames


class Boss(pygame.sprite.Sprite):
    """A boss enemy that appears after each wave."""

    def __init__(self, wave_number, image=None, boss_type=None, sprite_sheets=None):
        super().__init__()

        # Select boss type randomly if not specified
        if boss_type is None:
            boss_type = random.choice(ALL_BOSS_TYPES)
        self.boss_type = boss_type
        self.config = BOSS_CONFIGS.get(boss_type, BOSS_CONFIGS[BOSS_TYPE_FLAME])

        # Animation state
        self.animation_frames = []
        self.current_frame = 0
        self.animation_timer = 0
        self.is_animated = False

        # Load animation frames from sprite sheets if available
        if sprite_sheets and len(sprite_sheets) > 0:
            # Select sprite sheet based on boss type (alternating between available sheets)
            boss_type_index = ALL_BOSS_TYPES.index(boss_type) if boss_type in ALL_BOSS_TYPES else 0
            sheet_index = boss_type_index % len(sprite_sheets)
            sprite_sheet = sprite_sheets[sheet_index]

            if sprite_sheet is not None:
                self.animation_frames = load_sprite_frames(sprite_sheet)
                if len(self.animation_frames) > 0:
                    self.is_animated = True
                    self.image = self.animation_frames[0].copy()
                    # Apply tint to all frames
                    self._tint_all_frames(self.config['color'])
                    self.image = self.animation_frames[0].copy()

        # Fallback to static image if no animation
        if not self.is_animated:
            if image:
                self.image = pygame.transform.scale(image, (BOSS_WIDTH, BOSS_HEIGHT))
                # Tint the image with boss type color
                self._tint_image(self.config['color'])
            else:
                self.image = pygame.Surface((BOSS_WIDTH, BOSS_HEIGHT), pygame.SRCALPHA)
                self._create_type_image()

        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.y = 50
        self.speed = BOSS_SPEED * self.config['speed_mult']
        self.direction_x = 1  # Horizontal: 1 = right, -1 = left
        self.direction_y = 1  # Vertical: 1 = down, -1 = up

        # Health scales with wave and boss type
        base_health = BOSS_HEALTH + (wave_number - 1) * BOSS_HEALTH_PER_WAVE
        self.health = int(base_health * self.config['health_mult'])
        self.max_health = self.health
        self.wave_number = wave_number

        # Movement timers for varied behavior
        self.move_timer = 0
        self.vertical_move_chance = 0.02  # Chance per frame to change vertical direction

        # Attack pattern system
        self.attack_timer = 0
        base_cooldown = max(90 - wave_number * 10, 30)
        self.attack_cooldown = int(base_cooldown * self.config['attack_cooldown_mult'])
        self.base_attack_cooldown = self.attack_cooldown
        self.current_pattern = self.config['preferred_pattern']  # Start with preferred pattern
        self.pattern_shots_fired = 0
        self.pattern_duration = 0
        self.barrage_count = 0
        self.projectiles_to_fire = []

        # Spiral pattern tracking
        self.spiral_angle = 0
        self.spiral_shots = 0

        # Circle burst tracking
        self.circle_count = 0

        # Signature attack tracking
        self.signature_ready = True  # Signature available at start
        self.signature_timer = 0
        self.signature_cooldown = 300  # Frames between signature attacks (5 seconds at 60fps)
        self.signature_phase = 0  # Phase of signature attack

        # Pattern history to prevent repetition
        self.pattern_history = []
        self.patterns_since_signature = 0

        # Laser attack tracking
        self.laser_active = False
        self.laser_positions = []  # X positions for laser attacks

        # Charge attack tracking
        self.is_charging = False
        self.charge_target_x = 0
        self.charge_target_y = 0
        self.charge_speed = 8  # Fast charging speed
        self.charge_wind_up = 0  # Wind-up frames before charge
        self.charge_wind_up_duration = 30  # Frames to wind up
        self.original_x = 0
        self.original_y = 0
        self.charge_return = False  # Returning to position after charge

    def _tint_image(self, color):
        """Apply a color tint to the boss image."""
        # Create a colored overlay
        tint = pygame.Surface(self.image.get_size(), pygame.SRCALPHA)
        tint.fill((*color, 100))  # Semi-transparent tint
        self.image.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    def _tint_all_frames(self, color):
        """Apply a color tint to all animation frames."""
        for i, frame in enumerate(self.animation_frames):
            tint = pygame.Surface(frame.get_size(), pygame.SRCALPHA)
            tint.fill((*color, 100))  # Semi-transparent tint
            self.animation_frames[i] = frame.copy()
            self.animation_frames[i].blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    def _create_type_image(self):
        """Create a visual image based on boss type."""
        color = self.config['color']
        width, height = BOSS_WIDTH, BOSS_HEIGHT

        # Draw different shapes based on boss type
        if self.boss_type == BOSS_TYPE_FLAME:
            # Flame boss - fiery diamond shape
            points = [(width // 2, 0), (width, height // 2), (width // 2, height), (0, height // 2)]
            pygame.draw.polygon(self.image, color, points)
            pygame.draw.polygon(self.image, (255, 200, 100), points, 3)
        elif self.boss_type == BOSS_TYPE_FROST:
            # Frost boss - crystalline hexagon
            points = [
                (width // 4, 0), (3 * width // 4, 0),
                (width, height // 2),
                (3 * width // 4, height), (width // 4, height),
                (0, height // 2)
            ]
            pygame.draw.polygon(self.image, color, points)
            pygame.draw.polygon(self.image, (200, 230, 255), points, 3)
        elif self.boss_type == BOSS_TYPE_VOID:
            # Void boss - swirling circle with dark center
            pygame.draw.ellipse(self.image, color, (0, 0, width, height))
            pygame.draw.ellipse(self.image, (50, 0, 100), (width // 4, height // 4, width // 2, height // 2))
        elif self.boss_type == BOSS_TYPE_STORM:
            # Storm boss - jagged lightning bolt shape
            points = [
                (width // 3, 0), (2 * width // 3, 0),
                (width, height // 3), (2 * width // 3, height // 2),
                (width, height), (width // 3, 2 * height // 3),
                (0, height), (width // 3, height // 2),
                (0, height // 3)
            ]
            pygame.draw.polygon(self.image, color, points)
            pygame.draw.polygon(self.image, (255, 255, 200), points, 2)
        elif self.boss_type == BOSS_TYPE_NATURE:
            # Nature boss - organic leaf-like shape
            pygame.draw.ellipse(self.image, color, (0, height // 4, width, height // 2))
            pygame.draw.ellipse(self.image, color, (width // 4, 0, width // 2, height))
            pygame.draw.ellipse(self.image, (100, 255, 150), (width // 3, height // 3, width // 3, height // 3))

    def update(self):
        """Move boss around the screen within bounds."""
        # Handle charge attack movement
        if self.is_charging:
            if self.charge_wind_up > 0:
                # Wind-up phase - boss shakes/pulses before charging
                self.charge_wind_up -= 1
                # Small shake effect
                shake = random.randint(-3, 3)
                self.rect.x = self.original_x + shake
            elif self.charge_return:
                # Return to original position after charge
                dx = self.original_x - self.rect.x
                dy = self.original_y - self.rect.y
                dist = (dx * dx + dy * dy) ** 0.5
                if dist < 5:
                    self.rect.x = self.original_x
                    self.rect.y = self.original_y
                    self.is_charging = False
                    self.charge_return = False
                    self._switch_pattern()
                else:
                    move_speed = self.charge_speed * 0.7  # Slower return
                    self.rect.x += int(dx / dist * move_speed)
                    self.rect.y += int(dy / dist * move_speed)
            else:
                # Charging toward target
                dx = self.charge_target_x - self.rect.centerx
                dy = self.charge_target_y - self.rect.centery
                dist = (dx * dx + dy * dy) ** 0.5
                if dist < 10 or self.rect.bottom >= SCREEN_HEIGHT - 50:
                    # Reached target or near bottom, start return
                    self.charge_return = True
                else:
                    self.rect.x += int(dx / dist * self.charge_speed)
                    self.rect.y += int(dy / dist * self.charge_speed)
            # Skip normal movement during charge
            self._update_animation()
            return

        # Normal movement
        # Horizontal movement
        self.rect.x += self.speed * self.direction_x
        if self.rect.right >= SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
            self.direction_x = -1
        elif self.rect.left <= 0:
            self.rect.left = 0
            self.direction_x = 1

        # Vertical movement (boss stays in upper half of screen)
        max_y = SCREEN_HEIGHT // 2 - BOSS_HEIGHT // 2  # Don't go past middle of screen
        min_y = 10

        self.rect.y += (self.speed * 0.5) * self.direction_y  # Slower vertical movement
        if self.rect.top <= min_y:
            self.rect.top = min_y
            self.direction_y = 1
        elif self.rect.bottom >= max_y + BOSS_HEIGHT:
            self.rect.bottom = max_y + BOSS_HEIGHT
            self.direction_y = -1

        # Randomly change vertical direction for varied movement
        if random.random() < self.vertical_move_chance:
            self.direction_y *= -1

        # Update attack timer
        self.attack_timer += 1

        # Update signature attack cooldown
        if not self.signature_ready:
            self.signature_timer += 1
            if self.signature_timer >= self.signature_cooldown:
                self.signature_ready = True
                self.signature_timer = 0

        self._update_animation()

    def _update_animation(self):
        """Update boss animation frames."""
        # Update animation
        if self.is_animated and len(self.animation_frames) > 0:
            self.animation_timer += 1
            if self.animation_timer >= ANIMATION_FRAME_DELAY:
                self.animation_timer = 0
                self.current_frame = (self.current_frame + 1) % len(self.animation_frames)
                self.image = self.animation_frames[self.current_frame]

    def should_attack(self):
        """Check if boss should fire (called each frame)."""
        return self.attack_timer >= self.attack_cooldown

    def get_attack(self, player_x, player_y):
        """Get projectiles for current attack pattern. Returns list of projectile params."""
        import math

        projectiles = []
        self.attack_timer = 0

        # Use boss type-specific projectile colors
        proj_color = self.config['projectile_color']
        spread_color = self.config['spread_color']

        if self.current_pattern == PATTERN_AIMED:
            # Fire single aimed shot at player
            projectiles.append({
                'type': 'aimed',
                'x': self.rect.centerx,
                'y': self.rect.bottom,
                'target_x': player_x,
                'target_y': player_y,
                'speed': 6 + self.wave_number,
                'color': proj_color
            })
            self.pattern_shots_fired += 1
            if self.pattern_shots_fired >= 3:
                self._switch_pattern()

        elif self.current_pattern == PATTERN_SPREAD:
            # Fire spread of projectiles
            num_projectiles = 5 + min(self.wave_number, 4)
            start_angle = 60
            end_angle = 120
            angle_step = (end_angle - start_angle) / (num_projectiles - 1)
            for i in range(num_projectiles):
                angle = start_angle + i * angle_step
                projectiles.append({
                    'type': 'spread',
                    'x': self.rect.centerx,
                    'y': self.rect.bottom,
                    'angle': angle,
                    'speed': 5 + self.wave_number // 2,
                    'color': spread_color
                })
            self.pattern_shots_fired += 1
            if self.pattern_shots_fired >= 2:
                self._switch_pattern()

        elif self.current_pattern == PATTERN_BARRAGE:
            # Rapid fire burst
            projectiles.append({
                'type': 'aimed',
                'x': self.rect.centerx + random.randint(-20, 20),
                'y': self.rect.bottom,
                'target_x': player_x + random.randint(-50, 50),
                'target_y': player_y,
                'speed': 7 + self.wave_number,
                'color': proj_color
            })
            self.barrage_count += 1
            self.attack_cooldown = 10  # Very fast during barrage
            if self.barrage_count >= 8:
                self._switch_pattern()

        elif self.current_pattern == PATTERN_SPIRAL:
            # Spiral pattern - fires projectiles in a rotating pattern
            num_arms = 3 + min(self.wave_number // 2, 3)  # 3-6 arms based on wave
            for i in range(num_arms):
                angle = self.spiral_angle + (360 / num_arms) * i
                projectiles.append({
                    'type': 'spread',
                    'x': self.rect.centerx,
                    'y': self.rect.bottom,
                    'angle': angle,
                    'speed': 4 + self.wave_number // 2,
                    'color': spread_color
                })
            self.spiral_angle = (self.spiral_angle + 15) % 360  # Rotate pattern
            self.spiral_shots += 1
            self.attack_cooldown = 15  # Moderate speed
            if self.spiral_shots >= 12:  # 12 volleys per spiral pattern
                self.spiral_shots = 0
                self._switch_pattern()

        elif self.current_pattern == PATTERN_CIRCLE:
            # 360-degree circle burst
            num_projectiles = 12 + min(self.wave_number * 2, 12)  # 12-24 projectiles
            for i in range(num_projectiles):
                angle = (360 / num_projectiles) * i + (self.circle_count * 15)  # Offset each burst
                projectiles.append({
                    'type': 'spread',
                    'x': self.rect.centerx,
                    'y': self.rect.centery,
                    'angle': angle,
                    'speed': 4 + self.wave_number // 3,
                    'color': spread_color
                })
            self.circle_count += 1
            if self.circle_count >= 3:  # 3 circle bursts
                self.circle_count = 0
                self._switch_pattern()

        elif self.current_pattern == PATTERN_SIGNATURE:
            # Boss-specific signature attack
            projectiles = self._get_signature_attack(player_x, player_y)
            self.signature_phase += 1

            # Signature attacks have multiple phases
            signature_phases = self._get_signature_phases()
            if self.signature_phase >= signature_phases:
                self.signature_phase = 0
                self.signature_ready = False
                self.signature_timer = 0
                self._switch_pattern()

        elif self.current_pattern == PATTERN_LASER:
            # Wide laser beam attack - fires 1-3 laser beams at player positions
            num_lasers = 1 + min(self.wave_number // 3, 2)  # 1-3 lasers based on wave
            laser_width = 80 + self.wave_number * 5  # Width increases with wave

            # First laser always targets player
            projectiles.append({
                'type': 'laser',
                'x': player_x,
                'y': self.rect.bottom,
                'width': laser_width,
                'color': self.config['projectile_color']
            })

            # Additional lasers at offset positions
            for i in range(1, num_lasers):
                offset = (i * 150) * (1 if i % 2 == 0 else -1)
                laser_x = max(laser_width // 2, min(SCREEN_WIDTH - laser_width // 2, player_x + offset))
                projectiles.append({
                    'type': 'laser',
                    'x': laser_x,
                    'y': self.rect.bottom,
                    'width': laser_width,
                    'color': self.config['spread_color']
                })

            self.attack_cooldown = 120  # Longer cooldown after laser attack
            self._switch_pattern()

        elif self.current_pattern == PATTERN_CHARGE:
            # Charge attack - boss charges at player location
            self.is_charging = True
            self.charge_wind_up = self.charge_wind_up_duration
            self.original_x = self.rect.x
            self.original_y = self.rect.y
            self.charge_target_x = player_x
            self.charge_target_y = player_y
            self.charge_speed = 10 + self.wave_number  # Faster with higher waves

            # Fire some projectiles during charge wind-up for visual effect
            for i in range(3):
                angle = 90 + (i - 1) * 30  # Spread downward
                projectiles.append({
                    'type': 'spread',
                    'x': self.rect.centerx,
                    'y': self.rect.bottom,
                    'angle': angle,
                    'speed': 3,
                    'color': self.config['projectile_color']
                })

            self.attack_cooldown = 180  # Long cooldown after charge

        return projectiles

    def _get_signature_phases(self):
        """Get number of phases for current boss's signature attack."""
        if self.boss_type == BOSS_TYPE_FLAME:
            return 3  # 3 rings of fire
        elif self.boss_type == BOSS_TYPE_FROST:
            return 4  # 4 waves of ice
        elif self.boss_type == BOSS_TYPE_VOID:
            return 6  # 6 homing shots
        elif self.boss_type == BOSS_TYPE_STORM:
            return 5  # 5 lightning strikes
        elif self.boss_type == BOSS_TYPE_NATURE:
            return 8  # 8 spiral volleys
        return 3

    def _get_signature_attack(self, player_x, player_y):
        """Get the signature attack projectiles for this boss type."""
        import math

        projectiles = []
        proj_color = self.config['projectile_color']
        spread_color = self.config['spread_color']

        if self.boss_type == BOSS_TYPE_FLAME:
            # Inferno Burst: Multiple expanding rings of fire
            ring_size = 16 + self.signature_phase * 4
            for i in range(ring_size):
                angle = (360 / ring_size) * i
                speed = 3 + self.signature_phase  # Each ring faster than last
                projectiles.append({
                    'type': 'spread',
                    'x': self.rect.centerx,
                    'y': self.rect.centery,
                    'angle': angle,
                    'speed': speed,
                    'color': (255, 100 + self.signature_phase * 50, 0)
                })
            self.attack_cooldown = 25

        elif self.boss_type == BOSS_TYPE_FROST:
            # Blizzard Storm: Dense horizontal wave of ice shards
            num_shards = 8 + self.wave_number
            for i in range(num_shards):
                x_offset = (i - num_shards // 2) * 25
                y_offset = random.randint(-30, 30)
                projectiles.append({
                    'type': 'aimed',
                    'x': self.rect.centerx + x_offset,
                    'y': self.rect.bottom + y_offset,
                    'target_x': self.rect.centerx + x_offset,
                    'target_y': SCREEN_HEIGHT + 100,
                    'speed': 5 + self.signature_phase,
                    'color': (200, 230, 255)
                })
            self.attack_cooldown = 20

        elif self.boss_type == BOSS_TYPE_VOID:
            # Void Rift: Homing projectiles (tracked via 'homing' type)
            for _ in range(2):  # 2 homing shots per phase
                offset_x = random.randint(-40, 40)
                projectiles.append({
                    'type': 'homing',
                    'x': self.rect.centerx + offset_x,
                    'y': self.rect.bottom,
                    'target_x': player_x,
                    'target_y': player_y,
                    'speed': 4 + self.wave_number // 2,
                    'color': (200, 50, 255)
                })
            self.attack_cooldown = 25

        elif self.boss_type == BOSS_TYPE_STORM:
            # Lightning Strike: Fast vertical bolts across screen width
            num_bolts = 3
            screen_segment = SCREEN_WIDTH // (num_bolts + 1)
            for i in range(num_bolts):
                x_pos = screen_segment * (i + 1) + random.randint(-30, 30)
                projectiles.append({
                    'type': 'aimed',
                    'x': x_pos,
                    'y': 0,
                    'target_x': x_pos,
                    'target_y': SCREEN_HEIGHT + 100,
                    'speed': 12 + self.wave_number,
                    'color': (255, 255, 100)
                })
            self.attack_cooldown = 15

        elif self.boss_type == BOSS_TYPE_NATURE:
            # Thorn Spiral: Dense spiraling thorns
            num_thorns = 5
            base_angle = self.signature_phase * 45  # Rotate each phase
            for i in range(num_thorns):
                angle = base_angle + (360 / num_thorns) * i
                projectiles.append({
                    'type': 'spread',
                    'x': self.rect.centerx,
                    'y': self.rect.centery,
                    'angle': angle,
                    'speed': 5 + self.wave_number // 3,
                    'color': (100, 255, 100)
                })
                # Add offset thorns for density
                projectiles.append({
                    'type': 'spread',
                    'x': self.rect.centerx,
                    'y': self.rect.centery,
                    'angle': angle + 10,
                    'speed': 4 + self.wave_number // 3,
                    'color': (150, 255, 50)
                })
            self.attack_cooldown = 12

        return projectiles

    def _switch_pattern(self):
        """Switch to a new random attack pattern with improved randomization."""
        self.pattern_shots_fired = 0
        self.barrage_count = 0
        self.spiral_shots = 0
        self.circle_count = 0
        self.attack_cooldown = self.base_attack_cooldown
        self.patterns_since_signature += 1

        # All available patterns except signature (handled separately)
        # Include laser and charge attacks which unlock at higher waves
        all_patterns = [PATTERN_AIMED, PATTERN_SPREAD, PATTERN_BARRAGE, PATTERN_SPIRAL, PATTERN_CIRCLE]

        # Add laser attack from wave 2+
        if self.wave_number >= 2:
            all_patterns.append(PATTERN_LASER)

        # Add charge attack from wave 3+
        if self.wave_number >= 3:
            all_patterns.append(PATTERN_CHARGE)

        # Check if signature attack should be triggered
        # Trigger signature after 3+ patterns if ready, with increasing probability
        if self.signature_ready and self.patterns_since_signature >= 3:
            trigger_chance = min(0.2 + (self.patterns_since_signature - 3) * 0.15, 0.7)
            if random.random() < trigger_chance:
                self.current_pattern = PATTERN_SIGNATURE
                self.patterns_since_signature = 0
                self.pattern_history.append(PATTERN_SIGNATURE)
                return

        # Avoid repeating the same pattern consecutively
        old_pattern = self.current_pattern
        available = [p for p in all_patterns if p != old_pattern]

        # Also avoid patterns used in last 2 attacks (if possible)
        if len(self.pattern_history) >= 2:
            recent = self.pattern_history[-2:]
            preferred = [p for p in available if p not in recent]
            if preferred:
                available = preferred

        # Weight towards boss's preferred pattern
        weights = []
        preferred = self.config['preferred_pattern']
        for p in available:
            if p == preferred:
                weights.append(2.0)  # Double weight for preferred
            else:
                weights.append(1.0)

        # Weighted random selection
        total_weight = sum(weights)
        r = random.random() * total_weight
        cumulative = 0
        for i, w in enumerate(weights):
            cumulative += w
            if r <= cumulative:
                self.current_pattern = available[i]
                break

        # Track pattern history (keep last 5)
        self.pattern_history.append(self.current_pattern)
        if len(self.pattern_history) > 5:
            self.pattern_history.pop(0)

    def take_damage(self, amount=1):
        """Reduce boss health. Returns True if boss is defeated."""
        self.health -= amount
        return self.health <= 0

    def draw_health_bar(self, screen):
        """Draw the boss health bar with boss name."""
        bar_width = 200
        bar_height = 20
        bar_x = SCREEN_WIDTH // 2 - bar_width // 2
        bar_y = 10

        # Background
        pygame.draw.rect(screen, (100, 100, 100), (bar_x, bar_y, bar_width, bar_height))

        # Health fill - use boss type color
        health_ratio = self.health / self.max_health
        fill_width = int(bar_width * health_ratio)
        pygame.draw.rect(screen, self.config['color'], (bar_x, bar_y, fill_width, bar_height))

        # Border
        pygame.draw.rect(screen, (255, 255, 255), (bar_x, bar_y, bar_width, bar_height), 2)

        # Draw boss name above health bar
        font = pygame.font.Font(None, 24)
        name_text = font.render(self.config['name'], True, (255, 255, 255))
        name_rect = name_text.get_rect(centerx=SCREEN_WIDTH // 2, bottom=bar_y - 2)
        screen.blit(name_text, name_rect)

    def get_save_data(self):
        """Return data for saving."""
        return {
            "x": self.rect.x,
            "y": self.rect.y,
            "direction_x": self.direction_x,
            "direction_y": self.direction_y,
            "health": self.health,
            "max_health": self.max_health,
            "wave_number": self.wave_number,
            "boss_type": self.boss_type
        }
