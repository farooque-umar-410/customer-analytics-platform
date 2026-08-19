"""
Vercel & Python Web Server Entrypoint
Serves the executive customer analytics dashboard.
"""

from pathlib import Path
from http.server import HTTPServer, SimpleHTTPRequestHandler
import sys

BASE_DIR = Path(__file__).resolve().parent
DASHBOARD_HTML = BASE_DIR / "reports" / "executive_dashboard.html"

# WSGI application callable for Vercel Python runtime
def app(environ, start_response):
    if DASHBOARD_HTML.exists():
        content = DASHBOARD_HTML.read_bytes()
    else:
        content = b"<h1>Executive Analytics Dashboard</h1><p>Running pipeline...</p>"

    start_response("200 OK", [
        ("Content-Type", "text/html; charset=utf-8"),
        ("Content-Length", str(len(content)))
    ])
    return [content]

# Standard entrypoint for local execution
if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Starting server at http://localhost:{port}")
    server = HTTPServer(("0.0.0.0", port), SimpleHTTPRequestHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
