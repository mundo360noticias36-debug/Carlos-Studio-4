import os
from http.server import BaseHTTPRequestHandler, HTTPServer

class Studio(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(
            "<h1>Carlos Studio 4.0</h1>"
            "<p>Servidor de prueba activo.</p>".encode("utf-8")
        )

HTTPServer(
    ("0.0.0.0", int(os.environ.get("PORT", 10000))),
    Studio
).serve_forever()
