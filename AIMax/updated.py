import pygame
import math
import random
import sys
from sklearn.neighbors import KNeighborsClassifier
import numpy as np

# Initialize Pygame
pygame.init()

# Game Window
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Shooting Game with ML Aim Assist")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Player
player_size = 20
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_speed = 5

# Bullets
bullet_speed = 10
bullet_radius = 5
bullets = []
bullet_cooldown = 300
last_shot = 0

# Enemies
enemies = []
enemy_spawn_time = 2000
last_enemy_spawn = 0
enemy_radius = 15

# Aim Assist
aim_assist = True
aim_assist_strength = 0.2

# ML Setup
X_train = []
y_train = []
knn_model = KNeighborsClassifier(n_neighbors=1)

def train_knn_model():
    global knn_model
    if X_train and y_train:
        knn_model.fit(X_train, y_train)

# Font & Button
font = pygame.font.SysFont('Arial', 24)
button_width, button_height = 120, 40
button_x, button_y = WIDTH - button_width - 20, 20

# Classes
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

class Enemy:
    def __init__(self):
        self.radius = enemy_radius
        side = random.choice(['top', 'bottom', 'left', 'right'])
        if side == 'top':
            self.x = random.randint(0, WIDTH)
            self.y = -self.radius
        elif side == 'bottom':
            self.x = random.randint(0, WIDTH)
            self.y = HEIGHT + self.radius
        elif side == 'left':
            self.x = -self.radius
            self.y = random.randint(0, HEIGHT)
        else:
            self.x = WIDTH + self.radius
            self.y = random.randint(0, HEIGHT)
        self.speed = random.uniform(1.5, 2.5)
        self.color = random.randint(50, 255), random.randint(50, 255), random.randint(50, 255)
    
    def update(self):
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.x += dx / dist * self.speed
            self.y += dy / dist * self.speed
    
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

# UI Elements
def draw_button():
    button_color = GREEN if aim_assist else RED
    pygame.draw.rect(screen, button_color, (button_x, button_y, button_width, button_height))
    pygame.draw.rect(screen, BLACK, (button_x, button_y, button_width, button_height), 2)
    text = font.render("Aim Assist: ON" if aim_assist else "Aim Assist: OFF", True, BLACK)
    text_rect = text.get_rect(center=(button_x + button_width//2, button_y + button_height//2))
    screen.blit(text, text_rect)

# Enemy AI Functions
def find_closest_enemy():
    closest_enemy = None
    min_dist = float('inf')
    for enemy in enemies:
        dist = math.hypot(player_x - enemy.x, player_y - enemy.y)
        if dist < min_dist:
            min_dist = dist
            closest_enemy = enemy
    return closest_enemy

def predict_best_enemy(player_x, player_y, enemies):
    if not enemies or not X_train:
        return find_closest_enemy()
    enemy_features = []
    for enemy in enemies:
        dx = enemy.x - player_x
        dy = enemy.y - player_y
        enemy_features.append([dx, dy])
    best_index = np.argmin([math.hypot(dx, dy) for dx, dy in enemy_features])
    return enemies[best_index]

# Shooting Logic
def shoot(target_x, target_y):
    global last_shot
    current_time = pygame.time.get_ticks()
    if current_time - last_shot > bullet_cooldown:
        if aim_assist:
            best_enemy = predict_best_enemy(player_x, player_y, enemies)
            if best_enemy:
                target_x = best_enemy.x
                target_y = best_enemy.y
                dx = best_enemy.x - player_x
                dy = best_enemy.y - player_y
                X_train.append([dx, dy])
                y_train.append(0)  # Single class: enemies
                train_knn_model()
        bullets.append(Bullet(player_x, player_y, target_x, target_y))
        last_shot = current_time

# Collision Detection
def check_collisions():
    global running
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            if math.hypot(bullet.x - enemy.x, bullet.y - enemy.y) < enemy.radius + bullet.radius:
                if bullet in bullets:
                    bullets.remove(bullet)
                if enemy in enemies:
                    enemies.remove(enemy)
                break
    for enemy in enemies:
        if math.hypot(player_x - enemy.x, player_y - enemy.y) < player_size + enemy.radius:
            running = False

# Main Game Loop
running = True
clock = pygame.time.Clock()

while running:
    current_time = pygame.time.get_ticks()
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if button_x <= mouse_x <= button_x + button_width and button_y <= mouse_y <= button_y + button_height:
                aim_assist = not aim_assist
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
    
    # Shooting
    if pygame.mouse.get_pressed()[0] or pygame.key.get_pressed()[pygame.K_SPACE]:
        target_x, target_y = pygame.mouse.get_pos()
        shoot(target_x, target_y)

    # Movement
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x = max(player_size, player_x - player_speed)
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x = min(WIDTH - player_size, player_x + player_speed)
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_y = max(player_size, player_y - player_speed)
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_y = min(HEIGHT - player_size, player_y + player_speed)

    # Enemy Spawning
    if current_time - last_enemy_spawn > enemy_spawn_time:
        enemies.append(Enemy())
        last_enemy_spawn = current_time

    # Update bullets
    for bullet in bullets[:]:
        bullet.update()
        if (bullet.x < -bullet.radius or bullet.x > WIDTH + bullet.radius or 
            bullet.y < -bullet.radius or bullet.y > HEIGHT + bullet.radius):
            bullets.remove(bullet)

    # Update enemies
    for enemy in enemies:
        enemy.update()

    # Collision
    check_collisions()

    # Draw
    screen.fill(BLACK)
    pygame.draw.circle(screen, BLUE, (player_x, player_y), player_size)
    for bullet in bullets:
        bullet.draw()
    for enemy in enemies:
        enemy.draw()
    draw_button()

    # FPS
    fps_text = font.render(f"FPS: {int(clock.get_fps())}", True, WHITE)
    screen.blit(fps_text, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()
