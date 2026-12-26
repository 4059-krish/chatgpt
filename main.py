#!/usr/bin/env python3
"""KEYRINOS X - NEON CATCH, a lightweight multi-control arcade game."""
import glob
import random
import pygame

WIDTH, HEIGHT = 480, 320
FPS = 30
BG = (5, 10, 25)
CYAN = (45, 225, 255)
WHITE = (235, 245, 255)
BLUE = (65, 160, 255)
RED = (255, 70, 100)
GREEN = (80, 245, 170)
YELLOW = (255, 220, 95)


def draw_text(screen, message, size, x, y, color=WHITE, center=True):
    font = pygame.font.Font(None, size)
    surface = font.render(message, True, color)
    rect = surface.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surface, rect)


class Controller:
    """Reads ESP32 CSV: x,y,joy,a,b,start,select."""
    def __init__(self):
        self.port = None
        self.values = [2048, 2048, 0, 0, 0, 0, 0]
        self.previous = list(self.values)
        self.connect()

    def connect(self):
        try:
            import serial
            devices = sorted(glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*"))
            for device in devices:
                try:
                    self.port = serial.Serial(device, 115200, timeout=0)
                    self.device = device
                    break
                except (OSError, serial.SerialException):
                    self.port = None
        except ImportError:
            self.port = None

    def update(self):
        self.previous = list(self.values)
        if self.port is None:
            self.connect()
        if self.port is not None:
            try:
                while self.port.in_waiting:
                    line = self.port.readline().decode("utf-8", "ignore").strip()
                    parts = [int(value) for value in line.split(",")]
                    if len(parts) == 7:
                        self.values = parts
            except (OSError, ValueError):
                try:
                    self.port.close()
                except Exception:
                    pass
                self.port = None

    def pressed(self, index):
        return bool(self.values[index]) and not bool(self.previous[index])

    def direction(self):
        x = self.values[0]
        direction = -1 if x < 1400 else (1 if x > 2700 else 0)
        if self.values[3]:
            direction = -1
        if self.values[4]:
            direction = 1
        return direction


def reset_game():
    return {
        "paddle": pygame.Rect(WIDTH // 2 - 38, HEIGHT - 34, 76, 12),
        "items": [],
        "score": 0,
        "lives": 3,
        "spawn": 0,
        "paused": False,
        "over": False,
    }


def main():
    pygame.init()
    pygame.display.set_caption("KEYRINOS X - NEON CATCH")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    controller = Controller()
    game = reset_game()
    running = True

    while running:
        clock.tick(FPS)
        controller.update()
        mouse_moved = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_p):
                    if not game["over"]:
                        game["paused"] = not game["paused"]
                elif event.key == pygame.K_r:
                    game = reset_game()
            elif event.type == pygame.MOUSEMOTION:
                game["paddle"].centerx = event.pos[0]
                mouse_moved = True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game["over"]:
                    game = reset_game()
                else:
                    game["paddle"].centerx = event.pos[0]

        if controller.pressed(5) or controller.pressed(2):
            if not game["over"]:
                game["paused"] = not game["paused"]
        if controller.pressed(6):
            game = reset_game()

        keys = pygame.key.get_pressed()
        if not game["paused"] and not game["over"]:
            move = 0
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                move -= 1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                move += 1
            stick_move = controller.direction()
            if stick_move:
                move = stick_move
            if move:
                game["paddle"].x += move * 6
            game["paddle"].x = max(5, min(WIDTH - game["paddle"].width - 5,
                                         game["paddle"].x))

            game["spawn"] += 1
            spawn_rate = max(13, 29 - game["score"] // 40)
            if game["spawn"] >= spawn_rate:
                kind = "orb" if random.random() < 0.72 else "hazard"
                size = 15 if kind == "orb" else 19
                item = pygame.Rect(random.randint(8, WIDTH - size - 8),
                                   -size, size, size)
                game["items"].append([item, kind])
                game["spawn"] = 0

            speed = 3 + min(4, game["score"] // 50)
            remaining = []
            for item, kind in game["items"]:
                item.y += speed + (1 if kind == "hazard" else 0)
                if item.colliderect(game["paddle"]):
                    if kind == "orb":
                        game["score"] += 10
                    else:
                        game["lives"] -= 1
                    continue
                if item.top > HEIGHT:
                    if kind == "hazard":
                        game["score"] += 1
                    continue
                remaining.append([item, kind])
            game["items"] = remaining
            if game["lives"] <= 0:
                game["over"] = True

        screen.fill(BG)
        # Subtle arcade grid
        for x in range(0, WIDTH, 32):
            pygame.draw.line(screen, (13, 25, 48), (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 32):
            pygame.draw.line(screen, (13, 25, 48), (0, y), (WIDTH, y), 1)

        draw_text(screen, "KEYRINOS X  /  NEON CATCH", 22, WIDTH // 2, 20, CYAN)
        draw_text(screen, "SCORE  " + str(game["score"]), 19, 12, 43, WHITE, False)
        draw_text(screen, "LIVES  " + str(game["lives"]), 19, WIDTH - 82, 43, YELLOW, False)

        for item, kind in game["items"]:
            color = BLUE if kind == "orb" else RED
            pygame.draw.ellipse(screen, color, item)
            pygame.draw.ellipse(screen, WHITE, item, 1)

        pygame.draw.rect(screen, GREEN, game["paddle"])
        pygame.draw.rect(screen, CYAN, (game["paddle"].x + 8,
                         game["paddle"].y + 3, game["paddle"].width - 16, 3))

        if game["paused"]:
            draw_text(screen, "PAUSED", 48, WIDTH // 2, HEIGHT // 2, CYAN)
            draw_text(screen, "START / SPACE TO RESUME", 18, WIDTH // 2, 205)
        elif game["over"]:
            draw_text(screen, "GAME OVER", 46, WIDTH // 2, 125, RED)
            draw_text(screen, "FINAL SCORE: " + str(game["score"]), 25,
                      WIDTH // 2, 170, CYAN)
            draw_text(screen, "CLICK / R / SELECT TO PLAY AGAIN", 18,
                      WIDTH // 2, 220, WHITE)
        else:
            draw_text(screen, "CATCH BLUE  -  AVOID RED", 16,
                      WIDTH // 2, HEIGHT - 9, (145, 175, 205))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
