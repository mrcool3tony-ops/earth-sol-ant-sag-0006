import http.server, socketserver, json, os, datetime, base64, urllib.request

PORT = int(os.environ.get("PORT", 8080))
OLLAMA_URL = "http://127.0.0.1" + ":11434/api/generate"

os.makedirs("storage", exist_ok=True)
os.makedirs("logs", exist_ok=True)

def ask_ollama(prompt, model="llama3.2"):
    try:
        req = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps({"model": model, "prompt": prompt, "stream": False}).encode(),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=4) as resp:
            return json.loads(resp.read().decode()).get("response", "No output")
    except Exception:
        return f"[Edge Cloud Node Mode] Processed query: {prompt}"

class SannCloudHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            files = os.listdir('storage')
            env_mode = "RENDER PUBLIC GATEWAY" if os.environ.get("RENDER") else "LOCAL DESKTOP NODE (0% CLOUD)"
            data = {
                "node_id": "EARTH-SOL-ANT-SAG-0006",
                "host": env_mode,
                "cloud_dependency": "0.00% (Local) / Public Demo",
                "status": "ONLINE",
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "storage_count": len(files),
                "latest_files": sorted(files)[-5:]
            }
            self.wfile.write(json.dumps(data).encode())
        elif self.path == "/api/env-check":
            self.send_response(200)
            self.send_header("Content-type", "application/json")
            self.end_headers()
            keys = {k: len(v.strip()) for k, v in os.environ.items() if "PAYPAL" in k.upper()}
            self.wfile.write(json.dumps(keys).encode())
        else:
            super().do_GET()

    def do_POST(self):
        content_len = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_len).decode('utf-8')
        payload = json.loads(body) if body else {}

        if self.path == '/api/alpha5':
            res = {"bot": "Alpha 5", "mode": "Fast Edge", "reply": f"Quick routing OK: {payload.get('task', 'ping')}"}
        elif self.path == '/api/alpha6':
            reply = ask_ollama(payload.get('task', 'System diagnostics'))
            res = {"bot": "Alpha 6", "mode": "Reasoning Core", "reply": reply}
        elif self.path == '/api/storage':
            fname = f"storage/node_{int(datetime.datetime.now().timestamp())}.json"
            with open(fname, 'w') as f:
                json.dump(payload, f)
            res = {"storage": "SAVED", "file": fname}
        elif self.path == '/api/cctv':
            img_data = payload.get('image', '').split(',')[-1]
            fname = f"storage/cam_{int(datetime.datetime.now().timestamp())}.png"
            with open(fname, 'wb') as f:
                f.write(base64.b64decode(img_data))
            res = {"cctv": "SNAPSHOT_CAPTURED", "file": fname}
        else:
            res = {"error": "Unknown route"}

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(res).encode())

print(f"[SANN EDGE CLOUD] Listening on 0.0.0.0:{PORT}")
with socketserver.TCPServer(("0.0.0.0", PORT), SannCloudHandler) as httpd:
    httpd.serve_forever()
