"""Local HTTP server for the interactive 1:1 Shanghai Lujiazui 3D & 118F Observation Deck HTML Viewer."""
import functools
import http.server
import os
import socketserver
import webbrowser

DIR = os.path.dirname(os.path.abspath(__file__))
PORT = 8765

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        super().end_headers()

if __name__ == "__main__":
    handler = functools.partial(QuietHandler, directory=DIR)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
        url = f"http://127.0.0.1:{PORT}/index.html"
        print(f"Shanghai 1:1 3D & 118F Viewer running at: {url}")
        try:
            webbrowser.open(url)
        except Exception:
            pass
        httpd.serve_forever()
