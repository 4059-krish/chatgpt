#!/usr/bin/env python3
"""KEYRINOS X desktop shell and lightweight games for Raspberry Pi OS."""
import glob
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time

import pygame

WIDTH, HEIGHT = 800, 480
FPS = 30
BG = (8, 13, 29)
PANEL = (17, 27, 49)
PANEL_HI = (27, 43, 72)
CYAN = (62, 220, 255)
BLUE = (83, 135, 255)
WHITE = (235, 243, 255)
MUTED = (145, 165, 194)
GREEN = (83, 235, 171)
RED = (255, 91, 112)
YELLOW = (255, 211, 105)


def text(surface, value, size, pos, color=WHITE, center=False):
    font = pygame.font.Font(None, size)
    image = font.render(str(value), True, color)
    rect = image.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surface.blit(image, rect)


class ESP32Controller:
    """Reads x,y,joy,a,b,start,select CSV from the ESP32 at 115200 baud."""
    def __init__(self):
        self.serial = None
        self.values = [2048, 2048, 0, 0, 0, 0, 0]
        self.previous = list(self.values)
        self.device = "Not connected"
        self.retry_at = 0
        self._connect()

    def _connect(self):
        try:
            import serial
            for path in sorted(glob.glob("/dev/ttyUSB*") + glob.glob("/dev/ttyACM*")):
                try:
                    self.serial = serial.Serial(path, 115200, timeout=0)
                    self.device = path
                    return
                except (OSError, serial.SerialException):
                    continue
        except ImportError:
            pass
        self.serial = None
        self.device = "Not connected"

    def update(self):
        self.previous = list(self.values)
        if self.serial is None and time.monotonic() >= self.retry_at:
            self.retry_at = time.monotonic() + 3
            self._connect()
        if self.serial is not None:
            try:
                while self.serial.in_waiting:
                    line = self.serial.readline().decode("utf-8", "ignore").strip()
                    fields = [int(v) for v in line.split(",")]
                    if len(fields) == 7:
                        self.values = fields
            except (OSError, ValueError):
                try:
                    self.serial.close()
                except Exception:
                    pass
                self.serial = None
                self.device = "Disconnected"

    def pressed(self, index):
        return bool(self.values[index]) and not bool(self.previous[index])

    def axis(self, index):
        value = self.values[index]
        if value < 1300:
            return -1
        if value > 2800:
            return 1
        return 0

    def direction(self):
        return self.axis(0), self.axis(1)


class KeyrinosDesktop:
    def __init__(self, fullscreen=True):
        pygame.init()
        pygame.display.set_caption("KEYRINOS X")
        flags = pygame.FULLSCREEN if fullscreen else 0
        self.screen = pygame.display.set_mode((0, 0) if fullscreen else (WIDTH, HEIGHT), flags)
        self.width, self.height = self.screen.get_size()
        self.scale = min(self.width / WIDTH, self.height / HEIGHT)
        self.canvas = pygame.Surface((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.controller = ESP32Controller()
        self.page = "home"
        self.selected = 0
        self.running = True
        self.game = None
        self.last_move = 0
        self.toast = ""
        self.toast_until = 0
        # Cache network details: subprocess calls are too expensive at 30 FPS on Pi 1.
        self.network_cache = ([], "Not available", "Not connected / tool unavailable")
        self.network_refresh_at = 0
        self.wallpaper_index = self.load_wallpaper()
        self.wallpapers = [(BG, (18, 38, 73)), ((5, 18, 25), (10, 70, 78)), ((18, 10, 35), (65, 30, 91)), ((28, 18, 10), (117, 75, 37))]
        self.games = [
            ("SNAKE", "Guide the snake and collect stars", GREEN),
            ("PONG", "Classic paddle versus computer", CYAN),
            ("STAR DODGE", "Dodge falling space rocks", YELLOW),
        ]

    def notify(self, message):
        self.toast = message
        self.toast_until = time.monotonic() + 2.5

    def load_wallpaper(self):
        path = os.path.join(os.path.expanduser("~"), ".config", "keyrinos-x", "wallpaper.txt")
        try:
            with open(path, "r", encoding="utf-8") as handle:
                value = int(handle.read().strip())
            return value if 0 <= value < 4 else 0
        except (OSError, ValueError):
            return 0

    def save_wallpaper(self):
        path = os.path.join(os.path.expanduser("~"), ".config", "keyrinos-x")
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "wallpaper.txt"), "w", encoding="utf-8") as handle:
            handle.write(str(self.wallpaper_index))

    def change_wallpaper(self, step=1):
        self.wallpaper_index = (self.wallpaper_index + step) % len(self.wallpapers)
        self.save_wallpaper()
        self.notify("Wallpaper saved")

    def home_cards(self):
        return [
            pygame.Rect(38, 142, 220, 128),
            pygame.Rect(290, 142, 220, 128),
            pygame.Rect(542, 142, 220, 128),
        ]

    def events(self):
        self.controller.update()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if self.page == "game" and self.game:
                    if event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                        self.page = "games"
                        self.game = None
                    else:
                        self.game.key(event.key)
                elif event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE):
                    if self.page == "home":
                        self.notify("Use the Power menu to leave KEYRINOS X")
                    else:
                        self.page = "home"
                elif self.page == "settings" and event.key in (pygame.K_w, pygame.K_RIGHT, pygame.K_LEFT):
                    self.change_wallpaper(-1 if event.key == pygame.K_LEFT else 1)
                elif self.page == "wallpaper" and event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    self.change_wallpaper(-1 if event.key == pygame.K_LEFT else 1)
                elif event.key in (pygame.K_LEFT, pygame.K_UP):
                    self.move_selection(-1)
                elif event.key in (pygame.K_RIGHT, pygame.K_DOWN):
                    self.move_selection(1)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.activate()
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.mouse_click(event.pos)
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_move(event.pos)

        if self.controller.pressed(3) or self.controller.pressed(2):
            self.activate()
        if self.controller.pressed(4):
            if self.page == "game":
                self.page = "games"
                self.game = None
            elif self.page != "home":
                self.page = "home"
        if self.controller.pressed(5):
            if self.page == "game" and self.game:
                self.game.paused = not self.game.paused
            else:
                self.page = "home"
        if self.controller.pressed(6):
            if self.page == "game" and self.game:
                self.game.reset()
            else:
                self.page = "games"

        if self.page == "game" and self.game:
            self.game.update(self.controller)

    def move_selection(self, amount):
        count = 3 if self.page in ("home", "games") else 1
        self.selected = (self.selected + amount) % count

    def activate(self):
        if self.page == "home":
            if self.selected == 0:
                self.page = "games"
                self.selected = 0
            elif self.selected == 1:
                self.page = "settings"
            else:
                self.page = "power"
        elif self.page == "games":
            self.start_game(self.selected)
        elif self.page == "settings":
            self.page = "home"
        elif self.page == "power":
            self.running = False
        elif self.page == "network":
            self.page = "home"
        elif self.page == "wallpaper":
            self.page = "home"

    def start_game(self, index):
        self.game = [SnakeGame(), PongGame(), StarDodgeGame()][index]
        self.page = "game"

    def mouse_click(self, pos):
        x, y = pos
        x = int(x * WIDTH / self.width)
        y = int(y * HEIGHT / self.height)
        if self.page != "game":
            for i, rect in enumerate(self.dock_buttons()):
                if rect.collidepoint(x, y):
                    actions = [self.open_files, self.open_network,
                               lambda: setattr(self, "page", "wallpaper"),
                               lambda: setattr(self, "page", "home"),
                               lambda: setattr(self, "page", "power"),
                               lambda: setattr(self, "running", False)]
                    actions[i]()
                    return
        if self.page == "wallpaper":
            for i in range(len(self.wallpapers)):
                if pygame.Rect(34 + i * 188, 165, 172, 118).collidepoint(x, y):
                    self.wallpaper_index = i
                    self.save_wallpaper()
                    self.notify("Wallpaper saved")
                    return
        if self.page == "home":
            for i, rect in enumerate(self.home_cards()):
                if rect.collidepoint(x, y):
                    self.selected = i
                    self.activate()
                    return
        elif self.page == "games":
            for i in range(3):
                rect = pygame.Rect(70, 112 + i * 94, 660, 78)
                if rect.collidepoint(x, y):
                    self.selected = i
                    self.activate()
                    return
        elif self.page == "game" and self.game:
            self.game.mouse(x, y)
        elif self.page in ("settings", "power"):
            self.page = "home"

    def dock_buttons(self):
        return [pygame.Rect(25 + i * 126, 420, 116, 42) for i in range(6)]

    def open_files(self):
        for command in (("pcmanfm",), ("thunar",), ("xdg-open", os.path.expanduser("~"))):
            if shutil.which(command[0]):
                try:
                    subprocess.Popen(list(command), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.notify("Opening Files")
                except OSError:
                    self.notify("Could not open Files")
                return
        self.notify("No file manager found")

    def open_network(self):
        for command in (("nm-connection-editor",), ("connman-gtk",), ("wpa_gui",)):
            if shutil.which(command[0]):
                try:
                    subprocess.Popen(list(command), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    self.notify("Opening Network settings")
                except OSError:
                    self.notify("Could not open Network settings")
                return
        self.page = "network"

    def network_status(self):
        """Return cached, read-only network details; never reads Wi-Fi passwords."""
        now = time.monotonic()
        if now < self.network_refresh_at:
            return self.network_cache

        interfaces = []
        try:
            interfaces = [name for name in os.listdir("/sys/class/net") if name != "lo"]
        except OSError:
            pass

        addresses = "Not available"
        try:
            result = subprocess.run(
                ["hostname", "-I"], capture_output=True, text=True, timeout=2, check=False
            )
            if result.returncode == 0 and result.stdout.strip():
                addresses = result.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass

        ssid = "Not connected / tool unavailable"
        try:
            result = subprocess.run(
                ["iwgetid", "-r"], capture_output=True, text=True, timeout=2, check=False
            )
            if result.returncode == 0 and result.stdout.strip():
                ssid = result.stdout.strip()
        except (OSError, subprocess.TimeoutExpired):
            pass

        self.network_cache = (interfaces, addresses, ssid)
        self.network_refresh_at = now + 5
        return self.network_cache

    def draw_wallpaper(self):
        base, accent = self.wallpapers[self.wallpaper_index]
        self.canvas.fill(base)
        for y in range(84, 410, 32):
            pygame.draw.line(self.canvas, accent, (0, y), (WIDTH, y), 1)
        for x in range(18, WIDTH, 40):
            pygame.draw.line(self.canvas, accent, (x, 78), (x, 410), 1)
        for i in range(30):
            x, y = (i * 137 + 19) % WIDTH, (i * 71 + 91) % 325 + 80
            self.canvas.set_at((x, y), accent)

    def draw_dock(self):
        labels = ["FILES", "NETWORK", "WALLPAPER", "HOME", "POWER", "EXIT"]
        pygame.draw.rect(self.canvas, (10, 17, 32), (22, 414, 756, 54), border_radius=13)
        for label, rect in zip(labels, self.dock_buttons()):
            pygame.draw.rect(self.canvas, PANEL_HI, rect, border_radius=9)
            pygame.draw.rect(self.canvas, (48, 78, 111), rect, 1, border_radius=9)
            text(self.canvas, label, 16, rect.center, CYAN if label == "HOME" else WHITE, True)

    def mouse_move(self, pos):
        if self.page == "home":
            x, y = pos
            x = int(x * WIDTH / self.width)
            y = int(y * HEIGHT / self.height)
            for i, rect in enumerate(self.home_cards()):
                if rect.collidepoint(x, y):
                    self.selected = i
        elif self.page == "game" and self.game:
            x, y = pos
            self.game.mouse_move(int(x * WIDTH / self.width), int(y * HEIGHT / self.height))

    def header(self, subtitle):
        self.draw_wallpaper()
        pygame.draw.rect(self.canvas, (11, 19, 37), (0, 0, WIDTH, 76))
        text(self.canvas, "KEYRINOS", 34, (28, 18), CYAN)
        text(self.canvas, "X", 34, (178, 18), WHITE)
        text(self.canvas, subtitle, 19, (240, 28), MUTED)
        text(self.canvas, time.strftime("%H:%M"), 24, (WIDTH - 92, 24), WHITE)
        pygame.draw.line(self.canvas, (37, 61, 92), (0, 76), (WIDTH, 76), 2)

    def draw_home(self):
        self.header("YOUR GAMING DESKTOP")
        text(self.canvas, "Welcome back", 34, (40, 100), WHITE)
        text(self.canvas, "Choose where you want to go.", 19, (42, 129), MUTED)
        labels = [("GAMES", "Play your games", "gamepad-2"),
                  ("SETTINGS", "Controller and system info", "settings"),
                  ("POWER", "Power options", "power")]
        for i, (title, desc, unused) in enumerate(labels):
            rect = self.home_cards()[i]
            active = i == self.selected
            pygame.draw.rect(self.canvas, PANEL_HI if active else PANEL, rect, border_radius=15)
            pygame.draw.rect(self.canvas, CYAN if active else (42, 61, 89), rect, 2, border_radius=15)
            text(self.canvas, title, 29, (rect.centerx, rect.y + 42), CYAN if active else WHITE, True)
            text(self.canvas, desc, 17, (rect.centerx, rect.y + 83), MUTED, True)
        text(self.canvas, "A / ENTER: OPEN     B / ESC: BACK     START: HOME", 17,
             (WIDTH // 2, 315), MUTED, True)
        text(self.canvas, "CONTROLLER  " + self.controller.device, 16, (34, 405), GREEN, False)
        text(self.canvas, "KEYBOARD + MOUSE READY", 16, (WIDTH - 270, 405), GREEN, False)

    def draw_games(self):
        self.header("GAME LIBRARY")
        text(self.canvas, "Select a game", 34, (40, 94), WHITE)
        for i, (name, desc, color) in enumerate(self.games):
            rect = pygame.Rect(70, 142 + i * 88, 660, 72)
            active = i == self.selected
            pygame.draw.rect(self.canvas, PANEL_HI if active else PANEL, rect, border_radius=12)
            pygame.draw.rect(self.canvas, color if active else (42, 61, 89), rect, 2, border_radius=12)
            text(self.canvas, name, 26, (rect.x + 22, rect.y + 12), color)
            text(self.canvas, desc, 18, (rect.x + 22, rect.y + 43), MUTED)
            text(self.canvas, "PLAY  >" if active else "OPEN", 17,
                 (rect.right - 92, rect.y + 27), WHITE)
        text(self.canvas, "UP / DOWN OR JOYSTICK  •  A / ENTER TO PLAY  •  B TO GO BACK",
             16, (WIDTH // 2, 442), MUTED, True)

    def draw_settings(self):
        self.header("SETTINGS")
        text(self.canvas, "SYSTEM & CONTROLLER", 29, (42, 105), CYAN)
        rows = [
            ("Controller", self.controller.device),
            ("Controller format", "ESP32 CSV at 115200 baud"),
            ("Buttons", "A = select   B = back   START = home/pause   SELECT = restart"),
            ("Keyboard", "Arrow keys / WASD / Enter / Escape"),
            ("Mouse", "Click to select; move mouse for supported game controls"),
            ("Display", str(self.width) + " x " + str(self.height)),
        ]
        for i, (label, value) in enumerate(rows):
            y = 145 + i * 39
            text(self.canvas, label, 18, (48, y), MUTED)
            text(self.canvas, value, 18, (230, y), WHITE)
        text(self.canvas, "Wallpaper: change it from the fixed toolbar.", 17, (WIDTH // 2, 390), CYAN, True)
        text(self.canvas, "Toolbar: locked in place; cannot be rearranged.", 17, (WIDTH // 2, 410), GREEN, True)

    def draw_wallpaper_page(self):
        self.header("WALLPAPER")
        text(self.canvas, "CHOOSE YOUR DESKTOP WALLPAPER", 28, (WIDTH // 2, 112), CYAN, True)
        names = ["Deep Space", "Ocean Grid", "Purple Nebula", "Amber Horizon"]
        for i, (base, accent) in enumerate(self.wallpapers):
            rect = pygame.Rect(34 + i * 188, 165, 172, 118)
            pygame.draw.rect(self.canvas, base, rect, border_radius=12)
            for y in range(rect.y + 20, rect.bottom, 22):
                pygame.draw.line(self.canvas, accent, (rect.x + 8, y), (rect.right - 8, y), 1)
            pygame.draw.rect(self.canvas, CYAN if i == self.wallpaper_index else (66, 82, 110),
                             rect, 3 if i == self.wallpaper_index else 1, border_radius=12)
            text(self.canvas, names[i], 17, (rect.centerx, rect.bottom + 20), WHITE, True)
        text(self.canvas, "Click a wallpaper or use LEFT / RIGHT; changes save automatically.",
             17, (WIDTH // 2, 330), MUTED, True)

    def draw_power(self):
        self.header("POWER")
        text(self.canvas, "Return to Raspberry Pi OS?", 36, (WIDTH // 2, 150), WHITE, True)
        text(self.canvas, "ENTER / A: exit KEYRINOS X and show the normal desktop.",
             19, (WIDTH // 2, 210), CYAN, True)
        text(self.canvas, "ESC / B: cancel and stay in KEYRINOS X.", 18,
             (WIDTH // 2, 250), MUTED, True)
        text(self.canvas, "Use Raspberry Pi OS to shut down safely.", 18,
             (WIDTH // 2, 290), YELLOW, True)

    def draw(self):
        if self.page == "home":
            self.draw_home()
        elif self.page == "games":
            self.draw_games()
        elif self.page == "settings":
            self.draw_settings()
        elif self.page == "power":
            self.draw_power()
        elif self.page == "wallpaper":
            self.draw_wallpaper_page()
        elif self.page == "network":
            self.header("NETWORK")
            interfaces, addresses, ssid = self.network_status()
            text(self.canvas, "NETWORK STATUS", 30, (42, 108), CYAN)
            text(self.canvas, "Detected interfaces", 19, (48, 164), MUTED)
            text(self.canvas, ", ".join(interfaces) if interfaces else "No network interface detected",
                 20, (280, 164), WHITE)
            text(self.canvas, "IP address", 19, (48, 212), MUTED)
            text(self.canvas, addresses, 19, (280, 212), WHITE)
            text(self.canvas, "Wi-Fi network", 19, (48, 260), MUTED)
            text(self.canvas, ssid, 19, (280, 260), WHITE)
            text(self.canvas, "This page shows status only; configure Wi-Fi in RetroPie / the OS.",
                 17, (WIDTH // 2, 342), MUTED, True)
            text(self.canvas, "No Wi-Fi password is read or displayed.", 17,
                 (WIDTH // 2, 370), GREEN, True)
        elif self.page == "game" and self.game:
            self.game.draw(self.canvas)
        if self.page != "game":
            self.draw_dock()
        if self.toast and time.monotonic() < self.toast_until:
            pygame.draw.rect(self.canvas, PANEL_HI, (190, 370, 420, 42), border_radius=9)
            text(self.canvas, self.toast, 18, (400, 391), WHITE, True)
        scaled = pygame.transform.scale(self.canvas, self.screen.get_size())
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def run(self):
        while self.running:
            self.clock.tick(FPS)
            self.events()
            self.draw()
        pygame.quit()


class BaseGame:
    title = "GAME"

    def __init__(self):
        self.paused = False
        self.over = False
        self.score = 0
        self.reset()

    def reset(self):
        self.paused = False
        self.over = False
        self.score = 0

    def key(self, key):
        pass

    def mouse(self, x, y):
        pass

    def mouse_move(self, x, y):
        pass

    def update(self, controller):
        pass

    def frame(self, surface, subtitle):
        surface.fill((5, 10, 24))
        text(surface, self.title, 28, (24, 18), CYAN)
        text(surface, subtitle, 17, (WIDTH - 24, 25), MUTED)
        text(surface, "SCORE " + str(self.score), 20, (24, 52), WHITE)
        text(surface, "ESC / B: EXIT     START: PAUSE     SELECT: RESTART",
             15, (WIDTH // 2, 458), MUTED, True)
        if self.paused:
            text(surface, "PAUSED", 48, (WIDTH // 2, HEIGHT // 2), CYAN, True)
        if self.over:
            text(surface, "GAME OVER  -  SELECT TO RESTART",
                 30, (WIDTH // 2, HEIGHT // 2), RED, True)


class SnakeGame(BaseGame):
    title = "SNAKE"

    def reset(self):
        super().reset()
        self.snake = [(10, 8), (9, 8), (8, 8)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food = (15, 8)
        self.tick = 0
        self.step_time = 0.14

    def key(self, key):
        directions = {pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
                      pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
                      pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
                      pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0)}
        if key in directions:
            candidate = directions[key]
            if candidate != (-self.direction[0], -self.direction[1]):
                self.next_direction = candidate

    def update(self, controller):
        if self.paused or self.over:
            return
        x, y = controller.direction()
        if x or y:
            candidate = (x, y)
            if candidate != (-self.direction[0], -self.direction[1]):
                self.next_direction = candidate
        self.tick += 1
        if self.tick < 4:
            return
        self.tick = 0
        self.direction = self.next_direction
        hx, hy = self.snake[0]
        nx, ny = hx + self.direction[0], hy + self.direction[1]
        new_head = (nx, ny)
        if nx < 0 or nx >= 25 or ny < 0 or ny >= 16 or new_head in self.snake:
            self.over = True
            return
        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 10
            while True:
                candidate = (random.randrange(25), random.randrange(16))
                if candidate not in self.snake:
                    self.food = candidate
                    break
        else:
            self.snake.pop()

    def draw(self, surface):
        self.frame(surface, "ARROWS / WASD / JOYSTICK")
        for x in range(25):
            for y in range(16):
                pygame.draw.rect(surface, (13, 24, 43), (40 + x * 28, 92 + y * 21, 26, 19))
        pygame.draw.rect(surface, RED, (40 + self.food[0] * 28, 92 + self.food[1] * 21, 25, 18), border_radius=5)
        for i, (x, y) in enumerate(self.snake):
            pygame.draw.rect(surface, GREEN if i == 0 else (36, 153, 133),
                             (40 + x * 28, 92 + y * 21, 25, 18), border_radius=5)
        if self.paused or self.over:
            if self.paused:
                text(surface, "PAUSED", 48, (WIDTH // 2, HEIGHT // 2), CYAN, True)
            else:
                text(surface, "GAME OVER - SELECT TO RESTART", 30,
                     (WIDTH // 2, HEIGHT // 2), RED, True)


class PongGame(BaseGame):
    title = "PONG"

    def reset(self):
        super().reset()
        self.player = pygame.Rect(45, 205, 13, 76)
        self.cpu = pygame.Rect(742, 205, 13, 76)
        self.ball = pygame.Rect(393, 230, 15, 15)
        self.vx = random.choice([-5, 5])
        self.vy = random.choice([-3, 3])
        self.cpu_score = 0

    def key(self, key):
        if key in (pygame.K_UP, pygame.K_w):
            self.player.y -= 24
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.player.y += 24

    def mouse_move(self, x, y):
        self.player.centery = y

    def mouse(self, x, y):
        self.player.centery = y

    def update(self, controller):
        if self.paused or self.over:
            return
        keys = pygame.key.get_pressed()
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.player.y -= 6
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.player.y += 6
        dx, dy = controller.direction()
        self.player.y += dy * 6
        self.player.y = max(82, min(HEIGHT - 92, self.player.y))
        self.ball.x += self.vx
        self.ball.y += self.vy
        if self.ball.top <= 82 or self.ball.bottom >= HEIGHT - 30:
            self.vy *= -1
        if self.ball.colliderect(self.player) and self.vx < 0:
            self.vx = abs(self.vx) + 0.2
            self.vy += (self.ball.centery - self.player.centery) / 18
        if self.ball.colliderect(self.cpu) and self.vx > 0:
            self.vx = -abs(self.vx) - 0.2
        self.cpu.centery += max(-4, min(4, self.ball.centery - self.cpu.centery))
        if self.ball.left < 0:
            self.cpu_score += 1
            self.ball.center = (WIDTH // 2, HEIGHT // 2)
            self.vx = 5
        if self.ball.right > WIDTH:
            self.score += 1
            self.ball.center = (WIDTH // 2, HEIGHT // 2)
            self.vx = -5
        if self.score >= 5 or self.cpu_score >= 5:
            self.over = True

    def draw(self, surface):
        self.frame(surface, "UP / DOWN OR MOUSE / JOYSTICK")
        for y in range(90, HEIGHT - 28, 25):
            pygame.draw.rect(surface, (46, 68, 98), (397, y, 6, 14))
        pygame.draw.rect(surface, GREEN, self.player, border_radius=5)
        pygame.draw.rect(surface, CYAN, self.cpu, border_radius=5)
        pygame.draw.ellipse(surface, WHITE, self.ball)
        text(surface, str(self.score), 35, (330, 96), WHITE, True)
        text(surface, str(self.cpu_score), 35, (470, 96), WHITE, True)
        if self.paused:
            text(surface, "PAUSED", 48, (WIDTH // 2, HEIGHT // 2), CYAN, True)
        if self.over:
            winner = "YOU WIN!" if self.score >= 5 else "CPU WINS"
            text(surface, winner + " - SELECT TO RESTART", 30,
                 (WIDTH // 2, HEIGHT // 2), GREEN if self.score >= 5 else RED, True)


class StarDodgeGame(BaseGame):
    title = "STAR DODGE"

    def reset(self):
        super().reset()
        self.player = pygame.Rect(WIDTH // 2 - 14, HEIGHT - 76, 28, 28)
        self.rocks = []
        self.spawn = 0
        self.lives = 3

    def key(self, key):
        if key in (pygame.K_LEFT, pygame.K_a):
            self.player.x -= 25
        elif key in (pygame.K_RIGHT, pygame.K_d):
            self.player.x += 25
        elif key in (pygame.K_UP, pygame.K_w):
            self.player.y -= 25
        elif key in (pygame.K_DOWN, pygame.K_s):
            self.player.y += 25

    def mouse_move(self, x, y):
        self.player.center = (x, y)

    def mouse(self, x, y):
        self.player.center = (x, y)

    def update(self, controller):
        if self.paused or self.over:
            return
        keys = pygame.key.get_pressed()
        dx, dy = controller.direction()
        self.player.x += dx * 6
        self.player.y += dy * 6
        self.player.x += (int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) -
                          int(keys[pygame.K_LEFT] or keys[pygame.K_a])) * 5
        self.player.y += (int(keys[pygame.K_DOWN] or keys[pygame.K_s]) -
                          int(keys[pygame.K_UP] or keys[pygame.K_w])) * 5
        self.player.clamp_ip(pygame.Rect(0, 82, WIDTH, HEIGHT - 112))
        self.spawn += 1
        if self.spawn >= 18:
            size = random.randint(14, 28)
            self.rocks.append([pygame.Rect(random.randint(5, WIDTH - size - 5), 75, size, size),
                               random.randint(3, 7)])
            self.spawn = 0
        survivors = []
        for rock, speed in self.rocks:
            rock.y += speed
            if rock.colliderect(self.player):
                self.lives -= 1
                continue
            if rock.top < HEIGHT:
                survivors.append([rock, speed])
            else:
                self.score += 1
        self.rocks = survivors
        if self.lives <= 0:
            self.over = True

    def draw(self, surface):
        self.frame(surface, "ARROWS / WASD / MOUSE / JOYSTICK")
        text(surface, "LIVES " + str(self.lives), 19, (WIDTH - 112, 54), YELLOW)
        for i in range(35):
            sx = (i * 97) % WIDTH
            sy = (i * 53) % (HEIGHT - 95) + 82
            surface.set_at((sx, sy), (66, 83, 117))
        for rock, speed in self.rocks:
            pygame.draw.circle(surface, RED, rock.center, rock.width // 2)
        pygame.draw.polygon(surface, CYAN, [
            (self.player.centerx, self.player.top),
            (self.player.left, self.player.bottom),
            (self.player.right, self.player.bottom)])
        if self.paused:
            text(surface, "PAUSED", 48, (WIDTH // 2, HEIGHT // 2), CYAN, True)
        if self.over:
            text(surface, "GAME OVER - SELECT TO RESTART", 30,
                 (WIDTH // 2, HEIGHT // 2), RED, True)


def main():
    fullscreen = "--windowed" not in sys.argv
    KeyrinosDesktop(fullscreen=fullscreen).run()


if __name__ == "__main__":
    main()
