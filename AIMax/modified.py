import pygame
import math
import random
from collections import deque

# Initialize pygame
pygame.init()

# Game settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shooting Game with Enemy Prediction")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)

# Player settings
player_size = 20
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_speed = 5

# Bullet settings
bullet_speed = 10
bullet_radius = 5
bullets = []
bullet_cooldown = 300  # ms
last_shot = 0

# Enemy settings
enemies = []
enemy_spawn_time = 2000  # ms
last_enemy_spawn = 0
enemy_radius = 15

# Prediction settings
player_positions = deque(maxlen=20)  # Stores player positions for prediction
PREDICTOR_COOLDOWN = 3000  # ms between smart enemy spawns
last_predictor_spawn = 0

class Bullet:
    def __init__(self, x, y, target_x, target_y):
        self.x = x
        self.y = y
        self.radius = bullet_radius
        angle = math.atan2(target_y - y, target_x - x)
        self.dx = math.cos(angle) * bullet_speed
        self.dy = math.sin(angle) * bullet_speed
    
    def update(self):
        self.x += self.dx
        self.y += self.dy
    
    def draw(self):
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.radius)

class SmartEnemy:
    def __init__(self):
        self.radius = enemy_radius
        self.color = (255, 100, 100)  # Reddish color
        self.speed = 2.0
        self.x = random.choice([0, WIDTH])
        self.y = random.choice([0, HEIGHT])
        self.last_prediction = 0
        self.prediction_cooldown = 500  # ms
        self.target_x = player_x
        self.target_y = player_y
    
    def predict_position(self):
        if len(player_positions) < 2:
            return player_x, player_y
        
        # Simple linear prediction based on recent movement
        x1, y1 = player_positions[-1]  # Most recent position
        x2, y2 = player_positions[-2]  # Previous position
        
        dx = x1 - x2
        dy = y1 - y2
        
        # Predict where player will be in 0.5 seconds
        predicted_x = x1 + dx * 5
        predicted_y = y1 + dy * 5
        
        # Keep prediction within screen bounds
        return max(self.radius, min(WIDTH-self.radius, predicted_x)), max(self.radius, min(HEIGHT-self.radius, predicted_y))
    
    def update(self):
        current_time = pygame.time.get_ticks()
        
        # Update prediction periodically
        if current_time - self.last_prediction > self.prediction_cooldown:
            self.target_x, self.target_y = self.predict_position()
            self.last_prediction = current_time
        
        # Move toward predicted position
        dx = self.target_x - self.x
        dy = self.target_y - self.y
        distance = math.hypot(dx, dy)
        
        if distance > 0:
            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed
    
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

# Main game loop
running = True
clock = pygame.time.Clock()

while running:
    current_time = pygame.time.get_ticks()
    
    # Store player position for prediction
    player_positions.append((player_x, player_y))
    
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    
    # Player movement
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x = max(player_size, player_x - player_speed)
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x = min(WIDTH - player_size, player_x + player_speed)
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_y = max(player_size, player_y - player_speed)
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_y = min(HEIGHT - player_size, player_y + player_speed)
    
    # Shooting
    if keys[pygame.K_SPACE] and current_time - last_shot > bullet_cooldown:
        target_x, target_y = pygame.mouse.get_pos()
        bullets.append(Bullet(player_x, player_y, target_x, target_y))
        last_shot = current_time
    
    # Enemy spawning
    if current_time - last_enemy_spawn > enemy_spawn_time:
        if random.random() < 0.3 and current_time - last_predictor_spawn > PREDICTOR_COOLDOWN:
            enemies.append(SmartEnemy())
            last_predictor_spawn = current_time
        last_enemy_spawn = current_time
    
    # Update game objects
    for bullet in bullets[:]:
        bullet.update()
        if (bullet.x < -bullet.radius or bullet.x > WIDTH + bullet.radius or 
            bullet.y < -bullet.radius or bullet.y > HEIGHT + bullet.radius):
            bullets.remove(bullet)
    
    for enemy in enemies[:]:
        enemy.update()
        if math.hypot(player_x - enemy.x, player_y - enemy.y) < player_size + enemy.radius:
            running = False
    
    # Drawing
    screen.fill(BLACK)
    
    # Draw player
    pygame.draw.circle(screen, BLUE, (player_x, player_y), player_size)
    
    # Draw bullets
    for bullet in bullets:
        bullet.draw()
    
    # Draw enemies
    for enemy in enemies:
        enemy.draw()
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()