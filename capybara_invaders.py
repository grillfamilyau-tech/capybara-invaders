#!/usr/bin/env python3
"""
Capybara Invaders - A Space Invaders-style game where a capybara shoots at enemy ships
"""

import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 50, 15)


class Capybara(pygame.sprite.Sprite):
    """The player-controlled capybara"""
    
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 30))
        self.draw_capybara()
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 7
        self.shoot_cooldown = 0
        
    def draw_capybara(self):
        """Draw a simple capybara shape"""
        self.image.fill(BLACK)
        # Body (brown rectangle)
        pygame.draw.ellipse(self.image, BROWN, (5, 8, 30, 15))
        # Head
        pygame.draw.circle(self.image, BROWN, (28, 10), 6)
        # Eyes
        pygame.draw.circle(self.image, WHITE, (30, 8), 2)
        pygame.draw.circle(self.image, BLACK, (30, 8), 1)
        # Snout
        pygame.draw.circle(self.image, BROWN, (34, 10), 2)
        
    def update(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
        if keys[pygame.K_a] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_d] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed
            
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
            
    def shoot(self):
        if self.shoot_cooldown <= 0:
            bullet = Bullet(self.rect.centerx, self.rect.top)
            self.shoot_cooldown = 5
            return bullet
        return None


class Bullet(pygame.sprite.Sprite):
    """Bullets shot by the capybara"""
    
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((4, 10))
        self.image.fill(YELLOW)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = -10
        
    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0:
            self.kill()


class EnemyShip(pygame.sprite.Sprite):
    """Enemy ships that descend from the top"""
    
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((35, 25))
        self.draw_ship()
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 2
        self.direction = random.choice([-1, 1])
        self.shoot_counter = 0
        
    def draw_ship(self):
        """Draw a simple spaceship"""
        self.image.fill(BLACK)
        # Main body
        points = [(17, 0), (0, 15), (7, 25), (27, 25), (34, 15)]
        pygame.draw.polygon(self.image, RED, points)
        # Window
        pygame.draw.circle(self.image, BLUE, (17, 10), 3)
        
    def update(self):
        self.rect.x += self.speed * self.direction
        self.rect.y += 1
        
        # Bounce off walls
        if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
            self.direction *= -1
            
        # Remove if off screen
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
            
    def shoot(self):
        """Enemy ships occasionally shoot"""
        if random.random() < 0.008:  # 0.8% chance per frame
            return EnemyBullet(self.rect.centerx, self.rect.bottom)
        return None


class EnemyBullet(pygame.sprite.Sprite):
    """Bullets shot by enemy ships"""
    
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((4, 8))
        self.image.fill(RED)
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = 3
        
    def update(self):
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Explosion(pygame.sprite.Sprite):
    """Simple explosion animation"""
    
    def __init__(self, x, y):
        super().__init__()
        self.x = x
        self.y = y
        self.lifetime = 10
        self.age = 0
        self.image = pygame.Surface((1, 1))
        self.rect = self.image.get_rect(center=(x, y))
        
    def update(self):
        self.age += 1
        size = int(20 * (self.age / self.lifetime))
        self.image = pygame.Surface((size * 2, size * 2))
        self.image.fill(BLACK)
        pygame.draw.circle(self.image, YELLOW, (size, size), size)
        self.rect = self.image.get_rect(center=(self.x, self.y))
        
        if self.age >= self.lifetime:
            self.kill()


class Game:
    """Main game class"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Capybara Invaders")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        
        self.reset_game()
        
    def reset_game(self):
        """Reset game state"""
        self.capybara = Capybara(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50)
        self.player_group = pygame.sprite.Group(self.capybara)
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.explosions = pygame.sprite.Group()
        
        self.score = 0
        self.health = 5
        self.level = 1
        self.wave_counter = 0
        self.enemy_spawn_rate = 0.03
        self.game_state = "playing"  # "menu", "playing", "game_over"
        self.spawn_timer = 0
        
    def handle_events(self):
        """Handle user input and window events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if self.game_state == "game_over" and event.key == pygame.K_SPACE:
                    self.reset_game()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    if self.game_state == "playing":
                        bullet = self.capybara.shoot()
                        if bullet:
                            self.bullets.add(bullet)
        return True
    
    def update(self):
        """Update game state"""
        keys = pygame.key.get_pressed()
        
        if self.game_state == "playing":
            # Update capybara
            self.capybara.update(keys)
            
            # Handle shooting
            if keys[pygame.K_SPACE]:
                bullet = self.capybara.shoot()
                if bullet:
                    self.bullets.add(bullet)
            
            # Spawn enemies
            self.spawn_timer += 1
            if self.spawn_timer > int(1 / (self.enemy_spawn_rate + self.level * 0.01)):
                x = random.randint(40, SCREEN_WIDTH - 40)
                enemy = EnemyShip(x, -30)
                self.enemies.add(enemy)
                self.spawn_timer = 0
            
            # Update sprites
            self.bullets.update()
            self.enemies.update()
            self.enemy_bullets.update()
            self.explosions.update()
            
            # Enemy shooting
            for enemy in self.enemies:
                bullet = enemy.shoot()
                if bullet:
                    self.enemy_bullets.add(bullet)
            
            # Collision: bullets hitting enemies
            for bullet in self.bullets:
                hit_enemies = pygame.sprite.spritecollide(bullet, self.enemies, False)
                for enemy in hit_enemies:
                    bullet.kill()
                    enemy.kill()
                    explosion = Explosion(enemy.rect.centerx, enemy.rect.centery)
                    self.explosions.add(explosion)
                    self.score += 10
                    self.wave_counter += 1
                    
                    # Level up every 10 enemies
                    if self.wave_counter >= 10:
                        self.wave_counter = 0
                        self.level += 1
            
            # Collision: enemy bullets hitting capybara
            if pygame.sprite.spritecollide(self.capybara, self.enemy_bullets, True):
                self.health -= 1
                explosion = Explosion(self.capybara.rect.centerx, self.capybara.rect.centery)
                self.explosions.add(explosion)
                
                if self.health <= 0:
                    self.game_state = "game_over"
            
            # Collision: capybara hitting enemy ship
            if pygame.sprite.spritecollide(self.capybara, self.enemies, True):
                self.health -= 1
                explosion = Explosion(self.capybara.rect.centerx, self.capybara.rect.centery)
                self.explosions.add(explosion)
                
                if self.health <= 0:
                    self.game_state = "game_over"
    
    def draw(self):
        """Draw all game elements"""
        self.screen.fill(BLACK)
        
        if self.game_state == "playing":
            # Draw sprites
            self.player_group.draw(self.screen)
            self.bullets.draw(self.screen)
            self.enemies.draw(self.screen)
            self.enemy_bullets.draw(self.screen)
            self.explosions.draw(self.screen)
            
            # Draw UI
            score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
            self.screen.blit(score_text, (10, 10))
            
            level_text = self.font_small.render(f"Level: {self.level}", True, WHITE)
            self.screen.blit(level_text, (SCREEN_WIDTH - 200, 10))
            
            health_text = self.font_small.render(f"Health: {self.health}", True, GREEN if self.health > 1 else RED)
            self.screen.blit(health_text, (10, 50))
            
        elif self.game_state == "game_over":
            # Game over screen
            game_over_text = self.font_large.render("GAME OVER", True, RED)
            game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
            self.screen.blit(game_over_text, game_over_rect)
            
            final_score_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
            final_score_rect = final_score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(final_score_text, final_score_rect)
            
            final_level_text = self.font_medium.render(f"Final Level: {self.level}", True, WHITE)
            final_level_rect = final_level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
            self.screen.blit(final_level_text, final_level_rect)
            
            restart_text = self.font_small.render("Press SPACE to restart", True, YELLOW)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 150))
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
