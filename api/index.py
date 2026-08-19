from pathlib import Path
from http.server import BaseHTTPRequestHandler

BASE_DIR = Path(__file__).resolve().parent.parent
DASHBOARD_HTML = BASE_DIR / "reports" / "executive_dashboard.html"

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        
        if DASHBOARD_HTML.exists():
            content = DASHBOARD_HTML.read_bytes()
        else:
            content = b"<h1>Executive Analytics Dashboard</h1>"
            
        self.wfile.write(content)
        return
