import pygame
import random
import sys
import math
from array import array

pygame.mixer.pre_init(22050, -16, 1, 512)
pygame.init()

# Screen settings
WIDTH = 1000
HEIGHT = 1000
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Temple Run - Python")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
GREEN = (20, 100, 40)
BROWN = (110, 65, 30)
YELLOW = (255, 215, 0)
RED = (220, 30, 30)
BLACK = (20, 20, 20)

font = pygame.font.SysFont("Arial", 30)

def create_background_music():
    sample_rate = 22050
    note_length = sample_rate // 5
    melody = [523, 659, 784, 659, 587, 698, 880, 698,
              523, 659, 784, 1047, 880, 784, 659, 523]
    samples = array("h")

    for frequency in melody:
        for sample_index in range(note_length):
            time = sample_index / sample_rate
            fade = min(1, sample_index / 220, (note_length - sample_index) / 660)
            tone = math.sin(2 * math.pi * frequency * time)
            bass = math.sin(2 * math.pi * (frequency / 2) * time)
            samples.append(int(8000 * fade * (0.7 * tone + 0.3 * bass)))

    music = pygame.mixer.Sound(buffer=samples.tobytes())
    music.set_volume(0.25)
    return music

music_channel = None
if pygame.mixer.get_init():
    music_channel = create_background_music().play(loops=-1)
else:
    print("Audio is unavailable; the game will run without music.")
music_enabled = music_channel is not None

# Player
player = pygame.Rect(280, 550, 40, 60)
player_speed = 7
jump = False
jump_height = 0

# Obstacles and coins
obstacles = []
coins = []

score = 0
game_over = False
spawn_timer = 0

def draw_text(text, x, y, color=WHITE):
    img = font.render(text, True, color)
    screen.blit(img, (x, y))

def draw_car(rect):
    # Draw the car from above.
    pygame.draw.rect(screen, BLACK, (rect.x - 3, rect.y + 7, 8, 14))
    pygame.draw.rect(screen, BLACK, (rect.right - 5, rect.y + 7, 8, 14))
    pygame.draw.rect(screen, BLACK, (rect.x - 3, rect.bottom - 21, 8, 14))
    pygame.draw.rect(screen, BLACK, (rect.right - 5, rect.bottom - 21, 8, 14))
    pygame.draw.rect(screen, RED, rect)
    pygame.draw.rect(screen, WHITE, (rect.x + 8, rect.y + 7, rect.width - 16, 11))
    pygame.draw.rect(screen, WHITE, (rect.x + 8, rect.y + 27, rect.width - 16, 10))
    pygame.draw.rect(screen, YELLOW, (rect.x + 5, rect.y + 2, 8, 4))
    pygame.draw.rect(screen, YELLOW, (rect.right - 13, rect.y + 2, 8, 4))

def reset_game():
    global player, obstacles, coins, score
    global game_over, jump, jump_height

    player.x = 280
    obstacles.clear()
    coins.clear()
    score = 0
    game_over = False
    jump = False
    jump_height = 0

# Game loop
while True:

    clock.tick(60)
    screen.fill(GREEN)

    # Draw road
    pygame.draw.rect(screen, BROWN, (150, 0, 300, HEIGHT))

    # Road lines
    for y in range(0, HEIGHT, 100):
        pygame.draw.line(
            screen, WHITE, (250, y), (250, y+50), 4
        )
        pygame.draw.line(
            screen, WHITE, (350, y), (350, y+50), 4
        )

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:

            if not game_over:
                if event.key == pygame.K_m and music_channel:
                    music_enabled = not music_enabled
                    if music_enabled:
                        music_channel.unpause()
                    else:
                        music_channel.pause()

                if event.key == pygame.K_LEFT:
                    player.x = max(160, player.x - 100)

                if event.key == pygame.K_RIGHT:
                    player.x = min(400, player.x + 100)

                if event.key == pygame.K_UP and not jump:
                    jump = True
                    jump_height = 100

            else:
                if event.key == pygame.K_r:
                    reset_game()

    if not game_over:

        # Jump effect
        if jump:
            jump_height -= 5
            if jump_height <= 0:
                jump = False
                jump_height = 0

        # Spawn obstacles and coins
        spawn_timer += 1

        if spawn_timer > 50:
            spawn_timer = 0

            if random.random() < 0.6:
                obstacles.append(
                    pygame.Rect(
                        random.choice([180, 280, 380]),
                        -60, 45, 45
                    )
                )
            else:
                coins.append(
                    pygame.Rect(
                        random.choice([180, 280, 380]),
                        -30, 25, 25
                    )
                )

        # Move obstacles
        for obstacle in obstacles:
            obstacle.y += 6

            if obstacle.colliderect(player) and jump_height < 40:
                game_over = True

            draw_car(obstacle)

        # Move coins
        for coin in coins[:]:
            coin.y += 6

            if coin.colliderect(player):
                coins.remove(coin)
                score += 10
                continue

            pygame.draw.circle(
                screen, YELLOW, coin.center, 13
            )

        # Remove objects outside screen
        obstacles = [
            obj for obj in obstacles if obj.y < HEIGHT
        ]

        coins = [
            obj for obj in coins if obj.y < HEIGHT
        ]

        score += 1

        # Draw player
        player_draw = player.copy()
        player_draw.y -= jump_height

        pygame.draw.rect(screen, (30, 100, 255), player_draw)

        draw_text("Score: " + str(score), 15, 15)

    else:
        draw_text("GAME OVER!", 210, 280, RED)
        draw_text("Score: " + str(score), 230, 330)
        draw_text("Press R to Restart", 175, 390)

    pygame.display.update()