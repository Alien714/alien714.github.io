"""Preview the dashboard and its sibling apps on one local origin."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
PAGES = {
    "/": ROOT / "index.html",
    "/ttrpgtracker/": ROOT.parent / "ttrpgtracker/index.html",
    "/ttrpgnotes/": ROOT.parent / "ttrpgnotes/index.html",
}


class PreviewHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path.removesuffix("/index.html").rstrip("/") + "/"
        page = PAGES.get(path)
        if page is None:
            self.send_error(404)
            return
        try:
            body = page.read_bytes().replace(b"<title>", b"<title>[Local] ", 1)
        except FileNotFoundError:
            self.send_error(404, "Missing local page for " + path)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8000), PreviewHandler) as server:
        print("Open http://127.0.0.1:8000/ in your browser. Press Ctrl+C to stop.")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
