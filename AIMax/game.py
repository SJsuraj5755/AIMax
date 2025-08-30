import pygame
import random
import math
import sys

pygame.init()

# Screen setup
WIDTH, HEIGHT = 960, 540
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AIMax: Auto-Aim 2D Shooting Game")

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BUTTON_COLOR = (100, 100, 255)
BUTTON_HOVER_COLOR = (150, 150, 255)

clock = pygame.time.Clock()

# Player (ship)
player = pygame.Rect(WIDTH // 2, HEIGHT // 2, 40, 40)
player_speed = 5

# Bullets
bullets = []
bullet_speed = 7

# Enemies
enemies = []
enemy_spawn_delay = 60
spawn_timer = 0

# AIMax toggle
auto_aim = False

# Button to toggle auto-aim
button_rect = pygame.Rect(20, 20, 150, 50)

def spawn_enemy():
    x = random.randint(50, WIDTH - 50)
    y = random.randint(50, HEIGHT // 2)
    enemies.append(pygame.Rect(x, y, 30, 30))

def get_nearest_enemy():
    if not enemies:
        return None
    nearest = min(enemies, key=lambda e: math.hypot(e.centerx - player.centerx, e.centery - player.centery))
    return nearest

def shoot_towards(target):
    dx = target.centerx - player.centerx
    dy = target.centery - player.centery
    distance = math.hypot(dx, dy)
    if distance == 0:
        return
    direction = (dx / distance, dy / distance)
    bullets.append({
        'rect': pygame.Rect(player.centerx, player.centery, 8, 8),
        'dir': direction
    })

def toggle_auto_aim():
    global auto_aim
    auto_aim = not auto_aim

# Game loop
while True:
    screen.fill(BLACK)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left mouse button
                if auto_aim and enemies:
                    target = get_nearest_enemy()
                    if target:
                        shoot_towards(target)
                else:
                    bullets.append({
                        'rect': pygame.Rect(player.centerx, player.centery, 8, 8),
                        'dir': (0, -1)
                    })

        if event.type == pygame.MOUSEBUTTONDOWN:
            if button_rect.collidepoint(event.pos):
                toggle_auto_aim()

    # Player movement
    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        player.x -= player_speed
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        player.x += player_speed
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        player.y -= player_speed
    if keys[pygame.K_DOWN] or keys[pygame.K_s]:
        player.y += player_speed

    # Spawn enemies
    spawn_timer += 1
    if spawn_timer > enemy_spawn_delay:
        spawn_enemy()
        spawn_timer = 0

    # AIMax logic
    if auto_aim and enemies:
        target = get_nearest_enemy()
        if target:
            shoot_towards(target)

    # Move bullets
    for bullet in bullets[:]:
        bullet['rect'].x += bullet['dir'][0] * bullet_speed
        bullet['rect'].y += bullet['dir'][1] * bullet_speed

        # Remove bullets off-screen
        if bullet['rect'].x < 0 or bullet['rect'].x > WIDTH or bullet['rect'].y < 0 or bullet['rect'].y > HEIGHT:
            bullets.remove(bullet)

    # Bullet-enemy collision
    for bullet in bullets[:]:
        for enemy in enemies[:]:
            if bullet['rect'].colliderect(enemy):
                bullets.remove(bullet)
                enemies.remove(enemy)
                break

    # Draw player
    pygame.draw.rect(screen, WHITE, player)

    # Draw enemies
    for enemy in enemies:
        pygame.draw.rect(screen, RED, enemy)

    # Draw bullets
    for bullet in bullets:
        pygame.draw.rect(screen, GREEN, bullet['rect'])

    # Draw Toggle Button
    mouse_pos = pygame.mouse.get_pos()
    if button_rect.collidepoint(mouse_pos):
        pygame.draw.rect(screen, BUTTON_HOVER_COLOR, button_rect)
    else:
        pygame.draw.rect(screen, BUTTON_COLOR, button_rect)

    font = pygame.font.Font(None, 36)
    text = font.render(f"AIMax: {'ON' if auto_aim else 'OFF'}", True, BLACK)
    screen.blit(text, (button_rect.x + 20, button_rect.y + 10))

    pygame.display.flip()
    clock.tick(60)
