import pygame
import random
import sys
import os

pygame.init()
pygame.mixer.init()

# ---------------- DISPLAY ----------------
FULLSCREEN = True
SCREEN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
WIDTH, HEIGHT = SCREEN.get_size()
pygame.display.set_caption("Flappy Bird")

CLOCK = pygame.time.Clock()

# ---------------- GAMING FONT ----------------
font_name = pygame.font.match_font("comicsansms") or pygame.font.get_default_font()
FONT_BIG = pygame.font.Font(font_name, 52)
FONT = pygame.font.Font(font_name, 30)

# ---------------- SOUND SAFE LOADER ----------------
def load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except Exception as e:
        print("Sound missing:", path)
        return None

flap_sound = load_sound("sound/flap.mp3")
swoosh_sound = load_sound("sound/swoosh.mp3")
hit_sound = load_sound("sound/hit.mp3")
die_sound = load_sound("sound/die.mp3")

for s in [flap_sound, swoosh_sound, hit_sound, die_sound]:
    if s:
        s.set_volume(0.6)

# ---------------- COLORS ----------------
SKY = (135, 206, 235)
GREEN = (0, 200, 0)
WHITE = (255, 255, 255)
RED = (255, 80, 80)
BLACK = (0, 0, 0)

# ---------------- GAME STATES ----------------
MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
state = MENU

# ---------------- BIRD ----------------
bird_x = WIDTH // 5
bird_y = HEIGHT // 2
bird_radius = 18
gravity = 0.6
velocity = 0
jump = -10

# ---------------- PIPES ----------------
pipe_width = 80
pipe_gap = HEIGHT // 3
pipe_speed = 4
pipes = []

def create_pipe():
    center_y = random.randint(HEIGHT // 4, HEIGHT - HEIGHT // 4)
    top = pygame.Rect(WIDTH, 0, pipe_width, center_y - pipe_gap // 2)
    bottom = pygame.Rect(WIDTH, center_y + pipe_gap // 2, pipe_width, HEIGHT)
    return top, bottom

# ---------------- SCORE ----------------
score = 0
passed = False
FILE = "highscore.txt"

if not os.path.exists(FILE):
    with open(FILE, "w") as f:
        f.write("0")

def load_highscore():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            try:
                return int(f.read())
            except:
                return 0
    else:
        return 0

high_score = load_highscore()

# ---------------- UI ----------------
def button(rect, text):
    pygame.draw.rect(SCREEN, GREEN, rect, border_radius=10)
    label = FONT.render(text, True, WHITE)
    SCREEN.blit(label, label.get_rect(center=rect.center))

def draw_bird(x, y):
    pygame.draw.circle(SCREEN, RED, (x, int(y)), bird_radius)
    pygame.draw.circle(SCREEN, WHITE, (x+6, int(y-6)), 5)
    pygame.draw.polygon(SCREEN, WHITE, [(x-6, y), (x-20, y-8), (x-20, y+8)])

# ---------------- CONTROL DISPLAY ----------------
def draw_controls():
    lines = [
        "SPACE : FLAP   P : PAUSE   F : FULLSCREEN   ESC : QUIT"
    ]
    y = HEIGHT - 200
    for line in lines:
        txt = FONT.render(line, True, WHITE)
        SCREEN.blit(txt, (WIDTH//2 - txt.get_width()//2, y))
        y += 28

# ---------------- RESET ----------------
def reset():
    global bird_y, velocity, pipes, score, passed
    bird_y = HEIGHT // 2
    velocity = 0
    pipes.clear()
    pipes.extend(create_pipe())
    score = 0
    passed = False

# ---------------- TOGGLE FULLSCREEN (F) ----------------
def toggle_screen():
    global SCREEN, WIDTH, HEIGHT, bird_x, bird_y, pipe_gap, FULLSCREEN
    FULLSCREEN = not FULLSCREEN
    if FULLSCREEN:
        SCREEN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        SCREEN = pygame.display.set_mode((1000, 700))

    WIDTH, HEIGHT = SCREEN.get_size()
    bird_x = WIDTH // 5
    bird_y = HEIGHT // 2
    pipe_gap = HEIGHT // 3
    reset()

# ---------------- MAIN LOOP ----------------
running = True
while running:
    CLOCK.tick(60)
    SCREEN.fill(SKY)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            if event.key == pygame.K_f:
                toggle_screen()

            if state == PLAYING and event.key == pygame.K_SPACE:
                velocity = jump
                if flap_sound:
                    flap_sound.play()

            if event.key == pygame.K_p:
                state = PAUSED if state == PLAYING else PLAYING

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = pygame.mouse.get_pos()
            if state == MENU and start_btn.collidepoint(mx, my):
                reset()
                state = PLAYING
            if state == PAUSED and resume_btn.collidepoint(mx, my):
                state = PLAYING

    # ---------------- MENU ----------------
    if state == MENU:
        high_score = load_highscore()  # <-- refresh high score each time menu appears
        title = FONT_BIG.render("FLAPPY BIRD", True, WHITE)
        SCREEN.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//4))

        start_btn = pygame.Rect(WIDTH//2 - 140, HEIGHT//2, 280, 65)
        button(start_btn, "START GAME")

        hs = FONT.render(f"HIGH SCORE: {high_score}", True, WHITE)
        SCREEN.blit(hs, (WIDTH//2 - hs.get_width()//2, HEIGHT//2 + 90))

        draw_controls()

    # ---------------- PLAYING ----------------
    elif state == PLAYING:
        # Physics
        velocity += gravity
        bird_y += velocity
        bird_rect = pygame.Rect(bird_x-18, bird_y-18, 36, 36)

        # Pipe collisions
        for pipe in pipes:
            pipe.x -= pipe_speed
            if bird_rect.colliderect(pipe):
                if hit_sound: hit_sound.play()
                if die_sound: die_sound.play()
                high_score = max(high_score, score)
                with open(FILE, "w") as f:
                    f.write(str(high_score))
                state = MENU

        # Remove pipes off-screen
        if pipes[0].x < -pipe_width:
            pipes.pop(0)
            pipes.pop(0)
            pipes.extend(create_pipe())
            passed = False

        # Score update
        if pipes[0].x + pipe_width < bird_x and not passed:
            score += 1
            passed = True
            if swoosh_sound: swoosh_sound.play()

        # Ground / ceiling collision
        if bird_y <= 0 or bird_y >= HEIGHT:
            if hit_sound: hit_sound.play()
            if die_sound: die_sound.play()
            state = MENU

        # Draw pipes and bird
        for pipe in pipes:
            pygame.draw.rect(SCREEN, GREEN, pipe)
        draw_bird(bird_x, bird_y)

        # Pause button
        pause_btn = pygame.Rect(20, 20, 110, 40)
        button(pause_btn, "PAUSE")
        if pygame.mouse.get_pressed()[0] and pause_btn.collidepoint(pygame.mouse.get_pos()):
            state = PAUSED

        # Score display
        SCREEN.blit(FONT.render(f"Score: {score}", True, WHITE), (WIDTH - 200, 25))

    # ---------------- PAUSED ----------------
    elif state == PAUSED:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(120)
        overlay.fill(BLACK)
        SCREEN.blit(overlay, (0, 0))

        SCREEN.blit(FONT_BIG.render("PAUSED", True, WHITE),
                    (WIDTH//2 - 90, HEIGHT//3))
        resume_btn = pygame.Rect(WIDTH//2 - 140, HEIGHT//2, 280, 65)
        button(resume_btn, "RESUME")

    pygame.display.update()

pygame.quit()
sys.exit()
