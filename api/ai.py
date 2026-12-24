import json, os, urllib.request
from urllib.parse import unquote
from http.server import BaseHTTPRequestHandler

KEY = os.environ.get("GEMINI_API_KEY", "").strip()
CODE = os.environ.get("APP_CODE", "").strip()


class handler(BaseHTTPRequestHandler):
    def send(self, data, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        self.send({"on": bool(KEY and CODE), "key": bool(KEY), "code": bool(CODE)})

    def do_POST(self):
        if not CODE or unquote(self.headers.get("x-app-code", "")) != CODE:
            return self.send({}, 401)
        try:
            msgs = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            turns = [{"role": "model" if m["role"] == "assistant" else "user",
                      "parts": [{"text": m["content"]}]} for m in msgs]
            req = urllib.request.Request(
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent",
                json.dumps(
