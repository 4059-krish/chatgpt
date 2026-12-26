#!/usr/bin/env python3
"""KEYRINOS X - lightweight launcher and Block Dodger game."""
import glob
import random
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


class Controller:
    """Optional ESP32 controller sending x,y,joy,a,b,start,select CSV."""
    def __init__(self):
        self.port = None
        self.values = [2048, 2048, 0, 0, 0, 0, 0]
        self.previous = list(self.values)
        self.last_nav = 0
        self.connect()

    def connect(self):
        try:
            import serial
            for device in sorted(glob.glob("/dev/ttyUSB*") +
                                 glob.glob("/dev/ttyACM*")):
                try:
                    self.port = serial.Serial(device, 115200, timeout=0)
                    self.device = device
                    return
                except (OSError, serial.SerialException):
                    continue
        except ImportError:
            pass

    def update(self):
        self.previous = list(self.values)
        if self.port is None:
            self.connect()
        if self.port is not None:
            try:
                # Drain buffered lines so the game uses the newest input.
                while self.port.in_waiting:
                    line = self.port.readline().decode("utf-8", "ignore").strip()
                    values = [int(v) for v in line.split(",")]
                    if len(values) == 7:
                        self.values = values
            except (OSError, ValueError):
                try:
                    self.port.close()
                except Exception:
                    pass
                self.port = None
        return self.values

    def pressed(self, index):
        return bool(self.values[index]) and not bool(self.previous[index])

    def navigation(self):
        y = self.values[1]
        direction = -1 if y < 1200 else (1 if y > 2800 else 0)
        if direction and direction != self.last_nav:
            self.last_nav = direction
            return direction
        if not direction:
            self.last_nav = 0
        return 0


def block_dodger(screen, clock, controller):
    player = pygame.Rect(WIDTH // 2 - 13, HEIGHT - 55, 26, 26)
    blocks = []
    score = 0
    spawn = 0
    paused = False
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return "menu"
                if event.key == pygame.K_p:
                    paused = not paused

        controller.update()
        if controller.pressed(5) or controller.pressed(2):
            paused = not paused
        if controller.pressed(4):
            return "menu"

        keys = pygame.key.get_pressed()
        if not paused:
            dx = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                dx -= 5
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                dx += 5
            x_value = controller.values[0]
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
                return game_over(screen, clock, score // 5, controller)

        screen.fill(BG)
        text(screen, "KEYRINOS X  /  BLOCK DODGER", 22, WIDTH // 2, 22, CYAN)
        text(screen, "SCORE  {}".format(score // 5), 20, 55, 54, WHITE)
        pygame.draw.rect(screen, GREEN, player, border_radius=5)
        for block in blocks:
            pygame.draw.rect(screen, RED, block, border_radius=4)
        if paused:
            text(screen, "PAUSED", 42, WIDTH // 2, HEIGHT // 2, CYAN)
        pygame.display.flip()


def game_over(screen, clock, score, controller):
    while True:
        clock.tick(FPS)
        controller.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    return "restart"
                if event.key == pygame.K_ESCAPE:
                    return "menu"
        if controller.pressed(3) or controller.pressed(5):
            return "restart"
        if controller.pressed(4) or controller.pressed(2):
            return "menu"
        screen.fill(BG)
        text(screen, "SYSTEM ALERT", 24, WIDTH // 2, 75, RED)
        text(screen, "GAME OVER", 48, WIDTH // 2, 130, WHITE)
        text(screen, "FINAL SCORE: {}".format(score), 25, WIDTH // 2, 185, CYAN)
        text(screen, "A/START: RETRY   B/JOYSTICK: MENU", 18, WIDTH // 2, 255)
        pygame.display.flip()


def main():
    pygame.init()
    pygame.display.set_caption("KEYRINOS X")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    controller = Controller()
    selected = 0
    options = ["BLOCK DODGER", "QUIT"]
    while True:
        clock.tick(FPS)
        controller.update()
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
                        result = block_dodger(screen, clock, controller)
                    if result == "quit":
                        pygame.quit()
                        return

        navigation = controller.navigation()
        if navigation:
            selected = (selected + navigation) % len(options)
        if controller.pressed(3) or controller.pressed(5) or controller.pressed(2):
            if selected == 1:
                pygame.quit()
                return
            result = "restart"
            while result == "restart":
                result = block_dodger(screen, clock, controller)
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
        text(screen, "JOYSTICK TO MOVE  A/START TO SELECT", 16, WIDTH // 2, 280, (135, 165, 190))
        pygame.display.flip()


if __name__ == "__main__":
    main()
