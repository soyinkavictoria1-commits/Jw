import json, os, urllib.request
from urllib.parse import unquote
from http.server import BaseHTTPRequestHandler

KEY = os.environ.get("GEMINI_API_KEY")
CODE = os.environ.get("APP_CODE")  # a password you choose, so strangers can't use your key


class handler(BaseHTTPRequestHandler):
    def send(self, data, code=200):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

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
                json.dumps({"contents": turns}).encode(),
                {"x-goog-api-key": KEY, "content-type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                out = json.load(r)
            parts = out["candidates"][0]["content"]["parts"]
            self.send({"text": "".join(p.get("text", "") for p in parts)})
        except Exception as err:
            print(err)
            self.send({}, 500)
