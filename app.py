"""Hi team: a one-file page that says which pod answered and how you got here. Python standard library only."""
import html, json, os, socket, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

POD = os.environ.get("HOSTNAME", socket.gethostname())
try:
    NS = open("/var/run/secrets/kubernetes.io/serviceaccount/namespace").read().strip()
except OSError:
    NS = "-"

def pod_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]; s.close(); return ip
    except OSError:
        try: return socket.gethostbyname(POD)
        except OSError: return "-"

POD_IP = pod_ip()
LOGO = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "qds.png"), "rb").read()
EGRESS = {"ip": "checking...", "at": 0}
HITS = {"n": 0}

def egress_loop():
    while True:
        try:
            with urllib.request.urlopen("https://api.ipify.org", timeout=3) as r:
                EGRESS["ip"] = r.read().decode().strip()
        except Exception:
            EGRESS["ip"] = "no way out (egress blocked?)"
        EGRESS["at"] = time.time(); time.sleep(60)

threading.Thread(target=egress_loop, daemon=True).start()

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hi team</title><style>
body{margin:0;min-height:100vh;display:grid;place-items:center;background:#003767;color:#fff;font:18px/1.5 system-ui,sans-serif}
main{width:min(92vw,720px);text-align:center}img{height:72px;margin-bottom:24px}
h1{font-size:clamp(40px,8vw,72px);margin:0 0 8px}p.lead{font-size:22px;margin:0 0 32px;color:#cfe3f5}
table{width:100%;border-collapse:collapse;text-align:left;background:rgba(255,255,255,.06);border-radius:14px;overflow:hidden}
th,td{padding:14px 18px;border-bottom:1px solid rgba(255,255,255,.12)}th{font-weight:500;color:#cfe3f5;width:44%}
td{font-family:ui-monospace,Menlo,monospace;color:#ffd166;overflow-wrap:anywhere}tr:last-child th,tr:last-child td{border:0}
small{display:block;margin-top:20px;color:#9fbfdc}</style></head><body><main>
<img src="/qds.png" alt="QDS"><h1>Hi team</h1><p class="lead">You just made it all the way to a pod on OpenShift.</p>
<table>
<tr><th>Pod that answered</th><td>{pod}</td></tr>
<tr><th>Pod IP</th><td>{pod_ip}</td></tr>
<tr><th>Project</th><td>{ns}</td></tr>
<tr><th>Your IP (from the router)</th><td>{client}</td></tr>
<tr><th>Who connected to the pod</th><td>{peer}</td></tr>
<tr><th>Public IP when this pod goes out</th><td>{egress}</td></tr>
<tr><th>Requests to this pod</th><td>{hits}</td></tr>
</table><small>Scale to 3 pods and open this in a private window to meet the others.</small></main></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/qds.png":
            return self.send(200, LOGO, "image/png")
        if self.path in ("/healthz", "/readyz"):
            return self.send(200, b"ok", "text/plain")
        HITS["n"] += 1
        xff = self.headers.get("X-Forwarded-For", "")
        info = {"pod": POD, "pod_ip": POD_IP, "ns": NS, "client": xff.split(",")[0].strip() or "(no router: direct)",
                "peer": self.client_address[0], "egress": EGRESS["ip"], "hits": HITS["n"]}
        if self.path == "/json":
            return self.send(200, json.dumps(info).encode(), "application/json")
        body = PAGE
        for k, v in info.items():
            body = body.replace("{" + k + "}", html.escape(str(v)))
        self.send(200, body.encode(), "text/html; charset=utf-8")
    def send(self, code, body, ctype):
        self.send_response(code); self.send_header("Content-Type", ctype); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self, fmt, *a):
        print("%s %s" % (self.headers.get("X-Forwarded-For", self.client_address[0]), fmt % a), flush=True)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print("Hi team: listening on :%d as %s (%s)" % (port, POD, POD_IP), flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
