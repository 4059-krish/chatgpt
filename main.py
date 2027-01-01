#!/usr/bin/env python3
"""KEYRINOS X - NEON CATCH, with USB controller and optional browser display."""
import glob
import random
import pygame

WIDTH, HEIGHT, FPS = 480, 320, 30
BG, CYAN, WHITE = (5, 10, 25), (45, 225, 255), (235, 245, 255)
BLUE, RED, GREEN, YELLOW = (65, 160, 255), (255, 70, 100), (80, 245, 170), (255, 220, 95)


def draw_text(screen, message, size, x, y, color=WHITE, center=True):
    surface = pygame.font.Font(None, size).render(message, True, color)
    rect = surface.get_rect()
    rect.center = (x, y) if center else rect.center
    if not center:
        rect.topleft = (x, y)
    screen.blit(surface, rect)


class Controller:
    """Reads x,y,joy,a,b,start,select,aux; accepts the original seven-field format too."""
    def __init__(self):
        self.port = None
        self.buffer = b""
        self.values = [2048, 2048, 0, 0, 0, 0, 0, 0]
        self.previous = list(self.values)
        self.connect()

    def connect(self):
        try:
            import serial
            for device in sorted(glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*")):
                try:
                    self.port = serial.Serial(device, 115200, timeout=0)
                    print("ESP32 connected:", device)
                    break
                except (OSError, serial.SerialException):
                    self.port = None
        except ImportError:
            self.port = None

    def update(self):
        self.previous = list(self.values)
        if self.port is None:
            self.connect()
        if self.port is None:
            return
        try:
            while self.port.in_waiting:
                self.buffer += self.port.read(self.port.in_waiting)
            while b"\n" in self.buffer:
                raw_line, self.buffer = self.buffer.split(b"\n", 1)
                try:
                    parts = [int(value) for value in raw_line.decode("ascii").strip().split(",")]
                except (UnicodeDecodeError, ValueError):
                    continue
                if len(parts) == 7:
                    parts.append(0)
                if len(parts) == 8:
                    self.values = parts
        except OSError:
            try:
                self.port.close()
            except Exception:
                pass
            self.port = None

    def pressed(self, index):
        return bool(self.values[index]) and not bool(self.previous[index])

    def direction(self):
        x = self.values[0]
        move = -1 if x < 1400 else (1 if x > 2700 else 0)
        if self.values[3]:
            move = -1
        if self.values[4]:
            move = 1
        return move


def reset_game():
    return {"paddle": pygame.Rect(WIDTH // 2 - 38, HEIGHT - 34, 76, 12),
            "items": [], "score": 0, "lives": 3, "spawn": 0,
            "paused": False, "over": False}


def main():
    pygame.init()
    pygame.display.set_caption("KEYRINOS X - NEON CATCH")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock, controller, game = pygame.time.Clock(), Controller(), reset_game()

    web_display = None
    try:
        from web_display import WebDisplay
        web_display = WebDisplay(screen, port=8080)
        web_display.start()
        print("Browser display: http://<PI-IP-ADDRESS>:8080")
    except ImportError:
        print("Browser display unavailable; install python3-pil.")
    except OSError as exc:
        print("Browser display could not start:", exc)

    running = True
    frames = 0
    while running:
        clock.tick(FPS)
        controller.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_SPACE, pygame.K_p) and not game["over"]:
                    game["paused"] = not game["paused"]
                elif event.key == pygame.K_r:
                    game = reset_game()
            elif event.type == pygame.MOUSEMOTION:
                game["paddle"].centerx = event.pos[0]
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game["over"]:
                    game = reset_game()
                else:
                    game["paddle"].centerx = event.pos[0]

        if (controller.pressed(5) or controller.pressed(2) or controller.pressed(7)) and not game["over"]:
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
            if controller.direction():
                move = controller.direction()
            game["paddle"].x += move * 6
            game["paddle"].x = max(5, min(WIDTH - game["paddle"].width - 5, game["paddle"].x))

            game["spawn"] += 1
            if game["spawn"] >= max(13, 29 - game["score"] // 40):
                kind = "orb" if random.random() < 0.72 else "hazard"
                size = 15 if kind == "orb" else 19
                item = pygame.Rect(random.randint(8, WIDTH - size - 8), -size, size, size)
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
        pygame.draw.rect(screen, CYAN, (game["paddle"].x + 8, game["paddle"].y + 3,
                                       game["paddle"].width - 16, 3))

        if game["paused"]:
            draw_text(screen, "PAUSED", 48, WIDTH // 2, HEIGHT // 2, CYAN)
            draw_text(screen, "START / SPACE TO RESUME", 18, WIDTH // 2, 205)
        elif game["over"]:
            draw_text(screen, "GAME OVER", 46, WIDTH // 2, 125, RED)
            draw_text(screen, "FINAL SCORE: " + str(game["score"]), 25, WIDTH // 2, 170, CYAN)
            draw_text(screen, "CLICK / R / SELECT TO PLAY AGAIN", 18, WIDTH // 2, 220)
        else:
            draw_text(screen, "CATCH BLUE  -  AVOID RED", 16, WIDTH // 2, HEIGHT - 9,
                      (145, 175, 205))

        pygame.display.flip()
        frames += 1
        if web_display is not None and frames % 6 == 0:
            web_display.publish(screen)

    if web_display is not None:
        web_display.stop()
    pygame.quit()


if __name__ == "__main__":
    main()
