import pygame
import math
import random

# Initialize Pygame
pygame.init()

# Game window settings
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Shooting Game with Aim Assist")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)

# Player settings
player_size = 30
player_x = WIDTH // 2
player_y = HEIGHT // 2
player_speed = 5

# Bullet settings
bullet_speed = 10
bullets = []

# Enemy settings
enemies = []
enemy_spawn_time = 2000  # milliseconds
last_enemy_spawn = pygame.time.get_ticks()

# Aim assist settings
aim_assist = True
aim_assist_strength = 0.1  # Adjust this value for stronger/weaker aim assist

# Button settings
button_width = 100
button_height = 40
button_x = WIDTH - button_width - 20
button_y = 20

class Bullet:
    def __init__(self, x, y, target_x, target_y):
        self.x = x
        self.y = y
        angle = math.atan2(target_y - y, target_x - x)
        self.dx = math.cos(angle) * bullet_speed
        self.dy = math.sin(angle) * bullet_speed

    def update(self):
        self.x += self.dx
        self.y += self.dy

    def draw(self):
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), 4)

class Enemy:
    def __init__(self):
        self.size = 20
        side = random.choice(['left', 'right', 'top', 'bottom'])
        if side == 'left':
            self.x = -self.size
            self.y = random.randint(0, HEIGHT)
        elif side == 'right':
            self.x = WIDTH + self.size
            self.y = random.randint(0, HEIGHT)
        elif side == 'top':
            self.x = random.randint(0, WIDTH)
            self.y = -self.size
        else:
            self.x = random.randint(0, WIDTH)
            self.y = HEIGHT + self.size
        self.speed = 2
        self.color = (random.randint(50, 255), (random.randint(50, 255)), (random.randint(50, 255))

    def update(self):
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.hypot(dx, dy)
        if distance != 0:
            self.x += dx / distance * self.speed
            self.y += dy / distance * self.speed

    def draw(self):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)

def draw_button():
    button_color = GREEN if aim_assist else RED
    pygame.draw.rect(screen, button_color, (button_x, button_y, button_width, button_height))
    font = pygame.font.Font(None, 24)
    text = font.render("Aim Assist", True, WHITE)
    text_rect = text.get_rect(center=(button_x + button_width//2, button_y + button_height//2))
    screen.blit(text, text_rect)

def find_closest_enemy():
    closest_enemy = None
    min_distance = float('inf')
    for enemy in enemies:
        distance = math.hypot(player_x - enemy.x, player_y - enemy.y)
        if distance < min_distance:
            min_distance = distance
            closest_enemy = enemy
    return closest_enemy

# Game loop
running = True
clock = pygame.time.Clock()

while running:
    screen.fill(BLACK)
    
    current_time = pygame.time.get_ticks()
    
    # Spawn enemies
    if current_time - last_enemy_spawn > enemy_spawn_time:
        enemies.append(Enemy())
        last_enemy_spawn = current_time
    
    # Handle events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if button_x <= mouse_x <= button_x + button_width and button_y <= mouse_y <= button_y + button_height:
                aim_assist = not aim_assist
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                target_x, target_y = pygame.mouse.get_pos()
                if aim_assist:
                    closest_enemy = find_closest_enemy()
                    if closest_enemy:
                        # Adjust target towards closest enemy
                        target_x += (closest_enemy.x - target_x) * aim_assist_strength
                        target_y += (closest_enemy.y - target_y) * aim_assist_strength
                bullets.append(Bullet(player_x, player_y, target_x, target_y))

    # Player movement
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:
        player_x = max(player_x - player_speed, player_size)
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
        player_x = min(player_x + player_speed, WIDTH - player_size)
    if keys[pygame.K_w] or keys[pygame.K_UP]:
        player_y = max(player_y - player_speed, player_size)
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:
        player_y = min(player_y + player_speed, HEIGHT - player_size)

    # Update game objects
    for bullet in bullets[:]:
        bullet.update()
        if bullet.x < 0 or bullet.x > WIDTH or bullet.y < 0 or bullet.y > HEIGHT:
            bullets.remove(bullet)
    
    for enemy in enemies[:]:
        enemy.update()
        # Check collision with player
        if math.hypot(player_x - enemy.x, player_y - enemy.y) < player_size + enemy.size:
            running = False
        # Check collision with bullets
        for bullet in bullets[:]:
            if math.hypot(bullet.x - enemy.x, bullet.y - enemy.y) < enemy.size:
                enemies.remove(enemy)
                bullets.remove(bullet)
                break

    # Draw everything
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
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()