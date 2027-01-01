"""Low-overhead browser mirror for the Pygame display."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from socketserver import ThreadingMixIn
from threading import Lock, Thread
from io import BytesIO

try:
    from PIL import Image
except ImportError:
    Image = None

PAGE = b"""<!doctype html>
<html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>KEYRINOS X</title>
<style>
html,body{margin:0;background:#050a19;color:#dff7ff;font-family:Arial,sans-serif}
main{max-width:960px;margin:24px auto;padding:12px;text-align:center}
h1{letter-spacing:3px;color:#2de1ff;font-size:22px}
img{width:100%;height:auto;border:1px solid #1c4965;border-radius:8px;background:#050a19}
p{color:#91aeca;font-size:13px}
</style></head><body><main><h1>KEYRINOS X</h1>
<img id="game" src="/frame.jpg" alt="Live game display">
<p>Live game view - keep this page open during the exhibition.</p></main>
<script>
const frame=document.getElementById('game');
setInterval(()=>{frame.src='/frame.jpg?t='+Date.now();},250);
</script></body></html>"""


class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class WebDisplay:
    def __init__(self, screen, host="0.0.0.0", port=8080):
        if Image is None:
            raise ImportError("Install python3-pil to enable browser display.")
        self.screen = screen
        self.lock = Lock()
        self.jpeg = b""
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                path = self.path.split("?", 1)[0]
                if path == "/":
                    body, kind = PAGE, "text/html; charset=utf-8"
                elif path == "/frame.jpg":
                    with owner.lock:
                        body = owner.jpeg
                    if not body:
                        self.send_error(503, "Frame not ready")
                        return
                    kind = "image/jpeg"
                elif path == "/health":
                    body, kind = b"ok", "text/plain"
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, fmt, *args):
                pass

        self.server = ThreadedHTTPServer((host, port), Handler)
        self.thread = Thread(target=self.server.serve_forever)
        self.thread.daemon = True

    def start(self):
        self.thread.start()

    def publish(self, screen):
        import pygame
        raw = pygame.image.tostring(screen, "RGB")
        image = Image.frombytes("RGB", screen.get_size(), raw)
        output = BytesIO()
        image.save(output, format="JPEG", quality=55)
        with self.lock:
            self.jpeg = output.getvalue()

    def stop(self):
        self.server.shutdown()
        self.server.server_close()
