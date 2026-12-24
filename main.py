#!/usr/bin/env python3
"""KEYRINOS X - lightweight launcher and Block Dodger game."""
import random
import sys
import time

import pygame

WIDTH, HEIGHT = 480, 320
FPS = 30
BG = (7, 12, 25)
CYAN = (40, 225, 255)
WHITE = (235, 245, 255)
RED = (255, 75, 105)
GREEN = (75, 245, 165)


def text(screen, msg, size, x, y, color=WHITE, center=True):
    font = pygame.font.Font(None, size)
    image = font.render(msg, True, color)
    rect = image.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(image, rect)


def read_controller():
    """Read optional ESP32 CSV: x,y,joy,a,b,start,select."""
    try:
        import serial
        ports = ("/dev/ttyUSB0", "/dev/ttyACM0")
        if not hasattr(read_controller, "port"):
            for port in ports:
                try:
                    read_controller.port = serial.Serial(port, 115200, timeout=0)
                    break
                except (OSError, serial.SerialException):
                    pass
        port = getattr(read_controller, "port", None)
        if port and port.in_waiting:
            line = port.readline().decode("utf-8", "ignore").strip()
            values = [int(v) for v in line.split(",")]
            if len(values) == 7:
                return values
    except Exception:
        pass
    return None


def block_dodger(screen, clock):
    player = pygame.Rect(WIDTH // 2 - 13, HEIGHT - 55, 26, 26)
    blocks = []
    score = 0
    spawn = 0
    paused = False
    running = True
    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_p:
                    paused = not paused
        keys = pygame.key.get_pressed()
        controller = read_controller()
        if not paused:
            dx = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= 5
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += 5
            if controller:
                x_value = controller[0]
                if x_value < 1400:
                    dx = -5
                elif x_value > 2700:
                    dx = 5
            player.x = max(8, min(WIDTH - player.width - 8, player.x + dx))
            spawn += 1
            if spawn >= max(12, 30 - score // 5):
                blocks.append(pygame.Rect(random.randint(8, WIDTH - 30), -24, 22, 22))
                spawn = 0
            for block in blocks:
                block.y += 4 + score // 12
            blocks = [b for b in blocks if b.y < HEIGHT]
            score += 1
            if any(player.colliderect(b) for b in blocks):
                return game_over(screen, clock, score // 5)
        screen.fill(BG)
        text(screen, "KEYRINOS X  /  BLOCK DODGER", 22, WIDTH // 2, 22, CYAN)
        text(screen, f"SCORE  {score // 5}", 20, 55, 54, WHITE)
        pygame.draw.rect(screen, GREEN, player, border_radius=5)
        for block in blocks:
            pygame.draw.rect(screen, RED, block, border_radius=4)
        if paused:
            text(screen, "PAUSED", 42, WIDTH // 2, HEIGHT // 2, CYAN)
        pygame.display.flip()
    return "menu"


def game_over(screen, clock, score):
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return "restart"
                if event.key == pygame.K_ESCAPE:
                    return "menu"
        screen.fill(BG)
        text(screen, "SYSTEM ALERT", 24, WIDTH // 2, 75, RED)
        text(screen, "GAME OVER", 48, WIDTH // 2, 130, WHITE)
        text(screen, f"FINAL SCORE: {score}", 25, WIDTH // 2, 185, CYAN)
        text(screen, "ENTER: RETRY     ESC: MENU", 20, WIDTH // 2, 255)
        pygame.display.flip()


def main():
    pygame.init()
    pygame.display.set_caption("KEYRINOS X")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    selected = 0
    options = ["BLOCK DODGER", "QUIT"]
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(options)
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(options)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if selected == 1:
                        pygame.quit()
                        return
                    result = "restart"
                    while result == "restart":
                        result = block_dodger(screen, clock)
                    if result == "quit":
                        pygame.quit()
                        return
        screen.fill(BG)
        pygame.draw.rect(screen, (12, 25, 45), (18, 18, WIDTH - 36, HEIGHT - 36), 2, border_radius=12)
        text(screen, "KEYRINOS X", 52, WIDTH // 2, 82, CYAN)
        text(screen, "PERSONAL ARCADE SYSTEM", 18, WIDTH // 2, 119, WHITE)
        for i, option in enumerate(options):
            color = GREEN if i == selected else WHITE
            text(screen, ("> " if i == selected else "  ") + option, 28, WIDTH // 2, 190 + i * 42, color)
        text(screen, "W/S OR ARROWS TO MOVE  •  ENTER TO SELECT", 16, WIDTH // 2, 280, (135, 165, 190))
        pygame.display.flip()


if __name__ == "__main__":
    main()
