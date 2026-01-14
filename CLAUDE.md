# CLAUDE.md

**IMPORTANT:** The "Current Code Index" section below is automatically updated in real-time by a third-party tool. Always consult this index first before using search tools to understand project structure and locate files efficiently.

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

We're creating a simple Galaga clone game.

## Technology Stack

- **Language**: Python

## Development Guidelines

Always follow all steps given in the prompt, ensuring that you update the PRD when specified and output the completion phrase when the PRD is complete. You do not need additional confirmation to perform these tasks.

## Current Code Index

### Directory Structure

```
├── .claude/
│   └── settings.local.json
├── CLAUDE.md
├── GalagaClone.spec
├── assets/
│   ├── background.png
│   ├── boss.png
│   ├── boss1.png
│   ├── boss1.txt
│   ├── boss2.png
│   ├── boss2.txt
│   ├── bullet.png
│   ├── enemy.png
│   ├── player.png
│   └── sounds/
├── build.py
├── create_assets.py
├── main.py
├── nul
├── plans/
│   └── prd.json
├── progress.txt
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── boss.py
│   │   ├── bullet.py
│   │   ├── enemy.py
│   │   ├── laser_port.py
│   │   ├── player.py
│   │   └── upgrade.py
│   ├── game.py
│   ├── resource_path.py
│   ├── sound_manager.py
│   └── ui/
│       ├── __init__.py
│       ├── button.py
│       ├── menu.py
│       ├── pause_menu.py
│       ├── ship_select.py
│       └── upgrade_menu.py
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_boss.py
    ├── test_bullet.py
    ├── test_enemy.py
    ├── test_game.py
    └── test_player.py
```

### Configuration Files

- `requirements.txt`

### Project Code Files

#### `build.py`
*!/usr/bin/env python3*

**Functions:**
- `check_pyinstaller()` (line 9-19) - Check if PyInstaller is installed, install if not.
- `get_project_root()` (line 22-24) - Get the project root directory.
- `build_executable()` (line 27-92) - Build the standalone executable.
- `main()` (line 95-110) - Main entry point.

**Imports:** `PyInstaller`, `os`, `shutil`, `subprocess`, `sys`


#### `create_assets.py`
*!/usr/bin/env python3*

**Functions:**
- `create_background()` (line 14-29) - Create a starfield background.
- `create_player_ship()` (line 32-51) - Create a player ship sprite.
- `create_enemy_ship()` (line 54-71) - Create an enemy ship sprite.
- `create_bullet()` (line 74-86) - Create a bullet sprite.
- `create_boss()` (line 89-150) - Create an anime girl boss sprite.

**Imports:** `os`, `pygame`, `random`


#### `main.py`
*!/usr/bin/env python3*

**Functions:**
- `main()` (line 6-9) - Run the game.

**Imports:** `src.game`


#### `src/__init__.py`
*Fisher Game - A Galaga Clone*


#### `src/config.py`

#### `src/entities/__init__.py`
*Game entities*

**Imports:** `boss`, `bullet`, `enemy`, `laser_port`, `player`, `upgrade`


#### `src/entities/boss.py`
**Classes:**
- `Boss` (line 132-773) - A boss enemy that appears after each wave.

**Functions:**
- `load_sprite_frames(sprite_sheet, cols, rows, target_size)` (line 100-129) - Extract individual frames from a sprite sheet.
- `__init__(self, wave_number, image, boss_type, sprite_sheets)` (line 135-234)
- `_tint_image(self, color)` (line 236-241) - Apply a color tint to the boss image.
- `_tint_all_frames(self, color)` (line 243-249) - Apply a color tint to all animation frames.
- `_create_type_image(self)` (line 251-291) - Create a visual image based on boss type.
- `update(self)` (line 293-369) - Move boss around the screen within bounds.
- `_update_animation(self)` (line 371-379) - Update boss animation frames.
- `should_attack(self)` (line 381-383) - Check if boss should fire (called each frame).
- `get_attack(self, player_x, player_y)` (line 385-551) - Get projectiles for current attack pattern. Returns list of projectile params.
- `_get_signature_phases(self)` (line 553-565) - Get number of phases for current boss's signature attack.
- `_get_signature_attack(self, player_x, player_y)` (line 567-665) - Get the signature attack projectiles for this boss type.
- `_switch_pattern(self)` (line 667-731) - Switch to a new random attack pattern with improved randomization.
- `take_damage(self, amount)` (line 733-736) - Reduce boss health. Returns True if boss is defeated.
- `draw_health_bar(self, screen)` (line 738-760) - Draw the boss health bar with boss name.
- `get_save_data(self)` (line 762-773) - Return data for saving.

**Imports:** `math`, `os`, `pygame`, `random`, `src.config`


#### `src/entities/bullet.py`
**Classes:**
- `Explosion` (line 23-122) - A visual explosion effect when bullets hit enemies.
- `BossDeathExplosion` (line 138-327) - A dramatic multi-stage explosion effect for boss death.
- `Bullet` (line 330-374) - A bullet fired by the player.
- `BossProjectile` (line 377-406) - A projectile fired by the boss.
- `SpreadProjectile` (line 409-431) - A projectile that moves in a fixed direction (for spread attacks).
- `LaserBeam` (line 434-567) - A wide laser beam that sweeps across the screen.
- `HomingProjectile` (line 570-647) - A projectile that tracks and homes in on the player.
- `SeekerMissile` (line 650-779) - A homing missile fired by the player that seeks enemies.
- `PlasmaBeam` (line 782-835) - Visual representation of the player's plasma laser beam.
- `RefractorWave` (line 838-890) - Visual representation of the refractor wave shield.

**Functions:**
- `__init__(self, x, y, size)` (line 26-64)
- `_draw_explosion(self)` (line 66-103) - Draw the current explosion frame.
- `update(self)` (line 105-122) - Update explosion animation.
- `__init__(self, x, y, boss_color)` (line 141-181)
- `_spawn_particles(self, count, speed_range, size_range, offset)` (line 183-196) - Spawn a burst of particles.
- `update(self)` (line 198-240) - Update the boss death explosion animation.
- `_draw_explosion(self)` (line 242-327) - Draw the current frame of the boss death explosion.
- `__init__(self, x, y, image, piercing_level, damage)` (line 333-351)
- `has_hit_enemy(self, enemy)` (line 353-355) - Check if this bullet has already hit the given enemy.
- `mark_enemy_hit(self, enemy)` (line 357-359) - Mark an enemy as having been hit by this bullet.
- `can_pierce(self)` (line 361-363) - Check if bullet can still pierce through more enemies.
- `record_pierce(self)` (line 365-367) - Record that bullet pierced through an enemy.
- `update(self)` (line 369-374) - Move bullet upward.
- `__init__(self, x, y, target_x, target_y, speed, color)` (line 380-397)
- `update(self)` (line 399-406) - Move projectile toward target direction.
- `__init__(self, x, y, angle, speed, color)` (line 412-422)
- `update(self)` (line 424-431) - Move projectile in fixed direction.
- `__init__(self, x, y, width, color)` (line 437-462)
- `_draw_beam(self)` (line 464-530) - Draw the current beam state.
- `update(self)` (line 532-553) - Update laser beam animation.
- `is_damaging(self)` (line 555-557) - Check if the laser is currently dealing damage (phase is active and cooldown is ready).
- `apply_damage(self)` (line 559-561) - Call this when damage is applied to start the cooldown.
- `get_damage_rect(self)` (line 563-567) - Get the hitbox for damage detection.
- `__init__(self, x, y, target_x, target_y, speed, color)` (line 573-593)
- `_draw_projectile(self)` (line 595-603) - Draw the homing projectile with a glowing effect.
- `update(self, player_rect)` (line 605-647) - Move projectile, homing toward player if provided.
- `__init__(self, x, y)` (line 653-674)
- `_draw_missile(self)` (line 676-695) - Draw the missile sprite.
- `find_target(self, enemies)` (line 697-713) - Find the nearest enemy to home in on.
- `update(self, enemies)` (line 715-771) - Move missile, homing toward nearest enemy.
- `draw_trail(self, screen)` (line 773-779) - Draw the missile trail.
- `__init__(self, player_rect)` (line 785-791)
- `update_beam(self)` (line 793-800) - Update beam position and image based on player position.
- `_draw_beam(self, height)` (line 802-819) - Draw the plasma beam visual.
- `update(self, player_rect)` (line 821-826) - Update beam position.
- `get_damage_rect(self)` (line 828-835) - Get the hitbox for collision detection.
- `__init__(self, player_rect)` (line 841-849)
- `_draw_wave(self)` (line 851-877) - Draw the refractor wave visual.
- `update_position(self)` (line 879-882) - Update wave position to center on player.
- `update(self, player_rect)` (line 884-890) - Update wave animation and position.

**Imports:** `math`, `pygame`, `random`, `src.config`


#### `src/entities/enemy.py`
**Classes:**
- `Enemy` (line 60-247) - An enemy ship.

**Functions:**
- `create_enemy_wave(wave_number, base_speed, image)` (line 250-322) - Create a varied wave of enemies based on wave number.
- `__init__(self, x, y, image, enemy_type, wave_number)` (line 63-105)
- `_create_type_image(self, color)` (line 107-139) - Create a visual image based on enemy type.
- `update(self)` (line 141-184) - Move enemy based on type behavior.
- `should_attack(self)` (line 186-190) - Check if enemy should fire a projectile.
- `get_projectile(self, player_x, player_y)` (line 192-208) - Get projectile parameters for this enemy's attack. Returns dict with projectile data.
- `reverse_direction(self, drop_amount)` (line 210-226) - Reverse horizontal direction and drop down.
- `take_damage(self, amount)` (line 228-231) - Take damage. Returns True if enemy is destroyed.
- `should_drop_upgrade(self)` (line 233-235) - Check if this enemy should drop an upgrade.
- `get_save_data(self)` (line 237-247) - Return data for saving.

**Imports:** `math`, `pygame`, `random`, `src.config`


#### `src/entities/laser_port.py`
**Classes:**
- `LaserPort` (line 15-178) - A laser gun port that slides along the top of the screen and fires lasers.
- `LaserPortBeam` (line 181-263) - A laser beam fired from a laser port - full screen height.
- `LaserPortManager` (line 266-368) - Manages all laser ports in the game based on wave number.

**Functions:**
- `__init__(self, x, is_roving)` (line 18-47)
- `_draw_port(self)` (line 49-68) - Draw the laser port visual.
- `_draw_charging(self)` (line 70-86) - Update port visual during charging phase.
- `update(self)` (line 88-172) - Update laser port state and position.
- `get_beam(self)` (line 174-178) - Return the active beam if firing.
- `__init__(self, x, y, is_roving)` (line 184-203)
- `_draw_beam(self)` (line 205-233) - Draw the laser beam visual.
- `update(self)` (line 235-245) - Update beam animation.
- `is_damaging(self)` (line 247-249) - Check if beam can deal damage.
- `apply_damage(self)` (line 251-253) - Start damage cooldown after dealing damage.
- `get_damage_rect(self)` (line 255-263) - Get the hitbox for collision detection.
- `__init__(self)` (line 269-272)
- `setup_for_wave(self, wave_number)` (line 274-310) - Set up laser ports for the given wave number.
- `update(self)` (line 312-322) - Update all laser ports and their beams.
- `draw(self, screen)` (line 324-329) - Draw all laser ports and beams.
- `check_player_collision(self, player)` (line 331-339) - Check if player is hit by any laser beam. Returns damage or 0.
- `get_save_data(self)` (line 341-355) - Return data for saving.
- `load_save_data(self, data)` (line 357-368) - Load saved state.

**Imports:** `math`, `pygame`, `random`, `src.config`


#### `src/entities/player.py`
**Classes:**
- `Player` (line 22-883) - The player's ship.

**Functions:**
- `__init__(self, image, ship_type)` (line 25-150)
- `_tint_image(self, image, color)` (line 152-158) - Tint an image with a color.
- `_draw_ship_shape(self, surface, color)` (line 160-175) - Draw a basic ship shape on a surface.
- `update(self, keys, mouse_buttons)` (line 177-289) - Update player position based on key input.
- `take_damage(self, damage)` (line 291-312) - Take damage and return True if player is still alive.
- `is_alive(self)` (line 314-316) - Check if player is still alive.
- `draw_hp_bar(self, screen)` (line 318-341) - Draw the HP bar and weapon status on screen.
- `_draw_weapon_ui(self, screen)` (line 343-411) - Draw weapon status UI elements.
- `apply_upgrade(self, upgrade_type)` (line 413-417) - Apply a temporary gun upgrade to the player (duration-based).
- `apply_permanent_upgrade(self, upgrade_type)` (line 419-423) - Apply a permanent gun upgrade (cumulative).
- `has_permanent_upgrade(self, upgrade_type)` (line 425-427) - Check if player has a specific permanent upgrade.
- `get_permanent_upgrade_level(self, upgrade_type)` (line 429-431) - Get the level of a specific permanent upgrade.
- `_update_ship_appearance(self)` (line 433-558) - Update ship appearance based on active upgrades.
- `use_upgrade_shot(self)` (line 560-567) - Use one shot of the upgrade. Returns True if upgrade is still active.
- `can_fire_missile(self)` (line 569-571) - Check if player can fire a seeker missile.
- `fire_missile(self)` (line 573-579) - Fire a seeker missile. Returns True if successful.
- `should_deal_plasma_damage(self)` (line 581-586) - Check if plasma laser should deal damage this frame.
- `get_plasma_beam_rect(self)` (line 588-599) - Get the rect for the plasma beam for collision detection.
- `get_refractor_arc(self)` (line 601-611) - Get the refractor wave arc for collision detection.
- `can_reflect_projectile(self, projectile)` (line 613-632) - Check if a projectile can be reflected.
- `reflect_projectile(self, projectile)` (line 634-636) - Mark a projectile as reflected.
- `refill_missiles(self)` (line 638-640) - Refill seeker missiles to max.
- `refill_plasma(self)` (line 642-644) - Refill plasma laser fuel to max.
- `refill_refractor(self)` (line 646-648) - Refill refractor wave charges to max.
- `get_missile_max(self)` (line 651-655) - Get max missiles based on upgrades.
- `get_missile_damage(self)` (line 657-661) - Get missile damage based on upgrades.
- `get_missile_splash_radius(self)` (line 663-667) - Get missile splash radius based on upgrades.
- `get_plasma_max(self)` (line 669-673) - Get max plasma fuel based on upgrades.
- `get_plasma_damage(self)` (line 675-679) - Get plasma damage per tick based on upgrades.
- `get_plasma_width(self)` (line 681-685) - Get plasma beam width based on upgrades.
- `get_refractor_max(self)` (line 687-691) - Get max refractor charges based on upgrades.
- `get_refractor_duration(self)` (line 693-697) - Get refractor wave duration based on upgrades.
- `get_refractor_radius(self)` (line 699-703) - Get refractor wave radius based on upgrades.
- `get_booster_max(self)` (line 705-709) - Get max booster fuel based on upgrades.
- `get_booster_regen_rate(self)` (line 711-715) - Get booster regen rate based on upgrades.
- `get_booster_speed_mult(self)` (line 717-721) - Get booster speed multiplier based on upgrades.
- `get_save_data(self)` (line 723-740) - Return data for saving.
- `load_save_data(self, data)` (line 742-760) - Load saved position.
- `_update_exhaust_particles(self)` (line 762-790) - Update exhaust particle positions and lifetimes.
- `draw_effects(self, screen)` (line 792-883) - Draw dynamic visual effects on top of the ship sprite.

**Imports:** `math`, `pygame`, `random`, `src.config`


#### `src/entities/upgrade.py`
**Classes:**
- `Upgrade` (line 31-73) - A gun upgrade pickup that drops from enemies.
- `AmmoDrop` (line 76-191) - An ammo pickup that spawns in the player's area and disappears after a duration.

**Functions:**
- `__init__(self, x, y, upgrade_type, image)` (line 41-67)
- `update(self)` (line 69-73) - Move upgrade downward.
- `__init__(self, ammo_type)` (line 79-105)
- `_draw_ammo(self)` (line 107-158) - Draw the ammo pickup visual.
- `update(self)` (line 160-181) - Update ammo drop animation and lifetime.
- `should_drop()` (line 184-186) - Check if ammo should drop based on chance.
- `get_random_type()` (line 189-191) - Get a random ammo type.

**Imports:** `math`, `pygame`, `random`, `src.config`


#### `src/game.py`
**Classes:**
- `Game` (line 24-1089) - Main game class handling the game loop and state.

**Functions:**
- `__init__(self)` (line 27-77)
- `load_assets(self)` (line 79-132) - Load game assets.
- `start_new_game(self)` (line 134-180) - Initialize a new game.
- `spawn_enemies(self)` (line 182-201) - Spawn a grid of enemies with wave-based speed and varied types.
- `spawn_boss(self)` (line 203-211) - Spawn a boss for the current wave.
- `handle_events(self)` (line 213-266) - Handle pygame events.
- `update(self)` (line 268-664) - Update game state.
- `shoot(self)` (line 666-714) - Fire bullet(s) from the player based on gun upgrade (permanent + temporary) and ship type.
- `_handle_seeker_missile_collisions(self)` (line 716-782) - Handle seeker missile collisions with enemies and boss.
- `_handle_plasma_damage(self)` (line 784-809) - Handle plasma laser damage to enemies and boss.
- `_handle_projectile_reflection(self)` (line 811-840) - Handle refractor wave reflecting enemy projectiles.
- `draw(self)` (line 842-953) - Draw the game.
- `save_game(self)` (line 955-981) - Save the current game state.
- `load_game(self)` (line 983-1079) - Load a saved game.
- `run(self)` (line 1081-1089) - Main game loop.

**Imports:** `json`, `math`, `os`, `pygame`, `random`, `src.config`, `src.entities`, `src.entities.enemy`, `src.resource_path`, `src.sound_manager`, `src.ui`


#### `src/resource_path.py`
**Functions:**
- `get_resource_path(relative_path)` (line 6-24) - Get the absolute path to a resource, works for both dev and PyInstaller bundle.
- `get_assets_path()` (line 27-29) - Get the path to the assets directory.

**Imports:** `os`, `sys`


#### `src/sound_manager.py`
**Classes:**
- `SoundManager` (line 7-233) - Manages all game sound effects.

**Functions:**
- `__init__(self)` (line 10-20) - Initialize the sound manager.
- `_generate_sounds(self)` (line 22-66) - Generate all game sounds programmatically.
- `_generate_laser_sound(self, frequency, duration, decay)` (line 68-92) - Generate a laser/shoot sound.
- `_generate_hit_sound(self, frequency, duration)` (line 94-114) - Generate a hit/impact sound.
- `_generate_pop_sound(self, frequency, duration)` (line 116-134) - Generate a quick pop sound.
- `_generate_chime_sound(self, base_freq, duration)` (line 136-157) - Generate an upgrade pickup chime.
- `_generate_explosion_sound(self, duration, is_big)` (line 159-184) - Generate an explosion sound.
- `_generate_game_over_sound(self)` (line 186-210) - Generate a game over sound.
- `play(self, sound_name)` (line 212-220) - Play a sound by name.
- `set_volume(self, volume)` (line 222-224) - Set the master volume (0.0 to 1.0).
- `toggle_sound(self)` (line 226-229) - Toggle sound on/off.
- `is_enabled(self)` (line 231-233) - Check if sound is enabled.

**Imports:** `numpy`, `os`, `pygame`


#### `src/ui/__init__.py`
*UI components*

**Imports:** `button`, `menu`, `pause_menu`, `ship_select`, `upgrade_menu`


#### `src/ui/button.py`
**Classes:**
- `Button` (line 6-34) - A clickable button.

**Functions:**
- `__init__(self, x, y, width, height, text, font_size)` (line 9-16)
- `draw(self, screen)` (line 18-26) - Draw the button.
- `update(self, mouse_pos)` (line 28-30) - Update button hover state.
- `is_clicked(self, mouse_pos, mouse_clicked)` (line 32-34) - Check if button was clicked.

**Imports:** `pygame`, `src.config`


#### `src/ui/menu.py`
**Classes:**
- `MainMenu` (line 7-54) - The main menu screen.

**Functions:**
- `__init__(self)` (line 10-24)
- `draw(self, screen)` (line 26-38) - Draw the main menu.
- `update(self, mouse_pos)` (line 40-44) - Update menu elements.
- `handle_click(self, mouse_pos, mouse_clicked)` (line 46-54) - Handle mouse clicks and return action.

**Imports:** `button`, `pygame`, `src.config`


#### `src/ui/pause_menu.py`
**Classes:**
- `PauseMenu` (line 7-81) - The pause menu screen overlay.

**Functions:**
- `__init__(self)` (line 10-26)
- `draw(self, screen)` (line 28-51) - Draw the pause menu overlay.
- `update(self, mouse_pos)` (line 53-63) - Update menu elements.
- `handle_click(self, mouse_pos, mouse_clicked)` (line 65-73) - Handle mouse clicks and return action.
- `show_save_message(self, success)` (line 75-81) - Show a message indicating save success or failure.

**Imports:** `button`, `pygame`, `src.config`


#### `src/ui/ship_select.py`
**Classes:**
- `ShipSelectMenu` (line 11-175) - Menu for selecting ship type at game start.

**Functions:**
- `__init__(self)` (line 14-20)
- `select_ships(self)` (line 22-31) - Select ships to display: standard + 3 random variants.
- `_create_buttons(self)` (line 33-49) - Create buttons for ship selection.
- `update(self, mouse_pos)` (line 51-54) - Update button hover states.
- `handle_click(self, mouse_pos, mouse_clicked)` (line 56-64) - Handle button clicks and return selected ship type or None.
- `draw(self, screen)` (line 66-175) - Draw the ship selection menu.

**Imports:** `button`, `pygame`, `random`, `src.config`


#### `src/ui/upgrade_menu.py`
**Classes:**
- `UpgradeMenu` (line 47-132) - Menu for selecting permanent upgrades.

**Functions:**
- `__init__(self)` (line 50-57)
- `select_random_upgrades(self)` (line 59-62) - Select 3 random upgrades from all available upgrades.
- `_create_buttons(self)` (line 64-73) - Create buttons for the currently selected upgrades.
- `update(self, mouse_pos)` (line 75-78) - Update button hover states.
- `handle_click(self, mouse_pos, mouse_clicked)` (line 80-88) - Handle button clicks and return selected upgrade type or None.
- `draw(self, screen, player_upgrades)` (line 90-132) - Draw the upgrade menu.

**Imports:** `button`, `pygame`, `random`, `src.config`


#### `tests/__init__.py`
*Test package*


#### `tests/conftest.py`
**Functions:**
- `init_pygame()` (line 12-19) - Initialize pygame for all tests.
- `player()` (line 23-26) - Create a test player instance.
- `enemy()` (line 30-33) - Create a test enemy instance.
- `boss()` (line 37-40) - Create a test boss instance.
- `bullet()` (line 44-47) - Create a test bullet instance.

**Imports:** `os`, `pygame`, `pytest`, `src.entities`, `sys`


#### `tests/test_boss.py`
**Classes:**
- `TestBossCreation` (line 7-47) - Tests for boss initialization.
- `TestBossHealth` (line 50-70) - Tests for boss health system.
- `TestBossAttack` (line 73-88) - Tests for boss attack system.
- `TestBossSaveLoad` (line 91-109) - Tests for boss save/load functionality.

**Functions:**
- `test_boss_wave_1_health(self)` (line 10-15) - Test boss health on wave 1 (with flame type for predictable health).
- `test_boss_health_scales_with_wave(self)` (line 17-22) - Test that boss health increases with wave number.
- `test_boss_stores_wave_number(self)` (line 24-27) - Test that boss stores its wave number.
- `test_boss_type_random_selection(self)` (line 29-32) - Test that boss type is randomly selected from available types.
- `test_boss_type_specific_creation(self)` (line 34-38) - Test that boss can be created with a specific type.
- `test_boss_type_health_multipliers(self)` (line 40-47) - Test that different boss types have different health multipliers.
- `test_take_damage(self, boss)` (line 53-57) - Test that boss takes damage.
- `test_take_damage_returns_false_when_alive(self, boss)` (line 59-62) - Test take_damage returns False when boss survives.
- `test_take_damage_returns_true_when_destroyed(self)` (line 64-70) - Test take_damage returns True when boss is destroyed.
- `test_should_attack_respects_cooldown(self, boss)` (line 76-78) - Test that boss respects attack cooldown.
- `test_get_attack_returns_projectiles(self, boss)` (line 82-88) - Test that get_attack returns attack data.
- `test_save_data(self)` (line 94-109) - Test boss save data contains required fields.

**Imports:** `src.config`, `src.entities`, `src.entities.boss`


#### `tests/test_bullet.py`
**Classes:**
- `TestBulletCreation` (line 6-18) - Tests for bullet initialization.
- `TestBulletMovement` (line 21-36) - Tests for bullet movement.
- `TestBossProjectile` (line 39-53) - Tests for boss projectile.
- `TestSpreadProjectile` (line 56-72) - Tests for spread projectile.

**Functions:**
- `test_bullet_position(self)` (line 9-13) - Test that bullet is created at specified position.
- `test_bullet_speed(self)` (line 15-18) - Test that bullet has correct speed.
- `test_bullet_moves_up(self)` (line 24-29) - Test that bullet moves upward.
- `test_bullet_killed_off_screen(self)` (line 31-36) - Test that bullet is killed when it goes off screen.
- `test_boss_projectile_creation(self)` (line 42-46) - Test boss projectile initialization.
- `test_boss_projectile_moves_toward_target(self)` (line 48-53) - Test that boss projectile moves toward target.
- `test_spread_projectile_creation(self)` (line 59-64) - Test spread projectile initialization.
- `test_spread_projectile_moves_at_angle(self)` (line 66-72) - Test that spread projectile moves at specified angle.

**Imports:** `src.config`, `src.entities`


#### `tests/test_enemy.py`
**Classes:**
- `TestEnemyCreation` (line 6-47) - Tests for enemy initialization.
- `TestEnemyHealth` (line 50-73) - Tests for enemy health system.
- `TestEnemyMovement` (line 76-91) - Tests for enemy movement.
- `TestEnemySaveLoad` (line 94-107) - Tests for enemy save/load functionality.

**Functions:**
- `test_enemy_position(self)` (line 9-13) - Test that enemy is created at specified position.
- `test_basic_enemy_type(self)` (line 15-20) - Test basic enemy type defaults.
- `test_tank_enemy_type(self)` (line 22-27) - Test tank enemy type properties.
- `test_fast_enemy_type(self)` (line 29-34) - Test fast enemy type properties.
- `test_zigzag_enemy_type(self)` (line 36-40) - Test zigzag enemy type properties.
- `test_diver_enemy_type(self)` (line 42-47) - Test diver enemy type properties.
- `test_take_damage_basic(self)` (line 53-57) - Test basic enemy dies in one hit.
- `test_take_damage_tank(self)` (line 59-64) - Test tank enemy survives multiple hits.
- `test_tank_dies_after_five_hits(self)` (line 66-73) - Test tank enemy dies after five hits.
- `test_enemy_moves_horizontally(self, enemy)` (line 79-83) - Test that enemy moves in its direction.
- `test_reverse_direction(self, enemy)` (line 85-91) - Test that enemy reverses direction and drops.
- `test_save_data(self)` (line 97-107) - Test enemy save data contains required fields.

**Imports:** `src.config`, `src.entities`


#### `tests/test_game.py`
**Classes:**
- `TestGameInitialization` (line 12-27) - Tests for game initialization.
- `TestGameStates` (line 30-57) - Tests for game state management.
- `TestUpgradeSelection` (line 60-77) - Tests for upgrade selection system.
- `TestSaveLoad` (line 80-158) - Tests for save/load functionality.
- `TestScrollingBackground` (line 161-176) - Tests for scrolling background.

**Functions:**
- `test_game_starts_in_menu(self)` (line 15-18) - Test that game starts in menu state.
- `test_game_assets_loaded(self)` (line 20-27) - Test that game attempts to load assets.
- `test_start_new_game_changes_state(self)` (line 33-37) - Test that starting new game changes state to playing.
- `test_start_new_game_creates_player(self)` (line 39-43) - Test that starting new game creates player.
- `test_start_new_game_creates_enemies(self)` (line 45-49) - Test that starting new game creates enemies.
- `test_start_new_game_resets_score(self)` (line 51-57) - Test that starting new game resets score.
- `test_upgrade_threshold_triggers_selection(self)` (line 63-69) - Test that reaching score threshold triggers upgrade selection.
- `test_upgrade_threshold_increments(self)` (line 71-77) - Test that upgrade threshold increments after selection.
- `cleanup_save_file(self)` (line 84-88) - Clean up save file after each test.
- `test_save_game_creates_file(self)` (line 90-96) - Test that saving creates a save file.
- `test_save_game_contains_score(self)` (line 98-107) - Test that save file contains score.
- `test_save_game_contains_wave(self)` (line 109-118) - Test that save file contains wave number.
- `test_save_game_contains_upgrade_threshold(self)` (line 120-129) - Test that save file contains upgrade threshold.
- `test_load_game_restores_score(self)` (line 131-141) - Test that loading restores score.
- `test_load_game_restores_wave(self)` (line 143-152) - Test that loading restores wave number.
- `test_load_game_returns_false_without_save(self)` (line 154-158) - Test that load returns False when no save exists.
- `test_background_positions_initialized(self)` (line 164-168) - Test that background positions are initialized.
- `test_background_resets_on_new_game(self)` (line 170-176) - Test that background resets when starting new game.

**Imports:** `json`, `os`, `pytest`, `src.config`, `src.game`


#### `tests/test_player.py`
**Classes:**
- `TestPlayerCreation` (line 10-30) - Tests for player initialization.
- `TestPlayerHP` (line 33-64) - Tests for player HP system.
- `TestPlayerUpgrades` (line 67-107) - Tests for player upgrade system.
- `TestPlayerMovement` (line 110-151) - Tests for player movement.
- `TestPlayerSaveLoad` (line 154-193) - Tests for player save/load functionality.
- `MockKeys` (line 196-202) - Mock object for pygame key state.

**Functions:**
- `test_player_initial_position(self, player)` (line 13-16) - Test that player starts at correct position.
- `test_player_initial_hp(self, player)` (line 18-21) - Test that player starts with full HP.
- `test_player_initial_speed(self, player)` (line 23-25) - Test that player has correct speed.
- `test_player_no_initial_upgrades(self, player)` (line 27-30) - Test that player starts with no upgrades.
- `test_take_damage_reduces_hp(self, player)` (line 36-40) - Test that taking damage reduces HP.
- `test_take_damage_returns_true_when_alive(self, player)` (line 42-46) - Test that take_damage returns True when player survives.
- `test_take_damage_returns_false_when_dead(self, player)` (line 48-52) - Test that take_damage returns False when player dies.
- `test_invincibility_after_damage(self, player)` (line 54-57) - Test that player becomes invincible after taking damage.
- `test_invincibility_prevents_damage(self, player)` (line 59-64) - Test that invincibility prevents damage.
- `test_apply_temporary_upgrade(self, player)` (line 70-74) - Test applying a temporary upgrade.
- `test_use_upgrade_shot(self, player)` (line 76-81) - Test using upgrade shots.
- `test_upgrade_expires_after_shots(self, player)` (line 83-89) - Test that upgrade expires after all shots used.
- `test_apply_permanent_upgrade(self, player)` (line 91-95) - Test applying a permanent upgrade.
- `test_permanent_upgrades_stack(self, player)` (line 97-101) - Test that permanent upgrades stack.
- `test_has_permanent_upgrade(self, player)` (line 103-107) - Test checking for permanent upgrades.
- `test_move_left(self, player)` (line 113-121) - Test player moves left.
- `test_move_right(self, player)` (line 123-131) - Test player moves right.
- `test_boundary_left(self, player)` (line 133-141) - Test player cannot move past left boundary.
- `test_boundary_right(self, player)` (line 143-151) - Test player cannot move past right boundary.
- `test_save_data_contains_all_fields(self, player)` (line 157-169) - Test that save data includes all necessary fields.
- `test_load_save_data(self, player)` (line 171-193) - Test loading saved data.
- `__init__(self, keys)` (line 198-199)
- `__getitem__(self, key)` (line 201-202)

**Imports:** `pygame`, `src.config`, `src.entities`

