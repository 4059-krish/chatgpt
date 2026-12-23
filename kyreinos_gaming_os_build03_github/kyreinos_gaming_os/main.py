#!/usr/bin/env python3
import glob
import io
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pygame

try:
    import serial
except ImportError:
    serial = None

try:
    from PIL import Image
except ImportError:
    Image = None

WIDTH, HEIGHT = 800, 480
FPS = 30
MIRROR_FPS = 2
MIRROR_PORT = 8080

BG = (14, 18, 22)
PANEL = (27, 34, 40)
PANEL_ACTIVE = (40, 78, 52)
GREEN = (75, 210, 115)
WHITE = (238, 242, 245)
MUTED = (155, 169, 178)

TILES = [
    ("GAMES", "Your game library"),
    ("CONTROLLER", "USB controller status"),
    ("SETTINGS", "System settings"),
    ("POWER", "Shutdown options"),
]

latest_jpeg = None
jpeg_lock = threading.Lock()
mirror_started = False


def find_serial_port():
    for pattern in ("/dev/ttyUSB*", "/dev/ttyACM*"):
        matches = sorted(glob.glob(pattern))
        if matches:
            return matches[0]
    return None


class Controller:
    def __init__(self):
        self.port = None
        self.device = None
        self.state = {}
        self.last_data = 0
        self.try_connect()

    def try_connect(self):
        if serial is None or self.device is not None:
            return
        port = find_serial_port()
        if not port:
            return
        try:
            self.device = serial.Serial(port, 115200, timeout=0)
            self.port = port
        except Exception:
            self.device = None
            self.port = None

    def poll(self):
        if self.device is None:
            self.try_connect()
            return
        try:
            while self.device.in_waiting:
                line = self.device.readline().decode("utf-8", "ignore").strip()
                if not line:
                    continue
                parsed = {}
                for part in line.split(","):
                    if "=" in part:
                        key, value = part.split("=", 1)
                        parsed[key.strip().upper()] = value.strip() == "1"
                if parsed:
                    self.state = parsed
                    self.last_data = time.time()
        except Exception:
            try:
                self.device.close()
            except Exception:
                pass
            self.device = None
            self.port = None

    def pressed(self, key):
        return bool(self.state.get(key, False))

    def connected(self):
        return self.device is not None and (time.time() - self.last_data < 3.0)


class MirrorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path.startswith("/?"):
            page = b"""<!doctype html>
<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>KYREINOS Connect</title>
<style>
body{margin:0;background:#10161b;color:#edf2f4;font:16px Arial,sans-serif;text-align:center}
header{padding:16px;background:#1b252c;color:#4bd273;font-weight:bold;letter-spacing:2px}
main{max-width:1000px;margin:18px auto;padding:0 12px}
img{width:100%;height:auto;background:#000;border:2px solid #30443a;border-radius:8px}
small{color:#aab7bd}
</style></head><body><header>KYREINOS CONNECT</header>
<main><p>Live local screen mirror</p>
<img id="screen" alt="Waiting for KYREINOS screen...">
<p><small id="status">Connecting to console...</small></p></main>
<script>
const img=document.getElementById('screen'),status=document.getElementById('status');
function refresh(){img.src='/frame.jpg?t='+Date.now();}
img.onload=()=>status.textContent='Connected - low-bandwidth screen mirror';
img.onerror=()=>status.textContent='Waiting for the Pi dashboard...';
refresh();setInterval(refresh,500);
</script></body></html>"""
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)
            return

        if self.path.startswith("/frame.jpg"):
            with jpeg_lock:
                frame = latest_jpeg
            if frame is None:
                self.send_error(503, "Dashboard frame not ready")
                return
            self.send_response(200)
            self.send_header("Content-Type", "image/jpeg")
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate")
            self.send_header("Content-Length", str(len(frame)))
            self.end_headers()
            self.wfile.write(frame)
            return

        self.send_error(404)

    def log_message(self, fmt, *args):
        # Keep the Pi console quiet.
        return


def start_mirror_server():
    global mirror_started
    if mirror_started:
        return
    server = ThreadingHTTPServer(("0.0.0.0", MIRROR_PORT), MirrorHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    mirror_started = True
    print("KYREINOS Connect mirror: http://<PI-IP>:%d/" % MIRROR_PORT)


def update_mirror_frame(surface):
    global latest_jpeg
    if Image is None:
        return
    raw = pygame.image.tostring(surface, "RGB")
    image = Image.frombytes("RGB", surface.get_size(), raw)
    output = io.BytesIO()
    image.save(output, format="JPEG", quality=45, optimize=True)
    with jpeg_lock:
        latest_jpeg = output.getvalue()


def draw_text(surface, font, text, pos, color=WHITE):
    surface.blit(font.render(text, True, color), pos)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("KYREINOS GAMING OS")
    clock = pygame.time.Clock()
    title_font = pygame.font.Font(None, 48)
    tile_font = pygame.font.Font(None, 30)
    small_font = pygame.font.Font(None, 22)
    controller = Controller()
    selected = 0
    last_nav = 0
    last_mirror = 0
    running = True
    message = "Welcome to KYREINOS. Build 03 is ready."

    if Image is not None:
        start_mirror_server()
    else:
        print("Pillow missing: mirror disabled. Install python3-pil.")

    while running:
        controller.poll()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(TILES)
                elif event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(TILES)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    message = TILES[selected][0] + " selected — feature coming in a later build."

        now = time.time()
        if now - last_nav > 0.18:
            if controller.pressed("DOWN"):
                selected = (selected + 1) % len(TILES)
                last_nav = now
            elif controller.pressed("UP"):
                selected = (selected - 1) % len(TILES)
                last_nav = now
            if controller.pressed("A"):
                message = TILES[selected][0] + " selected — feature coming in a later build."
                last_nav = now

        screen.fill(BG)
        pygame.draw.rect(screen, PANEL, (0, 0, WIDTH, 76))
        draw_text(screen, title_font, "KYREINOS", (28, 17), GREEN)
        draw_text(screen, small_font, "GAMING OS  /  BUILD 03", (WIDTH - 230, 30), MUTED)

        draw_text(screen, tile_font, "HOME", (30, 103), MUTED)
        tile_y = 145
        for index, (name, subtitle) in enumerate(TILES):
            rect = pygame.Rect(30, tile_y + index * 72, WIDTH - 60, 58)
            color = PANEL_ACTIVE if index == selected else PANEL
            pygame.draw.rect(screen, color, rect, border_radius=8)
            if index == selected:
                pygame.draw.rect(screen, GREEN, (rect.x, rect.y, 5, rect.height), border_radius=3)
            draw_text(screen, tile_font, name, (rect.x + 20, rect.y + 7))
            draw_text(screen, small_font, subtitle, (rect.x + 220, rect.y + 17), MUTED)

        pygame.draw.rect(screen, PANEL, (30, 442, WIDTH - 60, 25), border_radius=5)
        status = "ESP32: CONNECTED" if controller.connected() else "ESP32: NOT CONNECTED"
        draw_text(screen, small_font, status, (42, 445), GREEN if controller.connected() else MUTED)
        draw_text(screen, small_font, "MIRROR: ON" if Image else "MIRROR: OFF", (270, 445), GREEN if Image else MUTED)

        pygame.display.flip()
        if Image is not None and now - last_mirror >= 1.0 / MIRROR_FPS:
            update_mirror_frame(screen)
            last_mirror = now
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
