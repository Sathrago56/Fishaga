"""Game configuration constants."""

# Screen settings
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

# Player settings
PLAYER_SPEED = 5
PLAYER_WIDTH = 50
PLAYER_HEIGHT = 40
PLAYER_MAX_HP = 100
PLAYER_INVINCIBILITY_TIME = 1000  # milliseconds of invincibility after taking damage

# Damage values
ENEMY_COLLISION_DAMAGE = 20
ENEMY_PROJECTILE_DAMAGE = 15
BOSS_COLLISION_DAMAGE = 30
BOSS_PROJECTILE_DAMAGE = 10
BOSS_LASER_DAMAGE = 25  # Laser does more damage but has a cooldown

# Bullet settings
BULLET_SPEED = 10
BULLET_WIDTH = 5
BULLET_HEIGHT = 15

# Enemy settings
ENEMY_WIDTH = 40
ENEMY_HEIGHT = 30
ENEMY_SPEED = 2
ENEMY_DROP_SPEED = 20
ENEMY_ROWS = 4
ENEMY_COLS = 8
ENEMY_PADDING = 60

# Game states
STATE_MENU = "menu"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_GAME_OVER = "game_over"
STATE_UPGRADE_SELECT = "upgrade_select"
STATE_SHIP_SELECT = "ship_select"

# Save file
SAVE_FILE = "save_game.json"

# Wave settings
WAVE_DIFFICULTY_MULTIPLIER = 1.2  # Speed increase per wave
MAX_ENEMY_SPEED = 8

# Boss settings
BOSS_WIDTH = 120
BOSS_HEIGHT = 100
BOSS_HEALTH = 10
BOSS_SPEED = 3
BOSS_HEALTH_PER_WAVE = 5  # Additional health per wave

# Upgrade settings
UPGRADE_DROP_CHANCE = 0.15  # 15% chance to drop upgrade
UPGRADE_SPEED = 3
UPGRADE_WIDTH = 30
UPGRADE_HEIGHT = 30

# Basic Turret upgrade types (original upgrades)
UPGRADE_DOUBLE_SHOT = "double_shot"
UPGRADE_TRIPLE_SHOT = "triple_shot"
UPGRADE_RAPID_FIRE = "rapid_fire"
UPGRADE_PIERCING = "piercing"          # Bullets pass through enemies
UPGRADE_DAMAGE_BOOST = "damage_boost"  # Increased damage per bullet
UPGRADE_SHIELD = "shield"              # Reduces damage taken
UPGRADE_SPEED_BOOST = "speed_boost"    # Faster player movement
UPGRADE_HP_REGEN = "hp_regen"          # Regenerate HP over time

# Seeker Missile upgrade types
UPGRADE_MISSILE_CAPACITY = "missile_capacity"    # +1 max missiles per level
UPGRADE_MISSILE_DAMAGE = "missile_damage"        # +2 damage per level
UPGRADE_MISSILE_SPLASH = "missile_splash"        # +20% splash radius per level

# Plasma Laser upgrade types
UPGRADE_PLASMA_DURATION = "plasma_duration"      # +0.5 seconds per level
UPGRADE_PLASMA_DAMAGE = "plasma_damage"          # +1 damage per tick per level
UPGRADE_PLASMA_WIDTH = "plasma_width"            # +2 pixels width per level

# Refractor Wave upgrade types
UPGRADE_REFRACTOR_CHARGES = "refractor_charges"  # +1 charge per level
UPGRADE_REFRACTOR_DURATION = "refractor_duration"  # +0.25 seconds per level
UPGRADE_REFRACTOR_RADIUS = "refractor_radius"    # +15 pixels radius per level

# Booster upgrade types
UPGRADE_BOOSTER_CAPACITY = "booster_capacity"    # +1 second fuel per level
UPGRADE_BOOSTER_REGEN = "booster_regen"          # 15% faster regen per level
UPGRADE_BOOSTER_POWER = "booster_power"          # +10% speed boost per level

# Basic Turret upgrades (legacy)
BASIC_TURRET_UPGRADES = [
    UPGRADE_DOUBLE_SHOT,
    UPGRADE_TRIPLE_SHOT,
    UPGRADE_RAPID_FIRE,
    UPGRADE_PIERCING,
    UPGRADE_DAMAGE_BOOST
]

# Defensive upgrades
DEFENSIVE_UPGRADES = [
    UPGRADE_SHIELD,
    UPGRADE_SPEED_BOOST,
    UPGRADE_HP_REGEN
]

# Seeker Missile upgrades
MISSILE_UPGRADES = [
    UPGRADE_MISSILE_CAPACITY,
    UPGRADE_MISSILE_DAMAGE,
    UPGRADE_MISSILE_SPLASH
]

# Plasma Laser upgrades
PLASMA_UPGRADES = [
    UPGRADE_PLASMA_DURATION,
    UPGRADE_PLASMA_DAMAGE,
    UPGRADE_PLASMA_WIDTH
]

# Refractor Wave upgrades
REFRACTOR_UPGRADES = [
    UPGRADE_REFRACTOR_CHARGES,
    UPGRADE_REFRACTOR_DURATION,
    UPGRADE_REFRACTOR_RADIUS
]

# Booster upgrades
BOOSTER_UPGRADES = [
    UPGRADE_BOOSTER_CAPACITY,
    UPGRADE_BOOSTER_REGEN,
    UPGRADE_BOOSTER_POWER
]

# All available upgrades for random selection
ALL_UPGRADES = [
    UPGRADE_DOUBLE_SHOT,
    UPGRADE_TRIPLE_SHOT,
    UPGRADE_RAPID_FIRE,
    UPGRADE_PIERCING,
    UPGRADE_DAMAGE_BOOST,
    UPGRADE_SHIELD,
    UPGRADE_SPEED_BOOST,
    UPGRADE_HP_REGEN,
    UPGRADE_MISSILE_CAPACITY,
    UPGRADE_MISSILE_DAMAGE,
    UPGRADE_MISSILE_SPLASH,
    UPGRADE_PLASMA_DURATION,
    UPGRADE_PLASMA_DAMAGE,
    UPGRADE_PLASMA_WIDTH,
    UPGRADE_REFRACTOR_CHARGES,
    UPGRADE_REFRACTOR_DURATION,
    UPGRADE_REFRACTOR_RADIUS,
    UPGRADE_BOOSTER_CAPACITY,
    UPGRADE_BOOSTER_REGEN,
    UPGRADE_BOOSTER_POWER
]

# Persistent upgrade settings
POINTS_PER_UPGRADE = 10000  # Points needed for each upgrade choice

# Laser port settings (wave-based hazards)
LASER_PORT_WIDTH = 40
LASER_PORT_HEIGHT = 20
LASER_CHARGE_TIME = 60  # frames (1 second)
LASER_FIRE_DURATION = 20  # frames laser is active
LASER_MIN_INTERVAL = 180  # 3 seconds minimum between laser fires
LASER_MAX_INTERVAL = 360  # 6 seconds maximum between laser fires
LASER_BEAM_WIDTH = 5  # Same width as player bullet
LASER_DAMAGE = 15  # Damage per hit
ROVING_LASER_DURATION = 120  # 2 seconds for roving laser
ROVING_LASER_SWEEP_SPEED = 2  # pixels per frame

# Player new weapon settings
BOOSTER_MAX_FUEL = 180  # 3 seconds at 60 FPS
BOOSTER_REGEN_RATE = 36  # 5 seconds to regenerate fully (180/5 = 36 frames per fuel unit)
BOOSTER_SPEED_MULT = 1.5  # 50% speed increase
SEEKER_MISSILE_AMMO = 3
SEEKER_MISSILE_DAMAGE = 5
SEEKER_MISSILE_SPLASH_DAMAGE = 2
SEEKER_MISSILE_SPLASH_RADIUS = 50
PLASMA_LASER_DURATION = 180  # 3 seconds at 60 FPS
PLASMA_LASER_DAMAGE = 1  # per 0.1 seconds (6 frames)
PLASMA_LASER_TICK = 6  # frames between damage ticks
REFRACTOR_WAVE_DURATION = 90  # 1.5 seconds
REFRACTOR_WAVE_CHARGES = 2

# Ammo drop settings
AMMO_DROP_DURATION = 240  # 4 seconds before disappearing
AMMO_DROP_CHANCE = 0.02  # 2% base chance from enemy kills
BOSS_AMMO_DROP_GUARANTEED = True

# Ship type definitions
# Each ship has unique turret behavior and upgrade preferences
SHIP_STANDARD = "standard"
SHIP_SPEEDER = "speeder"
SHIP_TANK = "tank"
SHIP_GUNNER = "gunner"
SHIP_MISSILE = "missile"
SHIP_PLASMA = "plasma"
SHIP_REFLECTOR = "reflector"
SHIP_PIERCER = "piercer"
SHIP_HEALER = "healer"
SHIP_BOOSTER = "booster"
SHIP_HUNTER = "hunter"

# Ship configurations
# Each ship has:
# - name: Display name
# - description: Short description
# - color: Ship tint color
# - turret_type: Basic turret behavior (normal, spinner, spread, burst)
# - turret_damage: Damage per shot
# - turret_speed: Bullets per second multiplier
# - turret_count: Number of bullets per shot
# - preferred_upgrades: List of upgrades more likely to appear
# - stat_mods: Modifications to base stats

SHIP_CONFIGS = {
    SHIP_STANDARD: {
        'name': "Standard",
        'description': "Balanced ship with no specialization",
        'color': (100, 200, 100),  # Green
        'turret_type': 'normal',
        'turret_damage': 1,
        'turret_speed': 1.0,
        'turret_count': 1,
        'preferred_upgrades': [],  # No preferences
        'stat_mods': {}
    },
    SHIP_SPEEDER: {
        'name': "Speeder",
        'description': "Fast ship with spinning projectiles",
        'color': (100, 200, 255),  # Cyan
        'turret_type': 'spinner',
        'turret_damage': 1,
        'turret_speed': 0.8,  # Slower fire rate
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_SPEED_BOOST, UPGRADE_BOOSTER_REGEN, UPGRADE_BOOSTER_CAPACITY],
        'stat_mods': {'speed': 2}  # +2 base speed
    },
    SHIP_TANK: {
        'name': "Tank",
        'description': "Slow but heavily armored",
        'color': (150, 150, 150),  # Gray
        'turret_type': 'normal',
        'turret_damage': 2,
        'turret_speed': 0.7,
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_SHIELD, UPGRADE_HP_REGEN, UPGRADE_DAMAGE_BOOST],
        'stat_mods': {'speed': -1, 'hp': 50}  # Slower but more HP
    },
    SHIP_GUNNER: {
        'name': "Gunner",
        'description': "Rapid fire specialist",
        'color': (255, 150, 100),  # Orange
        'turret_type': 'normal',
        'turret_damage': 1,
        'turret_speed': 1.5,  # Faster fire rate
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_RAPID_FIRE, UPGRADE_DOUBLE_SHOT, UPGRADE_TRIPLE_SHOT],
        'stat_mods': {}
    },
    SHIP_MISSILE: {
        'name': "Missile Cruiser",
        'description': "Extra missiles and splash damage",
        'color': (255, 100, 50),  # Red-orange
        'turret_type': 'normal',
        'turret_damage': 1,
        'turret_speed': 0.9,
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_MISSILE_CAPACITY, UPGRADE_MISSILE_DAMAGE, UPGRADE_MISSILE_SPLASH],
        'stat_mods': {'missiles': 2}  # +2 starting missiles
    },
    SHIP_PLASMA: {
        'name': "Plasma Cutter",
        'description': "Extended plasma laser capabilities",
        'color': (200, 100, 255),  # Purple
        'turret_type': 'beam',
        'turret_damage': 1,
        'turret_speed': 0.8,
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_PLASMA_DURATION, UPGRADE_PLASMA_DAMAGE, UPGRADE_PLASMA_WIDTH],
        'stat_mods': {'plasma': 60}  # +1 second plasma fuel
    },
    SHIP_REFLECTOR: {
        'name': "Reflector",
        'description': "Enhanced deflection capabilities",
        'color': (100, 255, 200),  # Teal
        'turret_type': 'normal',
        'turret_damage': 1,
        'turret_speed': 1.0,
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_REFRACTOR_CHARGES, UPGRADE_REFRACTOR_DURATION, UPGRADE_REFRACTOR_RADIUS],
        'stat_mods': {'refractor': 1}  # +1 refractor charge
    },
    SHIP_PIERCER: {
        'name': "Piercer",
        'description': "Bullets penetrate multiple targets",
        'color': (255, 255, 100),  # Yellow
        'turret_type': 'pierce',
        'turret_damage': 1,
        'turret_speed': 0.85,
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_PIERCING, UPGRADE_DAMAGE_BOOST, UPGRADE_RAPID_FIRE],
        'stat_mods': {'pierce': 1}  # +1 base piercing
    },
    SHIP_HEALER: {
        'name': "Regenerator",
        'description': "Enhanced HP recovery",
        'color': (100, 255, 100),  # Bright green
        'turret_type': 'normal',
        'turret_damage': 1,
        'turret_speed': 1.0,
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_HP_REGEN, UPGRADE_SHIELD, UPGRADE_SPEED_BOOST],
        'stat_mods': {'regen': 1}  # Start with HP regen
    },
    SHIP_BOOSTER: {
        'name': "Afterburner",
        'description': "Extended boost capabilities",
        'color': (255, 200, 100),  # Gold
        'turret_type': 'normal',
        'turret_damage': 1,
        'turret_speed': 1.0,
        'turret_count': 1,
        'preferred_upgrades': [UPGRADE_BOOSTER_CAPACITY, UPGRADE_BOOSTER_REGEN, UPGRADE_BOOSTER_POWER],
        'stat_mods': {'booster': 60}  # +1 second booster fuel
    },
    SHIP_HUNTER: {
        'name': "Hunter",
        'description': "Spread shot with tracking",
        'color': (200, 100, 100),  # Dark red
        'turret_type': 'spread',
        'turret_damage': 1,
        'turret_speed': 0.7,
        'turret_count': 3,  # Fires 3 bullets
        'preferred_upgrades': [UPGRADE_DAMAGE_BOOST, UPGRADE_MISSILE_DAMAGE, UPGRADE_PIERCING],
        'stat_mods': {}
    }
}

# List of all variant ships (excluding standard)
VARIANT_SHIPS = [
    SHIP_SPEEDER, SHIP_TANK, SHIP_GUNNER, SHIP_MISSILE, SHIP_PLASMA,
    SHIP_REFLECTOR, SHIP_PIERCER, SHIP_HEALER, SHIP_BOOSTER, SHIP_HUNTER
]
