"""
PSG College of Technology — Department of Computer Science & Engineering
Digital Knowledge Hub & Academic Portal
Production-Grade Local Backend Server (Zero external dependencies)
"""

import http.server
import socketserver
import os
import json
import re
import urllib.parse
from datetime import datetime

PORT = int(os.environ.get('PORT', 5173))
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class PSGTechRequestHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    # A browser that closes a connection early (video seek, tab closed, page reload) is normal.
    # Ignore it instead of printing a traceback.
    def handle(self):
        try:
            super().handle()
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            pass

    def end_headers(self):
        self.send_header('Accept-Ranges', 'bytes')   # tells the browser it may seek inside videos
        super().end_headers()

    def serve_range(self):
        """HTTP Range support (needed for <video> playback and seeking). Returns True if handled."""
        rng = self.headers.get('Range')
        if not rng:
            return False
        path = self.translate_path(urllib.parse.urlparse(self.path).path)
        m = re.match(r'bytes=(\d*)-(\d*)$', rng.strip())
        if not m or not os.path.isfile(path):
            return False
        size = os.path.getsize(path)
        first, last = m.groups()
        if first == '':                                   # "bytes=-500" = last 500 bytes
            start, end = max(size - int(last or 0), 0), size - 1
        else:
            start, end = int(first), (int(last) if last else size - 1)
        end = min(end, size - 1)
        if start > end or start >= size:
            self.send_response(416)
            self.send_header('Content-Range', f'bytes */{size}')
            self.end_headers()
            return True
        self.send_response(206)
        self.send_header('Content-Type', self.guess_type(path))
        self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        self.send_header('Content-Length', str(end - start + 1))
        self.end_headers()
        with open(path, 'rb') as f:
            f.seek(start)
            remaining = end - start + 1
            while remaining > 0:
                chunk = f.read(min(64 * 1024, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)
        return True

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        # REST API endpoints
        if path == '/api/health':
            self.send_json_response({
                "status": "healthy",
                "department": "Computer Science & Engineering",
                "institution": "PSG College of Technology, Coimbatore",
                "academic_year": "2025-2026 / 2026-2027",
                "version": "2.4.0-Production",
                "timestamp": datetime.now().isoformat()
            })
            return

        elif path == '/api/faculty':
            fac_path = os.path.join(BASE_DIR, 'data', 'faculty.json')
            if os.path.exists(fac_path):
                with open(fac_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.send_json_response(data)
            else:
                self.send_json_response({"error": "faculty.json not found"}, 404)
            return

        elif path == '/api/activities':
            act_path = os.path.join(BASE_DIR, 'data', 'activities.json')
            if os.path.exists(act_path):
                with open(act_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.send_json_response(data)
            else:
                self.send_json_response({"error": "activities.json not found"}, 404)
            return

        elif path == '/api/library':
            lib_path = os.path.join(BASE_DIR, 'data', 'library.json')
            if os.path.exists(lib_path):
                with open(lib_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self.send_json_response(data)
            else:
                self.send_json_response({"error": "library.json not found"}, 404)
            return

        # Static files (with Range support for videos)
        if self.serve_range():
            return
        return super().do_GET()

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(length) if length > 0 else b'{}'
        
        try:
            body = json.loads(post_data.decode('utf-8'))
        except Exception:
            body = {}

        if path == '/api/enquiry':
            ref_id = f"PSG-CSE-ADM-2026-{datetime.now().strftime('%f')[:4]}"
            self.send_json_response({
                "status": "success",
                "reference_id": ref_id,
                "applicant": body.get("name", "Applicant"),
                "program": body.get("program", "B.E. Computer Science and Engineering"),
                "message": "Online enquiry recorded with Department Admissions Committee."
            })
            return

        elif path == '/api/alumni/register':
            pass_id = f"PSG-ALUM-2026-{datetime.now().strftime('%f')[:4]}"
            self.send_json_response({
                "status": "success",
                "membership_id": pass_id,
                "member_name": body.get("name", "Alumnus"),
                "batch": body.get("batch", "2024"),
                "message": "Registered in PSG Tech CSE Global Alumni Association."
            })
            return

        self.send_json_response({"error": "Unknown API endpoint"}, 404)

    def send_json_response(self, data, code=200):
        body = json.dumps(data, indent=2).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()

def main():
    os.chdir(BASE_DIR)
    # Threaded: one slow or aborted video download no longer blocks the rest of the page
    http.server.ThreadingHTTPServer.daemon_threads = True
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer(("", PORT), PSGTechRequestHandler) as httpd:
        print("=" * 70)
        print("PSG Tech Department of Computer Science & Engineering")
        print("Digital Knowledge Hub & Academic Portal Server")
        print(f"Local Server running at: http://localhost:{PORT}")
        print(f"Serving files from: {BASE_DIR}")
        print("API Endpoints: /api/health, /api/faculty, /api/activities, /api/library")
        print("=" * 70)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")

if __name__ == '__main__':
    main()