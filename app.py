"""Backend server. To run:  python app.py"""
import json
import os
import threading
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from hospital import Hospital

BASE = os.path.dirname(os.path.abspath(__file__))
PORT = 8000
hospital = Hospital(os.path.join(BASE, "data.json"))
lock = threading.Lock()


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.join(BASE, "static"), **kwargs)

    def send_json(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        query = {k: v[0] for k, v in parse_qs(url.query).items()}
        try:
            if url.path == "/api/state":
                with lock:
                    self.send_json(hospital.state(query.get("sort", "id")))
            elif url.path == "/api/search":
                with lock:
                    self.send_json(hospital.search(query.get("mode"), query.get("q", "")))
            else:
                super().do_GET()          # HTML, CSS, JS files
        except ValueError as error:
            self.send_json({"error": str(error)}, 400)

    def do_POST(self):
        try:
            # Only accept JSON requests so other websites cannot modify data
            if self.headers.get("Content-Type") != "application/json":
                raise ValueError("Invalid request")
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length) or b"{}")
            with lock:
                if self.path == "/api/register":
                    message = hospital.register(data.get("name", ""), data.get("age"),
                                                data.get("disease", ""), data.get("priority"))
                elif self.path == "/api/revisit":
                    message = hospital.revisit(int(data.get("id")), data.get("priority"))
                elif self.path == "/api/next":
                    message = hospital.call_next()
                elif self.path == "/api/undo":
                    message = hospital.undo()
                else:
                    return self.send_json({"error": "Not found"}, 404)
            self.send_json({"message": message})
        except (ValueError, TypeError) as error:
            self.send_json({"error": str(error)}, 400)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    address = f"http://127.0.0.1:{PORT}"
    print(f"Server is running: {address}  (press Ctrl+C to stop Ctrl+C)")
    threading.Timer(1, webbrowser.open, args=[address]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
