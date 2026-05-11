"""
Brotato-esque Game - A top-down roguelike shooter
Survive waves of enemies, upgrade your weapons, and reach the highest score!
"""

import pygame
import random
import math
from enum import Enum
from dataclasses import dataclass
from typing import List, Tuple

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60
WAVE_DURATION = 30  # seconds per wave

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 100, 255)
YELLOW = (255, 255, 0)
PURPLE = (150, 0, 255)
GRAY = (100, 100, 100)

class GameState(Enum):
    PLAYING = 1
    WAVE_COMPLETE = 2
    GAME_OVER = 3
    UPGRADE_SELECTION = 4

@dataclass
class Vector2:
    x: float
    y: float
    
    def distance_to(self, other: 'Vector2') -> float:
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def direction_to(self, other: 'Vector2') -> 'Vector2':
        dist = self.distance_to(other)
        if dist == 0:
            return Vector2(0, 0)
        return Vector2((other.x - self.x) / dist, (other.y - self.y) / dist)

class Player:
    def __init__(self, x: float, y: float):
        self.pos = Vector2(x, y)
        self.radius = 15
        self.speed = 300  # pixels per second
        self.health = 100
        self.max_health = 100
        self.weapons = [Weapon(self, WeaponType.PISTOL)]
        self.experience = 0
        self.level = 1
        self.invulnerable_time = 0
        
    def update(self, dt: float, keys: dict):
        # Movement
        velocity = Vector2(0, 0)
        if keys['up']:
            velocity.y -= self.speed
        if keys['down']:
            velocity.y += self.speed
        if keys['left']:
            velocity.x -= self.speed
        if keys['right']:
            velocity.x += self.speed
        
        # Normalize diagonal movement
        if velocity.x != 0 and velocity.y != 0:
            velocity.x *= 0.707
            velocity.y *= 0.707
        
        self.pos.x += velocity.x * dt
        self.pos.y += velocity.y * dt
        
        # Keep in bounds
        self.pos.x = max(self.radius, min(SCREEN_WIDTH - self.radius, self.pos.x))
        self.pos.y = max(self.radius, min(SCREEN_HEIGHT - self.radius, self.pos.y))
        
        # Update invulnerability
        if self.invulnerable_time > 0:
            self.invulnerable_time -= dt
        
        # Update weapons
        for weapon in self.weapons:
            weapon.update(dt)
    
    def take_damage(self, amount: int):
        if self.invulnerable_time <= 0:
            self.health -= amount
            self.invulnerable_time = 1.0  # 1 second invulnerability
    
    def gain_experience(self, amount: int):
        self.experience += amount
        exp_to_level = self.level * 100
        if self.experience >= exp_to_level:
            self.level_up()
    
    def level_up(self):
        self.level += 1
        self.health = self.max_health
        self.max_health += 10
        self.experience = 0
    
    def shoot(self, enemies: List['Enemy']):
        for weapon in self.weapons:
            weapon.shoot(enemies)
    
    def draw(self, surface: pygame.Surface):
        # Player body
        color = WHITE if self.invulnerable_time <= 0 else YELLOW
        pygame.draw.circle(surface, color, (int(self.pos.x), int(self.pos.y)), self.radius)
        
        # Health bar
        bar_width = 40
        bar_height = 5
        bar_x = self.pos.x - bar_width / 2
        bar_y = self.pos.y - self.radius - 10
        pygame.draw.rect(surface, RED, (bar_x, bar_y, bar_width, bar_height))
        health_width = (self.health / self.max_health) * bar_width
        pygame.draw.rect(surface, GREEN, (bar_x, bar_y, health_width, bar_height))

class WeaponType(Enum):
    PISTOL = 1
    RIFLE = 2
    SHOTGUN = 3
    ROCKET = 4

class Weapon:
    def __init__(self, player: Player, weapon_type: WeaponType):
        self.player = player
        self.weapon_type = weapon_type
        self.cooldown = 0
        self.bullets: List['Bullet'] = []
        
        # Weapon stats
        if weapon_type == WeaponType.PISTOL:
            self.fire_rate = 0.3
            self.bullet_speed = 500
            self.damage = 10
            self.spread = 0
        elif weapon_type == WeaponType.RIFLE:
            self.fire_rate = 0.1
            self.bullet_speed = 600
            self.damage = 5
            self.spread = 0.1
        elif weapon_type == WeaponType.SHOTGUN:
            self.fire_rate = 0.8
            self.bullet_speed = 400
            self.damage = 20
            self.spread = 0.4
        elif weapon_type == WeaponType.ROCKET:
            self.fire_rate = 1.5
            self.bullet_speed = 300
            self.damage = 50
            self.spread = 0
    
    def update(self, dt: float):
        if self.cooldown > 0:
            self.cooldown -= dt
        
        # Update bullets
        self.bullets = [b for b in self.bullets if b.alive]
        for bullet in self.bullets:
            bullet.update(dt)
    
    def shoot(self, enemies: List['Enemy']):
        if self.cooldown <= 0 and enemies:
            target = min(enemies, key=lambda e: self.player.pos.distance_to(e.pos))
            
            if self.weapon_type == WeaponType.SHOTGUN:
                # Shotgun spreads
                for i in range(5):
                    angle = math.atan2(target.pos.y - self.player.pos.y, 
                                      target.pos.x - self.player.pos.x)
                    angle += random.uniform(-self.spread, self.spread)
                    self.bullets.append(Bullet(
                        self.player.pos.x, self.player.pos.y,
                        math.cos(angle) * self.bullet_speed,
                        math.sin(angle) * self.bullet_speed,
                        self.damage
                    ))
            else:
                # Single bullet
                angle = math.atan2(target.pos.y - self.player.pos.y,
                                  target.pos.x - self.player.pos.x)
                angle += random.uniform(-self.spread, self.spread)
                self.bullets.append(Bullet(
                    self.player.pos.x, self.player.pos.y,
                    math.cos(angle) * self.bullet_speed,
                    math.sin(angle) * self.bullet_speed,
                    self.damage
                ))
            
            self.cooldown = self.fire_rate
    
    def draw(self, surface: pygame.Surface):
        for bullet in self.bullets:
            bullet.draw(surface)

class Bullet:
    def __init__(self, x: float, y: float, vx: float, vy: float, damage: int):
        self.pos = Vector2(x, y)
        self.vel = Vector2(vx, vy)
        self.damage = damage
        self.radius = 5
        self.alive = True
    
    def update(self, dt: float):
        self.pos.x += self.vel.x * dt
        self.pos.y += self.vel.y * dt
        
        # Out of bounds
        if (self.pos.x < 0 or self.pos.x > SCREEN_WIDTH or
            self.pos.y < 0 or self.pos.y > SCREEN_HEIGHT):
            self.alive = False
    
    def draw(self, surface: pygame.Surface):
        pygame.draw.circle(surface, YELLOW, (int(self.pos.x), int(self.pos.y)), self.radius)

class Enemy:
    def __init__(self, x: float, y: float, enemy_type: int = 0):
        self.pos = Vector2(x, y)
        self.health = 20 + enemy_type * 10
        self.max_health = self.health
        self.speed = 100 + enemy_type * 20
        self.radius = 10
        self.damage = 10 + enemy_type * 5
        self.experience_reward = 10 + enemy_type * 5
        self.alive = True
    
    def update(self, dt: float, player: Player):
        # Move towards player
        direction = self.pos.direction_to(player.pos)
        self.pos.x += direction.x * self.speed * dt
        self.pos.y += direction.y * self.speed * dt
    
    def take_damage(self, amount: int) -> bool:
        self.health -= amount
        return self.health <= 0
    
    def draw(self, surface: pygame.Surface):
        pygame.draw.circle(surface, RED, (int(self.pos.x), int(self.pos.y)), self.radius)
        
        # Health bar
        bar_width = 20
        bar_height = 3
        pygame.draw.rect(surface, RED, 
                        (self.pos.x - bar_width/2, self.pos.y - self.radius - 5, bar_width, bar_height))
        health_width = (self.health / self.max_health) * bar_width
        pygame.draw.rect(surface, GREEN, 
                        (self.pos.x - bar_width/2, self.pos.y - self.radius - 5, health_width, bar_height))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Brotato-esque Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        self.reset_game()
    
    def reset_game(self):
        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.enemies: List[Enemy] = []
        self.state = GameState.PLAYING
        self.wave = 1
        self.wave_time = WAVE_DURATION
        self.score = 0
        self.spawn_timer = 0
    
    def spawn_enemy(self):
        # Spawn at edges
        side = random.choice(['top', 'bottom', 'left', 'right'])
        if side == 'top':
            x = random.randint(0, SCREEN_WIDTH)
            y = -20
        elif side == 'bottom':
            x = random.randint(0, SCREEN_WIDTH)
            y = SCREEN_HEIGHT + 20
        elif side == 'left':
            x = -20
            y = random.randint(0, SCREEN_HEIGHT)
        else:
            x = SCREEN_WIDTH + 20
            y = random.randint(0, SCREEN_HEIGHT)
        
        enemy_type = min(self.wave // 3, 3)
        self.enemies.append(Enemy(x, y, enemy_type))
    
    def handle_input(self) -> bool:
        keys = {
            'up': False, 'down': False,
            'left': False, 'right': False,
            'quit': False
        }
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
        
        pressed = pygame.key.get_pressed()
        keys['up'] = pressed[pygame.K_w] or pressed[pygame.K_UP]
        keys['down'] = pressed[pygame.K_s] or pressed[pygame.K_DOWN]
        keys['left'] = pressed[pygame.K_a] or pressed[pygame.K_LEFT]
        keys['right'] = pressed[pygame.K_d] or pressed[pygame.K_RIGHT]
        
        return True
    
    def update(self, dt: float, keys: dict):
        if self.state == GameState.PLAYING:
            self.player.update(dt, keys)
            
            # Spawn enemies
            self.spawn_timer -= dt
            spawn_rate = 0.5 - (self.wave * 0.05)
            if self.spawn_timer <= 0:
                self.spawn_enemy()
                self.spawn_timer = spawn_rate
            
            # Update enemies
            for enemy in self.enemies:
                enemy.update(dt, self.player)
            
            # Shooting
            self.player.shoot(self.enemies)
            
            # Check bullet-enemy collisions
            for weapon in self.player.weapons:
                for bullet in weapon.bullets[:]:
                    for enemy in self.enemies[:]:
                        dist = bullet.pos.distance_to(enemy.pos)
                        if dist < bullet.radius + enemy.radius:
                            if enemy.take_damage(bullet.damage):
                                self.enemies.remove(enemy)
                                self.score += enemy.experience_reward
                                self.player.gain_experience(enemy.experience_reward)
                            bullet.alive = False
                            break
            
            # Check enemy-player collisions
            for enemy in self.enemies:
                dist = self.player.pos.distance_to(enemy.pos)
                if dist < self.player.radius + enemy.radius:
                    self.player.take_damage(enemy.damage)
            
            # Wave timer
            self.wave_time -= dt
            if self.wave_time <= 0:
                if not self.enemies:
                    self.state = GameState.WAVE_COMPLETE
            
            # Game over check
            if self.player.health <= 0:
                self.state = GameState.GAME_OVER
    
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.state == GameState.PLAYING:
            # Draw game world
            self.player.draw(self.screen)
            
            for enemy in self.enemies:
                enemy.draw(self.screen)
            
            for weapon in self.player.weapons:
                weapon.draw(self.screen)
            
            # UI
            level_text = self.font.render(f"Level: {self.player.level}", True, WHITE)
            self.screen.blit(level_text, (10, 10))
            
            score_text = self.font.render(f"Score: {self.score}", True, WHITE)
            self.screen.blit(score_text, (10, 50))
            
            wave_text = self.font.render(f"Wave: {self.wave}", True, WHITE)
            self.screen.blit(wave_text, (10, 90))
            
            time_text = self.small_font.render(f"Time: {max(0, self.wave_time):.1f}s", True, WHITE)
            self.screen.blit(time_text, (10, 130))
            
            enemies_text = self.small_font.render(f"Enemies: {len(self.enemies)}", True, WHITE)
            self.screen.blit(enemies_text, (SCREEN_WIDTH - 200, 10))
        
        elif self.state == GameState.WAVE_COMPLETE:
            text = self.font.render(f"Wave {self.wave} Complete!", True, GREEN)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2 - 50))
            
            score_text = self.font.render(f"Score: {self.score}", True, WHITE)
            self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2))
            
            next_text = self.small_font.render("Press SPACE to continue...", True, YELLOW)
            self.screen.blit(next_text, (SCREEN_WIDTH // 2 - next_text.get_width() // 2, SCREEN_HEIGHT // 2 + 50))
        
        elif self.state == GameState.GAME_OVER:
            text = self.font.render("GAME OVER", True, RED)
            self.screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
            
            score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
            self.screen.blit(score_text, (SCREEN_WIDTH // 2 - score_text.get_width() // 2, SCREEN_HEIGHT // 2 - 20))
            
            wave_text = self.font.render(f"Waves Survived: {self.wave}", True, WHITE)
            self.screen.blit(wave_text, (SCREEN_WIDTH // 2 - wave_text.get_width() // 2, SCREEN_HEIGHT // 2 + 20))
            
            restart_text = self.small_font.render("Press SPACE to restart or ESC to quit", True, YELLOW)
            self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - restart_text.get_width() // 2, SCREEN_HEIGHT // 2 + 80))
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(FPS) / 1000.0
            running = self.handle_input()
            
            # Handle state transitions
            if self.state == GameState.WAVE_COMPLETE:
                if pygame.key.get_pressed()[pygame.K_SPACE]:
                    self.wave += 1
                    self.player.max_health += 10
                    self.player.health = self.player.max_health
                    self.enemies = []
                    self.wave_time = WAVE_DURATION
                    self.state = GameState.PLAYING
            
            elif self.state == GameState.GAME_OVER:
                if pygame.key.get_pressed()[pygame.K_SPACE]:
                    self.reset_game()
            
            else:
                keys = {
                    'up': pygame.key.get_pressed()[pygame.K_w] or pygame.key.get_pressed()[pygame.K_UP],
                    'down': pygame.key.get_pressed()[pygame.K_s] or pygame.key.get_pressed()[pygame.K_DOWN],
                    'left': pygame.key.get_pressed()[pygame.K_a] or pygame.key.get_pressed()[pygame.K_LEFT],
                    'right': pygame.key.get_pressed()[pygame.K_d] or pygame.key.get_pressed()[pygame.K_RIGHT],
                }
                self.update(dt, keys)
            
            self.draw()
        
        pygame.quit()

if __name__ == "__main__":
    game = Game()
    game.run()
