# redirect_server.py
from http.server import BaseHTTPRequestHandler, HTTPServer

REDIRECT_URL = "https://duckduckgo.com"

class RedirectHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(302)
        self.send_header('Location', REDIRECT_URL)
        self.end_headers()

    def log_message(self, format, *args):
        pass  # silence logs

if __name__ == "__main__":
    server_address = ('', 80)
    httpd = HTTPServer(server_address, RedirectHandler)
    print(f"Redirect server running. Redirecting all to {REDIRECT_URL}")
    httpd.serve_forever()
