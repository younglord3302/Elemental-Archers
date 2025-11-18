import pygame
import sys
import math
import random
import json
import os
from enum import Enum
from pygame import mixer

# Initialize pygame
pygame.init()
mixer.init()

# Screen dimensions
WIDTH, HEIGHT = 1200, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Elemental Archers Expanded")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
BROWN = (139, 69, 19)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
GREY = (169, 169, 169)
SKY_BLUE = (135, 206, 235)
DARK_GREEN = (0, 100, 0)
LIGHT_BLUE = (173, 216, 230)
FIRE_ORANGE = (255, 140, 0)
ICE_BLUE = (200, 230, 255)
EARTH_BROWN = (101, 67, 33)
WIND_WHITE = (240, 240, 240)
LIGHTNING_YELLOW = (255, 255, 150)
POISON_GREEN = (0, 255, 0)
DARK_PURPLE = (75, 0, 130)

# Game parameters
GRAVITY = 0.5
LAUNCH_POWER = 12
ARROW_LENGTH = 30
ARROW_WIDTH = 5
ENEMY_RADIUS = 20
BLOCK_SIZE = 30

# Element types enum - EXPANDED
class Element(Enum):
    FIRE = 1
    ICE = 2
    EARTH = 3
    WIND = 4
    LIGHTNING = 5
    POISON = 6

# Material types
class Material(Enum):
    WOOD = 1
    STONE = 2
    ICE_BLOCK = 3
    EARTHEN = 4
    METAL = 5

# Weather types
class Weather(Enum):
    CALM = 1
    WINDY = 2
    RAINY = 3
    STORMY = 4

# Enemy types
class EnemyType(Enum):
    KNIGHT = 1
    WIZARD = 2
    ARCHER = 3
    BOSS = 4
    DRAGON = 5

# Skill Tree System
class SkillTree:
    def __init__(self):
        self.skills = {
            "fire_damage": {"level": 0, "max_level": 5, "cost": 100},
            "ice_duration": {"level": 0, "max_level": 5, "cost": 100},
            "earth_barrier": {"level": 0, "max_level": 3, "cost": 150},
            "wind_power": {"level": 0, "max_level": 5, "cost": 100},
            "lightning_chain": {"level": 0, "max_level": 3, "cost": 200},
            "poison_spread": {"level": 0, "max_level": 3, "cost": 200},
            "arrow_speed": {"level": 0, "max_level": 5, "cost": 100},
            "extra_arrows": {"level": 0, "max_level": 3, "cost": 300}
        }
        self.skill_points = 0

    def can_upgrade(self, skill_name):
        skill = self.skills[skill_name]
        return (skill["level"] < skill["max_level"] and
                self.skill_points >= skill["cost"])

    def upgrade(self, skill_name):
        if self.can_upgrade(skill_name):
            self.skills[skill_name]["level"] += 1
            self.skill_points -= self.skills[skill_name]["cost"]
            return True
        return False

    def get_effect(self, skill_name):
        level = self.skills[skill_name]["level"]
        if skill_name == "fire_damage":
            return 1.0 + (level * 0.2)  # +20% damage per level
        elif skill_name == "ice_duration":
            return 1.0 + (level * 0.5)  # +50% duration per level
        elif skill_name == "earth_barrier":
            return level  # Barrier size based on level
        elif skill_name == "wind_power":
            return 1.0 + (level * 0.15)  # +15% power per level
        elif skill_name == "lightning_chain":
            return level  # Number of chains
        elif skill_name == "poison_spread":
            return level  # Spread radius multiplier
        elif skill_name == "arrow_speed":
            return 1.0 + (level * 0.1)  # +10% speed per level
        elif skill_name == "extra_arrows":
            return level  # Extra arrows per level
        return 1.0

class Arrow:
    def __init__(self, x, y, element=Element.FIRE, skill_tree=None):
        self.x = x
        self.y = y
        self.length = ARROW_LENGTH
        self.width = ARROW_WIDTH
        self.element = element
        self.color = self.get_color()
        self.launched = False
        self.velocity_x = 0
        self.velocity_y = 0
        self.active = True
        self.angle = 0
        self.trail = []
        self.special_used = False
        self.burning = False
        self.burn_timer = 0
        self.poisoned = False
        self.skill_tree = skill_tree
        self.chain_targets = []  # For lightning chain

    def get_color(self):
        return {
            Element.FIRE: FIRE_ORANGE,
            Element.ICE: ICE_BLUE,
            Element.EARTH: EARTH_BROWN,
            Element.WIND: WIND_WHITE,
            Element.LIGHTNING: LIGHTNING_YELLOW,
            Element.POISON: POISON_GREEN
        }[self.element]

    def update(self, weather):
        if self.launched and self.active:
            # Apply skill tree effects
            if self.skill_tree:
                speed_boost = self.skill_tree.get_effect("arrow_speed")
                self.velocity_x *= speed_boost
                self.velocity_y *= speed_boost

            # Apply weather effects
            if weather == Weather.WINDY:
                self.velocity_x += 0.2
            elif weather == Weather.STORMY:
                self.velocity_x += random.uniform(-0.3, 0.3)
                self.velocity_y += random.uniform(-0.1, 0.1)

            self.velocity_y += GRAVITY
            self.x += self.velocity_x
            self.y += self.velocity_y

            # Calculate angle based on velocity
            if abs(self.velocity_x) > 0.1 or abs(self.velocity_y) > 0.1:
                self.angle = math.atan2(self.velocity_y, self.velocity_x)

            # Add current position to trail
            self.trail.append((int(self.x), int(self.y)))
            if len(self.trail) > 8:
                self.trail.pop(0)

            # Handle burning effect
            if self.burning:
                self.burn_timer += 1
                if self.burn_timer > 100:
                    self.burning = False
                    self.burn_timer = 0

            # Boundary check
            if self.x < -50 or self.x > WIDTH + 50 or self.y > HEIGHT + 50:
                self.active = False

    def draw(self):
        if self.active:
            # Draw elemental trail with special effects
            for i, (trail_x, trail_y) in enumerate(self.trail):
                alpha = int(200 * (i / len(self.trail)))
                trail_color = self.color

                if self.element == Element.FIRE and self.burning:
                    trail_color = (random.randint(200, 255), random.randint(50, 150), 0)
                elif self.element == Element.LIGHTNING:
                    trail_color = (random.randint(200, 255), random.randint(200, 255), 100)

                pygame.draw.circle(screen, trail_color, (trail_x, trail_y),
                                  max(2, 5 * i // len(self.trail)))

            # Draw arrow
            end_x = self.x + math.cos(self.angle) * self.length
            end_y = self.y + math.sin(self.angle) * self.length
            pygame.draw.line(screen, self.color, (self.x, self.y), (end_x, end_y), self.width)

            # Draw arrowhead
            head_size = 10
            points = [
                (end_x, end_y),
                (end_x - head_size * math.cos(self.angle) + head_size/2 * math.cos(self.angle - math.pi/2),
                 end_y - head_size * math.sin(self.angle) + head_size/2 * math.sin(self.angle - math.pi/2)),
                (end_x - head_size * math.cos(self.angle) + head_size/2 * math.cos(self.angle + math.pi/2),
                 end_y - head_size * math.sin(self.angle) + head_size/2 * math.sin(self.angle + math.pi/2))
            ]
            pygame.draw.polygon(screen, self.color, points)

            # Draw elemental effect
            if self.element == Element.FIRE and self.burning:
                for i in range(5):
                    flame_x = self.x + random.randint(-5, 5)
                    flame_y = self.y + random.randint(-5, 5)
                    flame_size = random.randint(3, 8)
                    pygame.draw.circle(screen, YELLOW, (int(flame_x), int(flame_y)), flame_size)

            elif self.element == Element.ICE:
                pygame.draw.circle(screen, LIGHT_BLUE, (int(self.x), int(self.y)), 8, 2)

            elif self.element == Element.LIGHTNING:
                # Lightning crackle effect
                for i in range(3):
                    bolt_x = self.x + random.randint(-8, 8)
                    bolt_y = self.y + random.randint(-8, 8)
                    pygame.draw.line(screen, YELLOW, (self.x, self.y), (bolt_x, bolt_y), 2)

            elif self.element == Element.POISON:
                pygame.draw.circle(screen, POISON_GREEN, (int(self.x), int(self.y)), 10, 2)

    def apply_element_effect(self, target, game):
        if self.special_used:
            return

        self.special_used = True

        # Apply skill tree bonuses
        fire_damage = self.skill_tree.get_effect("fire_damage") if self.skill_tree else 1.0
        wind_power = self.skill_tree.get_effect("wind_power") if self.skill_tree else 1.0

        if self.element == Element.FIRE:
            if hasattr(target, 'flammable') and target.flammable:
                target.burning = True
                target.burn_damage = 2 * fire_damage
                self.burning = True

        elif self.element == Element.ICE:
            if hasattr(target, 'freezable') and target.freezable:
                target.frozen = True
                if self.skill_tree:
                    target.freeze_duration = 180 * self.skill_tree.get_effect("ice_duration")

            for water in game.waters:
                if (abs(self.x - water.x) < water.width/2 and
                    abs(self.y - water.y) < water.height/2):
                    barrier_size = 60
                    if self.skill_tree:
                        barrier_size += 20 * self.skill_tree.get_effect("earth_barrier")
                    game.blocks.append(Block(self.x - barrier_size/2, water.y - 10,
                                           barrier_size, 10, Material.ICE_BLOCK))

        elif self.element == Element.EARTH:
            barrier_size = 50
            if self.skill_tree:
                barrier_size += 20 * self.skill_tree.get_effect("earth_barrier")
            barrier_x = self.x - barrier_size/2
            barrier_y = self.y - 15
            game.blocks.append(Block(barrier_x, barrier_y, barrier_size, 30, Material.EARTHEN, temporary=True))

        elif self.element == Element.WIND:
            self.velocity_x *= 1.5 * wind_power
            self.velocity_y *= 1.2 * wind_power

        elif self.element == Element.LIGHTNING:
            # Chain lightning effect
            chain_count = 3  # Default
            if self.skill_tree:
                chain_count = self.skill_tree.get_effect("lightning_chain")

            # Find nearby enemies to chain to
            nearby_enemies = []
            for enemy in game.enemies:
                if enemy.alive and enemy != target and hasattr(target, 'x'):
                    distance = math.sqrt((self.x - enemy.x)**2 + (self.y - enemy.y)**2)
                    if distance < 150:  # Chain range
                        nearby_enemies.append((enemy, distance))

            # Sort by distance and take closest ones
            nearby_enemies.sort(key=lambda x: x[1])
            for i, (enemy, dist) in enumerate(nearby_enemies):
                if i < chain_count:
                    # Damage the chained enemy
                    enemy.health -= 1
                    # Draw lightning bolt to enemy
                    pygame.draw.line(screen, LIGHTNING_YELLOW,
                                   (int(self.x), int(self.y)),
                                   (int(enemy.x), int(enemy.y)), 3)

        elif self.element == Element.POISON:
            if hasattr(target, 'alive') and target.alive:
                target.poisoned = True
                target.poison_damage = 1
                spread_radius = 50
                if self.skill_tree:
                    spread_radius *= self.skill_tree.get_effect("poison_spread")

                # Poison spread to nearby enemies
                for enemy in game.enemies:
                    if enemy.alive and enemy != target:
                        distance = math.sqrt((target.x - enemy.x)**2 + (target.y - enemy.y)**2)
                        if distance < spread_radius:
                            enemy.poisoned = True
                            enemy.poison_damage = 1

class Enemy:
    def __init__(self, x, y, enemy_type=EnemyType.KNIGHT, is_boss=False):
        self.x = x
        self.y = y
        self.radius = ENEMY_RADIUS * (2 if is_boss else 1)
        self.enemy_type = enemy_type
        self.is_boss = is_boss
        self.color = self.get_color()
        self.alive = True
        self.health = self.get_health()
        self.max_health = self.health
        self.burning = False
        self.burn_timer = 0
        self.frozen = False
        self.freeze_timer = 0
        self.poisoned = False
        self.poison_timer = 0
        self.attack_timer = 0
        self.projectiles = []  # For boss attacks

    def get_color(self):
        if self.is_boss:
            return DARK_PURPLE
        return {
            EnemyType.KNIGHT: GREY,
            EnemyType.WIZARD: PURPLE,
            EnemyType.ARCHER: GREEN,
            EnemyType.DRAGON: RED
        }[self.enemy_type]

    def get_health(self):
        base_health = {
            EnemyType.KNIGHT: 2,
            EnemyType.WIZARD: 1,
            EnemyType.ARCHER: 1,
            EnemyType.DRAGON: 3
        }[self.enemy_type]
        return base_health * (5 if self.is_boss else 1)

    def update(self, game):
        if self.burning:
            self.burn_timer += 1
            if self.burn_timer % 30 == 0:
                self.health -= 1
            if self.burn_timer > 90:
                self.burning = False
                self.burn_timer = 0

        if self.frozen:
            self.freeze_timer += 1
            if self.freeze_timer > 180:
                self.frozen = False
                self.freeze_timer = 0

        if self.poisoned:
            self.poison_timer += 1
            if self.poison_timer % 60 == 0:  # Poison damage every second
                self.health -= 1
            if self.poison_timer > 300:  # Poison lasts 5 seconds
                self.poisoned = False
                self.poison_timer = 0

        # Boss attacks
        if self.is_boss and self.alive:
            self.attack_timer += 1
            if self.attack_timer > 120:  # Attack every 2 seconds
                self.attack_timer = 0
                self.attack(game)

        # Update projectiles
        for projectile in self.projectiles[:]:
            projectile[0] += projectile[2]  # x += velocity_x
            projectile[1] += projectile[3]  # y += velocity_y

            # Remove if out of bounds
            if (projectile[0] < -50 or projectile[0] > WIDTH + 50 or
                projectile[1] < -50 or projectile[1] > HEIGHT + 50):
                self.projectiles.remove(projectile)

        if self.health <= 0:
            self.alive = False

    def attack(self, game):
        if self.enemy_type == EnemyType.WIZARD or self.is_boss:
            # Shoot a projectile at the player's bow
            bow_x, bow_y = 100, HEIGHT - 100
            dx = bow_x - self.x
            dy = bow_y - self.y
            distance = math.sqrt(dx*dx + dy*dy)

            if distance > 0:
                speed = 3
                self.projectiles.append([
                    self.x, self.y,  # position
                    dx/distance * speed,  # velocity_x
                    dy/distance * speed,  # velocity_y
                    10  # radius
                ])

    def draw(self):
        if self.alive:
            # Draw boss crown
            if self.is_boss:
                pygame.draw.polygon(screen, YELLOW, [
                    (int(self.x - 15), int(self.y - self.radius - 5)),
                    (int(self.x), int(self.y - self.radius - 20)),
                    (int(self.x + 15), int(self.y - self.radius - 5))
                ])

            # Draw status effects
            if self.frozen:
                pygame.draw.circle(screen, ICE_BLUE, (int(self.x), int(self.y)), self.radius + 5, 3)

            if self.burning:
                for i in range(3):
                    flame_x = self.x + random.randint(-10, 10)
                    flame_y = self.y - random.randint(5, 15)
                    pygame.draw.circle(screen, ORANGE, (int(flame_x), int(flame_y)), random.randint(3, 6))

            if self.poisoned:
                pygame.draw.circle(screen, POISON_GREEN, (int(self.x), int(self.y)), self.radius + 3, 2)

            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

            # Draw enemy-specific features
            if self.enemy_type == EnemyType.KNIGHT:
                pygame.draw.rect(screen, BLACK, (int(self.x - 8), int(self.y - 15), 16, 10))
            elif self.enemy_type == EnemyType.WIZARD:
                pygame.draw.polygon(screen, BLUE, [
                    (int(self.x - 10), int(self.y - 10)),
                    (int(self.x + 10), int(self.y - 10)),
                    (int(self.x), int(self.y - 25))
                ])
            elif self.enemy_type == EnemyType.ARCHER:
                pygame.draw.arc(screen, BROWN, (int(self.x - 15), int(self.y - 5), 30, 20), 0, math.pi, 2)
            elif self.enemy_type == EnemyType.DRAGON:
                # Dragon wings
                pygame.draw.ellipse(screen, self.color, (int(self.x - 25), int(self.y - 10), 50, 15))

            # Health bar (more detailed for bosses)
            bar_width = 40 if self.is_boss else 20
            bar_height = 8 if self.is_boss else 5
            y_offset = self.radius + 15 if self.is_boss else self.radius + 10

            pygame.draw.rect(screen, RED, (int(self.x - bar_width/2), int(self.y - y_offset), bar_width, bar_height))
            pygame.draw.rect(screen, GREEN, (int(self.x - bar_width/2), int(self.y - y_offset),
                                           bar_width * (self.health / self.max_health), bar_height))

            # Draw projectiles
            for proj in self.projectiles:
                pygame.draw.circle(screen, PURPLE, (int(proj[0]), int(proj[1])), proj[4])

class Block:
    def __init__(self, x, y, width, height, material=Material.WOOD, temporary=False):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.material = material
        self.temporary = temporary
        self.health = self.get_health()
        self.intact = True
        self.color = self.get_color()
        self.flammable = (material == Material.WOOD)
        self.freezable = (material != Material.STONE)
        self.burning = False
        self.burn_timer = 0

    def get_color(self):
        return {
            Material.WOOD: BROWN,
            Material.STONE: GREY,
            Material.ICE_BLOCK: ICE_BLUE,
            Material.EARTHEN: EARTH_BROWN,
            Material.METAL: GREY
        }[self.material]

    def get_health(self):
        return {
            Material.WOOD: 60,
            Material.STONE: 120,
            Material.ICE_BLOCK: 40,
            Material.EARTHEN: 80,
            Material.METAL: 150
        }[self.material]

    def update(self):
        if self.burning and self.flammable:
            self.burn_timer += 1
            if self.burn_timer % 20 == 0:  # Take damage every 20 frames
                self.health -= 5
            if self.burn_timer > 100 or self.health <= 0:
                self.burning = False
                self.intact = False

        if self.temporary:
            self.health -= 1
            if self.health <= 0:
                self.intact = False

    def draw(self):
        if self.intact:
            pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height))

            # Draw material-specific details
            if self.material == Material.WOOD:
                # Wood grain
                for i in range(3):
                    y_pos = self.y + (i + 1) * self.height / 4
                    pygame.draw.line(screen, (101, 67, 33), (self.x, y_pos), (self.x + self.width, y_pos), 1)

            elif self.material == Material.STONE:
                # Stone texture
                for i in range(5):
                    stone_x = self.x + random.randint(0, self.width)
                    stone_y = self.y + random.randint(0, self.height)
                    pygame.draw.circle(screen, (100, 100, 100), (stone_x, stone_y), 2)

            elif self.material == Material.METAL:
                # Metal shine
                pygame.draw.line(screen, (200, 200, 200), (self.x, self.y), (self.x + self.width, self.y), 1)

            # Draw burning effect
            if self.burning:
                for i in range(5):
                    flame_x = self.x + random.randint(0, self.width)
                    flame_y = self.y - random.randint(5, 15)
                    pygame.draw.circle(screen, ORANGE, (int(flame_x), int(flame_y)), random.randint(3, 8))

            # Draw cracks for damaged blocks
            if self.health < self.get_health():
                damage_level = (self.get_health() - self.health) / self.get_health()
                if damage_level > 0.3:
                    pygame.draw.line(screen, BLACK, (self.x, self.y),
                                   (self.x + self.width, self.y + self.height), 2)
                if damage_level > 0.6:
                    pygame.draw.line(screen, BLACK, (self.x + self.width, self.y),
                                   (self.x, self.y + self.height), 2)

class Water:
    def __init__(self, x, y, width, height):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.frozen = False

    def draw(self):
        if self.frozen:
            # Draw ice
            s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            s.fill((200, 230, 255, 150))
            screen.blit(s, (self.x, self.y))

            # Ice cracks
            pygame.draw.line(screen, LIGHT_BLUE, (self.x, self.y + self.height/2),
                           (self.x + self.width, self.y + self.height/2), 2)
        else:
            # Draw water with waves
            s = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            s.fill((0, 100, 200, 100))
            screen.blit(s, (self.x, self.y))

            # Wave effect
            for i in range(5):
                wave_y = self.y + i * 5
                pygame.draw.arc(screen, (0, 150, 255),
                              (self.x - 10, wave_y, self.width + 20, 10), 0, math.pi, 1)

class Bow:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.angle = -math.pi/4  # 45 degrees up
        self.pull_strength = 0

    def draw(self, dragging, mouse_pos, current_element):
        # Draw bow base
        pygame.draw.arc(screen, BROWN, (self.x - 20, self.y - 40, 40, 80), math.pi/4, 3*math.pi/4, 5)

        # Draw bowstring
        if dragging and mouse_pos:
            string_end_x = self.x + math.cos(self.angle) * 40
            string_end_y = self.y + math.sin(self.angle) * 40
            pygame.draw.line(screen, BLACK, (self.x - 15, self.y), (mouse_pos[0], mouse_pos[1]), 2)
            pygame.draw.line(screen, BLACK, (self.x + 15, self.y), (mouse_pos[0], mouse_pos[1]), 2)
        else:
            pygame.draw.line(screen, BLACK, (self.x - 15, self.y), (self.x - 15, self.y - 30), 2)
            pygame.draw.line(screen, BLACK, (self.x + 15, self.y), (self.x + 15, self.y - 30), 2)

        # Draw current element indicator
        colors = {
            Element.FIRE: FIRE_ORANGE,
            Element.ICE: ICE_BLUE,
            Element.EARTH: EARTH_BROWN,
            Element.WIND: WIND_WHITE,
            Element.LIGHTNING: LIGHTNING_YELLOW,
            Element.POISON: POISON_GREEN
        }
        pygame.draw.circle(screen, colors[current_element], (self.x, self.y - 50), 8)

class Particle:
    def __init__(self, x, y, color, element=None):
        self.x = x
        self.y = y
        self.color = color
        self.element = element
        self.size = random.randint(2, 5)
        self.speed_x = random.uniform(-3, 3)
        self.speed_y = random.uniform(-3, 3)
        self.life = 100

        # Element-specific particle behavior
        if element == Element.FIRE:
            self.speed_y -= random.uniform(1, 3)  # Fire rises
        elif element == Element.ICE:
            self.speed_y += random.uniform(0, 1)  # Ice falls slowly

    def update(self):
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 2

        # Element effects
        if self.element == Element.FIRE:
            self.size = max(1, self.size - 0.1)  # Fire shrinks

    def draw(self):
        alpha = min(255, self.life * 2)

        if self.element == Element.FIRE:
            # Flickering fire effect
            flicker_color = (
                min(255, self.color[0] + random.randint(-20, 20)),
                min(255, self.color[1] + random.randint(-10, 10)),
                self.color[2]
            )
            pygame.draw.circle(screen, flicker_color, (int(self.x), int(self.y)), int(self.size))
        else:
            s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, self.color + (alpha,), (self.size, self.size), self.size)
            screen.blit(s, (int(self.x - self.size), int(self.y - self.size)))

class GameState(Enum):
    MAIN_MENU = 1
    PLAYING = 2
    SKILL_TREE = 3
    LEVEL_SELECT = 4
    GAME_OVER = 5
    LEVEL_COMPLETE = 6

class ElementalArchersExpanded:
    def __init__(self):
        self.screen = screen
        self.clock = pygame.time.Clock()
        self.particles = []
        self.score = 0
        self.total_score = 0
        self.level = 1
        self.max_level = 4
        self.game_state = GameState.MAIN_MENU
        self.skill_tree = SkillTree()
        self.current_element = Element.FIRE
        self.weather = Weather.CALM
        self.weather_timer = 0
        self.unlocked_elements = {Element.FIRE, Element.ICE}  # Start with basic elements
        self.load_level(self.level)

    def load_level(self, level_num):
        self.arrows = []
        self.enemies = []
        self.blocks = []
        self.waters = []
        self.current_arrow_index = 0
        self.dragging = False
        self.drag_start_pos = None
        self.game_over = False
        self.level_complete = False
        self.score = 0
        self.level = level_num

        # Add extra arrows based on skill tree
        base_arrows = 4
        extra_arrows = int(self.skill_tree.get_effect("extra_arrows")) if hasattr(self.skill_tree, 'get_effect') else 0
        total_arrows = base_arrows + extra_arrows

        # Create arrows with available elements
        available_elements = list(self.unlocked_elements)
        for i in range(total_arrows):
            element = available_elements[i % len(available_elements)]
            self.arrows.append(Arrow(100, HEIGHT - 100, element, self.skill_tree))

        # Level configurations
        if level_num == 1:
            self.enemies = [
                Enemy(600, HEIGHT - 40, EnemyType.KNIGHT),
                Enemy(650, HEIGHT - 40, EnemyType.ARCHER)
            ]
            self.create_castle_structure1()

        elif level_num == 2:
            self.enemies = [
                Enemy(700, HEIGHT - 40, EnemyType.KNIGHT),
                Enemy(750, HEIGHT - 40, EnemyType.WIZARD),
                Enemy(650, HEIGHT - 140, EnemyType.ARCHER)
            ]
            self.create_castle_structure2()
            self.waters.append(Water(500, HEIGHT - 30, 200, 30))

        elif level_num == 3:
            # Unlock more elements
            self.unlocked_elements.add(Element.EARTH)
            self.unlocked_elements.add(Element.WIND)

            self.enemies = [
                Enemy(600, HEIGHT - 40, EnemyType.KNIGHT),
                Enemy(700, HEIGHT - 40, EnemyType.WIZARD),
                Enemy(650, HEIGHT - 140, EnemyType.ARCHER),
                Enemy(750, HEIGHT - 200, EnemyType.DRAGON)
            ]
            self.create_castle_structure3()

        elif level_num == 4:
            # Unlock advanced elements
            self.unlocked_elements.add(Element.LIGHTNING)
            self.unlocked_elements.add(Element.POISON)

            # Boss level
            self.enemies = [
                Enemy(WIDTH - 150, HEIGHT - 100, EnemyType.WIZARD, is_boss=True)
            ]
            self.create_boss_arena()

        self.bow = Bow(100, HEIGHT - 100)

        # Reset weather
        self.weather = Weather.CALM
        self.weather_timer = 0

    def create_castle_structure1(self):
        # Simple castle wall
        for i in range(3):
            self.blocks.append(Block(500, HEIGHT - (i+2) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, Material.WOOD))
            self.blocks.append(Block(550, HEIGHT - (i+2) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, Material.WOOD))

        self.blocks.append(Block(525, HEIGHT - 5 * BLOCK_SIZE, BLOCK_SIZE * 2, BLOCK_SIZE, Material.WOOD))

        # Stone base
        for i in range(8):
            self.blocks.append(Block(450 + i * BLOCK_SIZE, HEIGHT - BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, Material.STONE))

    def create_castle_structure2(self):
        # More complex castle with different materials
        # Stone base
        for i in range(10):
            self.blocks.append(Block(450 + i * BLOCK_SIZE, HEIGHT - BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, Material.STONE))

        # Wooden structures
        self.blocks.append(Block(500, HEIGHT - 2 * BLOCK_SIZE, BLOCK_SIZE * 3, BLOCK_SIZE, Material.WOOD))
        self.blocks.append(Block(550, HEIGHT - 3 * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE * 2, Material.WOOD))

        # Stone tower
        for i in range(4):
            self.blocks.append(Block(650, HEIGHT - (i+2) * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, Material.STONE))

        # Wooden platform for archer
        self.blocks.append(Block(620, HEIGHT - 5 * BLOCK_SIZE, BLOCK_SIZE * 2, BLOCK_SIZE // 2, Material.WOOD))

    def create_castle_structure3(self):
        # Dragon level - even more complex
        # Stone base
        for i in range(12):
            self.blocks.append(Block(400 + i * BLOCK_SIZE, HEIGHT - BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, Material.STONE))

        # Metal structures
        self.blocks.append(Block(500, HEIGHT - 2 * BLOCK_SIZE, BLOCK_SIZE * 3, BLOCK_SIZE, Material.METAL))
        self.blocks.append(Block(600, HEIGHT - 3 * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE * 2, Material.METAL))

        # Wooden platforms
        self.blocks.append(Block(550, HEIGHT - 5 * BLOCK_SIZE, BLOCK_SIZE * 4, BLOCK_SIZE // 2, Material.WOOD))

        # Earth barriers
        self.blocks.append(Block(480, HEIGHT - 3 * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE, Material.EARTHEN))

    def create_boss_arena(self):
        # Create a challenging arena for the boss battle
        # Protective barriers around boss
        self.blocks.append(Block(WIDTH - 200, HEIGHT - 150, 100, 20, Material.STONE))
        self.blocks.append(Block(WIDTH - 250, HEIGHT - 130, 20, 100, Material.STONE))
        self.blocks.append(Block(WIDTH - 130, HEIGHT - 130, 20, 100, Material.STONE))

        # Obstacles in the arena
        for i in range(3):
            self.blocks.append(Block(400 + i * 100, HEIGHT - 80, 40, 60, Material.WOOD))

        # Water moat
        self.waters.append(Water(300, HEIGHT - 40, 400, 40))

    def change_weather(self):
        self.weather_timer += 1
        if self.weather_timer > 300:  # Change weather every 300 frames
            self.weather = random.choice(list(Weather))
            self.weather_timer = 0

            # Create weather change particles
            if self.weather == Weather.WINDY:
                for _ in range(20):
                    self.particles.append(Particle(
                        random.randint(0, WIDTH), random.randint(0, HEIGHT//2),
                        WIND_WHITE, Element.WIND
                    ))
            elif self.weather == Weather.RAINY:
                for _ in range(30):
                    self.particles.append(Particle(
                        random.randint(0, WIDTH), random.randint(0, HEIGHT),
                        LIGHT_BLUE, None
                    ))
            elif self.weather == Weather.STORMY:
                for _ in range(15):
                    self.particles.append(Particle(
                        random.randint(0, WIDTH), random.randint(0, HEIGHT//2),
                        LIGHTNING_YELLOW, Element.LIGHTNING
                    ))

    def activate_element_ability(self):
        if self.current_arrow_index < len(self.arrows):
            arrow = self.arrows[self.current_arrow_index]
            if arrow.launched and arrow.active and not arrow.special_used:
                # Find closest target for the ability
                closest_target = None
                min_distance = float('inf')

                # Check enemies
                for enemy in self.enemies:
                    if enemy.alive:
                        distance = math.sqrt((arrow.x - enemy.x)**2 + (arrow.y - enemy.y)**2)
                        if distance < min_distance and distance < 150:  # Range limit
                            min_distance = distance
                            closest_target = enemy

                # Check blocks
                for block in self.blocks:
                    if block.intact:
                        block_center_x = block.x + block.width/2
                        block_center_y = block.y + block.height/2
                        distance = math.sqrt((arrow.x - block_center_x)**2 + (arrow.y - block_center_y)**2)
                        if distance < min_distance and distance < 150:
                            min_distance = distance
                            closest_target = block

                # Check water
                for water in self.waters:
                    water_center_x = water.x + water.width/2
                    water_center_y = water.y + water.height/2
                    distance = math.sqrt((arrow.x - water_center_x)**2 + (arrow.y - water_center_y)**2)
                    if distance < min_distance and distance < 150:
                        min_distance = distance
                        closest_target = water

                if closest_target:
                    arrow.apply_element_effect(closest_target, self)

                    # Create ability particles
                    for _ in range(15):
                        self.particles.append(Particle(
                            arrow.x, arrow.y, arrow.color, arrow.element
                        ))

    def update(self):
        # Update weather
        if self.game_state == GameState.PLAYING:
            self.change_weather()

        # Update current arrow
        if self.current_arrow_index < len(self.arrows):
            self.arrows[self.current_arrow_index].update(self.weather)

        # Update enemies
        for enemy in self.enemies:
            enemy.update(self)

        # Update blocks
        for block in self.blocks:
            block.update()

        # Update particles
        for particle in self.particles[:]:
            particle.update()
            if particle.life <= 0:
                self.particles.remove(particle)

        # Remove temporary blocks after some time
        for block in self.blocks[:]:
            if hasattr(block, 'temporary') and not block.intact:
                self.blocks.remove(block)

        # Check collisions
        self.check_collisions()

        # Check if we need to switch to next arrow
        if self.current_arrow_index < len(self.arrows):
            arrow = self.arrows[self.current_arrow_index]
            if not arrow.active and not self.game_over and not self.level_complete:
                if self.current_arrow_index < len(self.arrows) - 1:
                    self.current_arrow_index += 1
                else:
                    # No more arrows
                    if not any(enemy.alive for enemy in self.enemies):
                        self.level_complete = True
                        self.skill_tree.skill_points += 200  # Reward skill points
                        self.total_score += self.score
                    else:
                        self.game_over = True

    def check_collisions(self):
        if self.current_arrow_index >= len(self.arrows):
            return

        arrow = self.arrows[self.current_arrow_index]

        if not arrow.active:
            return

        # Check collision with enemies
        for enemy in self.enemies:
            if enemy.alive:
                distance = math.sqrt((arrow.x - enemy.x)**2 + (arrow.y - enemy.y)**2)
                if distance < arrow.length/2 + enemy.radius:
                    enemy.health -= 1
                    if enemy.health <= 0:
                        enemy.alive = False
                        self.score += 1000 if enemy.enemy_type == EnemyType.KNIGHT else 500

                    # Create hit particles
                    for _ in range(10):
                        self.particles.append(Particle(enemy.x, enemy.y, enemy.color))

                    # Apply elemental effect on hit
                    if not arrow.special_used:
                        arrow.apply_element_effect(enemy, self)

        # Check collision with blocks
        for block in self.blocks:
            if block.intact:
                if (arrow.x + arrow.length/2 > block.x and
                    arrow.x - arrow.length/2 < block.x + block.width and
                    arrow.y + arrow.length/2 > block.y and
                    arrow.y - arrow.length/2 < block.y + block.height):

                    # Damage block based on velocity and element
                    damage = int(math.sqrt(arrow.velocity_x**2 + arrow.velocity_y**2) / 3)
                    if arrow.element == Element.EARTH:
                        damage *= 2  # Earth arrows do extra damage to structures

                    block.health -= damage

                    # Create block hit particles
                    block_center_x = block.x + block.width/2
                    block_center_y = block.y + block.height/2
                    for _ in range(8):
                        self.particles.append(Particle(block_center_x, block_center_y, block.color))

                    if block.health <= 0:
                        block.intact = False
                        self.score += 50 if block.material == Material.WOOD else 100

                    # Apply elemental effect
                    if not arrow.special_used:
                        arrow.apply_element_effect(block, self)

                    # Bounce effect (reduced for earth arrows)
                    bounce_factor = 0.3 if arrow.element == Element.EARTH else 0.7
                    arrow.velocity_x *= -bounce_factor
                    arrow.velocity_y *= -bounce_factor

        # Check collision with water
        for water in self.waters:
            if (arrow.x > water.x and arrow.x < water.x + water.width and
                arrow.y > water.y and arrow.y < water.y + water.height):

                if not water.frozen:
                    arrow.active = False

                    # Create splash particles
                    for _ in range(15):
                        self.particles.append(Particle(arrow.x, water.y, LIGHT_BLUE))

                # Apply ice effect if arrow is ice type
                if arrow.element == Element.ICE and not arrow.special_used:
                    arrow.apply_element_effect(water, self)

        # Check win/lose conditions
        if not any(enemy.alive for enemy in self.enemies):
            self.level_complete = True

        if self.current_arrow_index == len(self.arrows) - 1 and not arrow.active and not self.level_complete:
            if any(enemy.alive for enemy in self.enemies):
                self.game_over = True

    def draw_main_menu(self):
        screen.fill((30, 30, 50))

        font_big = pygame.font.SysFont(None, 60)
        font_medium = pygame.font.SysFont(None, 40)

        # Title
        title_text = font_big.render("Elemental Archers", True, FIRE_ORANGE)
        screen.blit(title_text, (WIDTH//2 - 200, HEIGHT//2 - 200))

        # Menu options
        start_text = font_medium.render("Press S to Start Game", True, WHITE)
        screen.blit(start_text, (WIDTH//2 - 150, HEIGHT//2 - 50))

        skill_text = font_medium.render("Press K for Skill Tree", True, WHITE)
        screen.blit(skill_text, (WIDTH//2 - 150, HEIGHT//2))

        level_text = font_medium.render("Press L for Level Select", True, WHITE)
        screen.blit(level_text, (WIDTH//2 - 150, HEIGHT//2 + 50))

        # Instructions
        small_font = pygame.font.SysFont(None, 24)
        instr_text = small_font.render("Battle with Fire, Ice, Earth, Wind, Lightning & Poison arrows!", True, LIGHT_BLUE)
        screen.blit(instr_text, (WIDTH//2 - 250, HEIGHT - 100))

    def draw_level_select(self):
        screen.fill((40, 40, 60))

        font_big = pygame.font.SysFont(None, 50)
        font_medium = pygame.font.SysFont(None, 36)

        # Title
        title_text = font_big.render("Select Level", True, WHITE)
        screen.blit(title_text, (WIDTH//2 - 120, HEIGHT//2 - 200))

        # Level buttons
        for i in range(1, self.max_level + 1):
            btn_y = HEIGHT//2 - 100 + i * 80
            color = WHITE if i <= self.level + 1 else GREY  # Unlock new levels progressively

            level_complete = i <= self.level
            status = "✓" if level_complete else ""
            level_text = font_medium.render(f"Level {i} {status}", True, color)
            screen.blit(level_text, (WIDTH//2 - 50, btn_y))

            # Draw button rectangle
            pygame.draw.rect(screen, color, (WIDTH//2 - 80, btn_y - 5, 160, 40), 2)

    def handle_event(self, event):
        if self.game_state == GameState.MAIN_MENU:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_s:
                    self.game_state = GameState.LEVEL_SELECT
                elif event.key == pygame.K_k:
                    self.game_state = GameState.SKILL_TREE
                elif event.key == pygame.K_l:
                    self.game_state = GameState.LEVEL_SELECT

        elif self.game_state == GameState.LEVEL_SELECT:
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                # Level buttons
                for i in range(1, self.max_level + 1):
                    btn_y = HEIGHT//2 - 100 + i * 80  # Same as in draw method
                    btn_x_start = WIDTH//2 - 80  # Same as rect start
                    btn_x_end = btn_x_start + 160  # Same as rect width
                    btn_y_end = btn_y - 5 + 40     # Same as rect height offset
                    if btn_x_start <= mouse_x <= btn_x_end and btn_y - 5 <= mouse_y <= btn_y_end:
                        self.level = i
                        self.game_state = GameState.PLAYING
                        self.load_level(self.level)
                        break
                # Back button (need to add this properly - for now, press ESC or something)
                # Since back button wasn't drawn, let's add ESC key handling
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.game_state = GameState.MAIN_MENU

        elif self.game_state == GameState.SKILL_TREE:
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_x, mouse_y = pygame.mouse.get_pos()
                # Skill buttons
                skills = list(self.skill_tree.skills.keys())
                for i, skill in enumerate(skills):
                    btn_y = 150 + i * 50
                    if 500 <= mouse_x <= 700 and btn_y <= mouse_y <= btn_y + 30:
                        if self.skill_tree.can_upgrade(skill):
                            self.skill_tree.upgrade(skill)
                # Back button
                if 400 <= mouse_x <= 500 and 500 <= mouse_y <= 540:
                    self.game_state = GameState.MAIN_MENU

        elif self.game_state == GameState.PLAYING:
            # Existing game controls
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.load_level(self.level)
                if event.key == pygame.K_SPACE:
                    self.activate_element_ability()
                if event.key == pygame.K_ESCAPE:
                    self.game_state = GameState.MAIN_MENU

                # Element switching - only allow unlocked elements
                elements_order = [Element.FIRE, Element.ICE, Element.EARTH,
                                Element.WIND, Element.LIGHTNING, Element.POISON]
                current_index = elements_order.index(self.current_element) if self.current_element in elements_order else 0

                if event.key == pygame.K_RIGHT:
                    next_index = (current_index + 1) % len(elements_order)
                    while elements_order[next_index] not in self.unlocked_elements:
                        next_index = (next_index + 1) % len(elements_order)
                    self.current_element = elements_order[next_index]

                if event.key == pygame.K_LEFT:
                    next_index = (current_index - 1) % len(elements_order)
                    while elements_order[next_index] not in self.unlocked_elements:
                        next_index = (next_index - 1) % len(elements_order)
                    self.current_element = elements_order[next_index]

            if event.type == pygame.MOUSEBUTTONDOWN and not self.game_over and not self.level_complete:
                if self.current_arrow_index < len(self.arrows):
                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    distance = math.sqrt((mouse_x - self.bow.x)**2 + (mouse_y - self.bow.y)**2)

                    if distance < 50 and not self.arrows[self.current_arrow_index].launched:
                        self.dragging = True
                        self.drag_start_pos = (mouse_x, mouse_y)

            if event.type == pygame.MOUSEBUTTONUP and self.dragging:
                self.dragging = False
                if self.current_arrow_index < len(self.arrows):
                    arrow = self.arrows[self.current_arrow_index]

                    mouse_x, mouse_y = pygame.mouse.get_pos()
                    dx = self.bow.x - mouse_x
                    dy = self.bow.y - mouse_y
                    distance = math.sqrt(dx**2 + dy**2)

                    max_pull = 100
                    if distance > max_pull:
                        dx = dx * max_pull / distance
                        dy = dy * max_pull / distance
                        distance = max_pull

                    power = LAUNCH_POWER * (distance / max_pull)
                    arrow.velocity_x = dx * power / 50
                    arrow.velocity_y = dy * power / 50
                    arrow.launched = True

                    arrow.x = self.bow.x
                    arrow.y = self.bow.y
                    arrow.angle = math.atan2(arrow.velocity_y, arrow.velocity_x)

        elif self.game_state in [GameState.GAME_OVER, GameState.LEVEL_COMPLETE]:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.load_level(self.level)
                elif event.key == pygame.K_n and self.level_complete and self.level < self.max_level:
                    self.level += 1
                    self.skill_tree.skill_points += 200  # Reward skill points
                    self.total_score += self.score
                    self.load_level(self.level)
                    self.game_state = GameState.PLAYING
                elif event.key == pygame.K_m:
                    self.game_state = GameState.MAIN_MENU

    def draw(self):
        if self.game_state == GameState.MAIN_MENU:
            self.draw_main_menu()
        elif self.game_state == GameState.LEVEL_SELECT:
            self.draw_level_select()
        elif self.game_state == GameState.SKILL_TREE:
            self.draw_skill_tree()
        elif self.game_state == GameState.PLAYING:
            self.draw_playing()
        elif self.game_state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.game_state == GameState.LEVEL_COMPLETE:
            self.draw_level_complete()

    def draw_skill_tree(self):
        screen.fill((50, 30, 70))

        font_big = pygame.font.SysFont(None, 50)
        font_medium = pygame.font.SysFont(None, 36)
        font_small = pygame.font.SysFont(None, 24)

        # Title
        title_text = font_big.render("Skill Tree", True, WHITE)
        screen.blit(title_text, (WIDTH//2 - 100, 50))

        # Skill points
        points_text = font_medium.render(f"Skill Points: {self.skill_tree.skill_points}", True, YELLOW)
        screen.blit(points_text, (WIDTH//2 - 100, 100))

        # Skills
        skills = list(self.skill_tree.skills.keys())
        for i, skill in enumerate(skills):
            btn_y = 150 + i * 50

            # Skill info
            skill_info = self.skill_tree.skills[skill]
            level = skill_info["level"]
            max_level = skill_info["max_level"]
            cost = skill_info["cost"]

            skill_text = font_medium.render(f"{skill.replace('_', ' ').title()}: {level}/{max_level}", True, WHITE)
            screen.blit(skill_text, (400, btn_y))

            # Upgrade button
            can_upgrade = self.skill_tree.can_upgrade(skill)
            button_color = GREEN if can_upgrade else GREY
            cost_text = font_small.render(f"Cost: {cost}", True, WHITE)
            screen.blit(cost_text, (700, btn_y))

            pygame.draw.rect(screen, button_color, (500, btn_y - 5, 200, 30), 2)

            upgrade_text = font_small.render("UPGRADE" if can_upgrade else "MAX/MISSING PTS", True, button_color)
            screen.blit(upgrade_text, (520, btn_y))

    def draw_playing(self):
        # Draw sky with weather effects
        sky_color = SKY_BLUE
        if self.weather == Weather.RAINY:
            sky_color = (100, 100, 150)
        elif self.weather == Weather.STORMY:
            sky_color = (80, 80, 120)

        screen.fill(sky_color)

        # Draw ground
        pygame.draw.rect(screen, DARK_GREEN, (0, HEIGHT - 20, WIDTH, 20))

        # Draw weather effects
        if self.weather == Weather.RAINY:
            for i in range(50):
                rain_x = (pygame.time.get_ticks() // 10 + i * 20) % WIDTH
                rain_y = (pygame.time.get_ticks() // 5 + i * 5) % HEIGHT
                pygame.draw.line(screen, LIGHT_BLUE, (rain_x, rain_y), (rain_x, rain_y + 10), 1)

        # Draw particles
        for particle in self.particles:
            particle.draw()

        # Draw water
        for water in self.waters:
            water.draw()

        # Draw blocks
        for block in self.blocks:
            block.draw()

        # Draw enemies
        for enemy in self.enemies:
            enemy.draw()

        # Draw arrows
        for arrow in self.arrows:
            arrow.draw()

        # Draw bow
        mouse_pos = pygame.mouse.get_pos() if self.dragging else None
        self.bow.draw(self.dragging, mouse_pos, self.current_element)

        # Draw UI
        self.draw_game_ui()

    def draw_game_ui(self):
        font = pygame.font.SysFont(None, 36)
        small_font = pygame.font.SysFont(None, 24)

        # Score
        score_text = font.render(f"Score: {self.score}", True, BLACK)
        screen.blit(score_text, (10, 10))

        # Total Score
        total_score_text = font.render(f"Total: {self.total_score}", True, BLACK)
        screen.blit(total_score_text, (10, 50))

        # Arrows left
        arrows_left = len(self.arrows) - self.current_arrow_index - (1 if self.current_arrow_index < len(self.arrows) and self.arrows[self.current_arrow_index].active else 0)
        arrows_text = font.render(f"Arrows: {arrows_left}", True, BLACK)
        screen.blit(arrows_text, (10, 90))

        # Enemies left
        enemies_left = sum(1 for enemy in self.enemies if enemy.alive)
        enemies_text = font.render(f"Enemies: {enemies_left}", True, BLACK)
        screen.blit(enemies_text, (10, 130))

        # Level
        level_text = font.render(f"Level: {self.level}", True, BLACK)
        screen.blit(level_text, (WIDTH - 150, 10))

        # Current element
        element_text = font.render(f"Element: {self.current_element.name}", True, self.current_element.value)
        screen.blit(element_text, (WIDTH - 250, 50))

        # Element controls
        controls_text = small_font.render("LEFT/RIGHT: Change Element", True, BLACK)
        screen.blit(controls_text, (WIDTH - 250, 90))

        # Special ability info
        if self.current_arrow_index < len(self.arrows):
            arrow = self.arrows[self.current_arrow_index]
            if arrow.launched and arrow.active and not arrow.special_used:
                ability_text = small_font.render("SPACE: Special Ability", True, BLACK)
                screen.blit(ability_text, (WIDTH - 250, 120))

        # Weather display
        weather_text = small_font.render(f"Weather: {self.weather.name}", True, BLACK)
        screen.blit(weather_text, (WIDTH - 200, 150))

        # Skill points
        skill_text = small_font.render(f"Skill Points: {self.skill_tree.skill_points}", True, YELLOW)
        screen.blit(skill_text, (10, HEIGHT - 30))

    def draw_game_over(self):
        self.draw_playing()  # Draw the game background

        font_big = pygame.font.SysFont(None, 60)
        font_medium = pygame.font.SysFont(None, 36)

        game_over_text = font_big.render("GAME OVER", True, RED)
        screen.blit(game_over_text, (WIDTH//2 - 150, HEIGHT//2 - 100))

        restart_text = font_medium.render("Press R to Restart Level", True, WHITE)
        screen.blit(restart_text, (WIDTH//2 - 170, HEIGHT//2))

        menu_text = font_medium.render("Press M for Main Menu", True, WHITE)
        screen.blit(menu_text, (WIDTH//2 - 150, HEIGHT//2 + 50))

        score_text = font_medium.render(f"Level Score: {self.score}", True, YELLOW)
        screen.blit(score_text, (WIDTH//2 - 120, HEIGHT//2 + 100))

    def draw_level_complete(self):
        self.draw_playing()  # Draw the game background

        font_big = pygame.font.SysFont(None, 60)
        font_medium = pygame.font.SysFont(None, 36)

        complete_text = font_big.render("LEVEL COMPLETE!", True, BLUE)
        screen.blit(complete_text, (WIDTH//2 - 200, HEIGHT//2 - 100))

        score_text = font_medium.render(f"Level Score: {self.score}", True, GREEN)
        screen.blit(score_text, (WIDTH//2 - 100, HEIGHT//2))

        if self.level < self.max_level:
            next_text = font_medium.render("Press N for Next Level", True, WHITE)
            screen.blit(next_text, (WIDTH//2 - 150, HEIGHT//2 + 50))

            reward_text = font_medium.render("+200 Skill Points", True, YELLOW)
            screen.blit(reward_text, (WIDTH//2 - 100, HEIGHT//2 + 100))

        menu_text = font_medium.render("Press M for Main Menu", True, WHITE)
        screen.blit(menu_text, (WIDTH//2 - 130, HEIGHT//2 + 150))

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                else:
                    self.handle_event(event)

            self.update()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()

# Main execution
if __name__ == "__main__":
    game = ElementalArchersExpanded()
    game.run()
