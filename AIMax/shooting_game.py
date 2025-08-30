import pygame
import math
import random
import sys

# Initialize Pygame
pygame.init()

# Game window settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Shooting Game with Aim Assist")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
GRAY = (100, 100, 100)

# Player settings
player_size = 20
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_speed = 5

# Bullet settings
bullet_speed = 10
bullet_radius = 5
bullets = []
bullet_cooldown = 300  # milliseconds
last_shot = 0

# Enemy settings
enemies = []
enemy_spawn_time = 2000  # milliseconds
last_enemy_spawn = 0
enemy_radius = 15

# Aim assist settings
aim_assist = True
aim_assist_strength = 0.2  # Strength of aim assist (0 to 1)

# UI settings
font = pygame.font.SysFont('Arial', 24)
button_width, button_height = 120, 40
button_x, button_y = WIDTH - button_width - 20, 20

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
        # Spawn from edges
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
        else:  # right
            self.x = WIDTH + self.radius
            self.y = random.randint(0, HEIGHT)
        
        self.speed = random.uniform(1.5, 2.5)
        self.color = random.randint(50, 255), random.randint(50, 255), random.randint(50, 255)
    
    def update(self):
        # Move toward player
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)
        if dist != 0:
            self.x += dx / dist * self.speed
            self.y += dy / dist * self.speed
    
    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)

def draw_button():
    button_color = GREEN if aim_assist else RED
    pygame.draw.rect(screen, button_color, (button_x, button_y, button_width, button_height))
    pygame.draw.rect(screen, BLACK, (button_x, button_y, button_width, button_height), 2)
    
    text = font.render("Aim Assist: ON" if aim_assist else "Aim Assist: OFF", True, BLACK)
    text_rect = text.get_rect(center=(button_x + button_width//2, button_y + button_height//2))
    screen.blit(text, text_rect)

def find_closest_enemy():
    closest_enemy = None
    min_dist = float('inf')
    
    for enemy in enemies:
        dist = math.hypot(player_x - enemy.x, player_y - enemy.y)
        if dist < min_dist:
            min_dist = dist
            closest_enemy = enemy
    return closest_enemy

def shoot(target_x, target_y):
    global last_shot
    current_time = pygame.time.get_ticks()
    
    if current_time - last_shot > bullet_cooldown:
        if aim_assist:
            closest_enemy = find_closest_enemy()
            if closest_enemy:
                # Adjust target towards closest enemy
                target_x += (closest_enemy.x - target_x) * aim_assist_strength
                target_y += (closest_enemy.y - target_y) * aim_assist_strength
        
        bullets.append(Bullet(player_x, player_y, target_x, target_y))
        last_shot = current_time

def check_collisions():
    global running
    
    # Bullet-enemy collisions
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            if math.hypot(bullet.x - enemy.x, bullet.y - enemy.y) < enemy.radius + bullet.radius:
                if bullet in bullets:
                    bullets.remove(bullet)
                if enemy in enemies:
                    enemies.remove(enemy)
                break
    
    # Player-enemy collisions
    for enemy in enemies:
        if math.hypot(player_x - enemy.x, player_y - enemy.y) < player_size + enemy.radius:
            running = False

# Main game loop
running = True
clock = pygame.time.Clock()

while running:
    current_time = pygame.time.get_ticks()
    
    # Event handling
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
    
    # Shooting with mouse click or spacebar
    if pygame.mouse.get_pressed()[0]:  # Left mouse button
        target_x, target_y = pygame.mouse.get_pos()
        shoot(target_x, target_y)
    
    keys = pygame.key.get_pressed()
    if keys[pygame.K_SPACE]:
        target_x, target_y = pygame.mouse.get_pos()
        shoot(target_x, target_y)
    
    # Player movement
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x = max(player_size, player_x - player_speed)
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x = min(WIDTH - player_size, player_x + player_speed)
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_y = max(player_size, player_y - player_speed)
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_y = min(HEIGHT - player_size, player_y + player_speed)
    
    # Spawn enemies
    if current_time - last_enemy_spawn > enemy_spawn_time:
        enemies.append(Enemy())
        last_enemy_spawn = current_time
    
    # Update game objects
    for bullet in bullets[:]:
        bullet.update()
        if (bullet.x < -bullet.radius or bullet.x > WIDTH + bullet.radius or 
            bullet.y < -bullet.radius or bullet.y > HEIGHT + bullet.radius):
            bullets.remove(bullet)
    
    for enemy in enemies:
        enemy.update()
    
    check_collisions()
    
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
    
    # Draw UI
    draw_button()
    
    # Display FPS
    fps_text = font.render(f"FPS: {int(clock.get_fps())}", True, WHITE)
    screen.blit(fps_text, (10, 10))
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()