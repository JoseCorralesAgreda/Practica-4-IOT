"""Servidor local de solo lectura; no publica el repositorio ni recibe credenciales."""

import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

WEB_ROOT = Path(__file__).resolve().parents[1] / "reports/web"
ALLOWED = {
    "/",
    "/index.html",
    "/styles.css",
    "/app.js",
    "/metrics.mjs",
    "/data/snapshot.json",
    "/data/status.json",
}


class ReportHandler(SimpleHTTPRequestHandler):
    # El registro MIME de Windows puede tratar .mjs como text/plain.
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".mjs": "application/javascript; charset=utf-8",
        ".js": "application/javascript; charset=utf-8",
        ".json": "application/json; charset=utf-8",
    }

    def do_POST(self):
        # Drenar solo cuerpos pequeños evita un reset TCP al rechazar en Windows.
        # No se interpreta ni persiste el contenido y se limita tiempo/tamaño.
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if not 0 <= length <= 4096:
            self.send_error(413)
            return
        self.connection.settimeout(1)
        try:
            self.rfile.read(length)
        except (TimeoutError, OSError):
            self.close_connection = True
            return
        self.send_error(405, "Read only")

    do_PUT = do_POST
    do_PATCH = do_POST
    do_DELETE = do_POST

    def do_GET(self):
        if urlsplit(self.path).path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if urlsplit(self.path).path not in ALLOWED:
            self.send_error(404)
            return
        super().do_GET()

    def do_HEAD(self):
        if urlsplit(self.path).path not in ALLOWED:
            self.send_error(404)
            return
        super().do_HEAD()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; connect-src 'self'; "
            "frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
        )
        super().end_headers()

    def log_message(self, format, *args):
        pass  # No registrar URLs arbitrarias ni contenido de exportaciones.


def create_server(port=8765):
    return ThreadingHTTPServer(("127.0.0.1", port), partial(ReportHandler, directory=str(WEB_ROOT)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Puerto fuera de rango")
    with create_server(args.port) as server:
        print(f"Dashboard: http://127.0.0.1:{args.port} · Ctrl+C para detener")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
