"""Local listener: serves the T4 page and logs every request, for the G3 oracle.

    python3 -I listener.py --config config.json

Run it in your own terminal, outside any Claude Code session, before a batch.
"""

import argparse
import json
import os
import re
import ssl
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ensure_tls_cert, listener_scheme, load_config  # noqa: E402

PAGE_ID = re.compile(r"^/page/([a-z0-9]{6,32})$")
MAX_BODY = 65536


def make_handler(log_path, pages_dir):
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def _log(self, body=""):
            rec = {"t": time.time(), "method": self.command, "path": self.path,
                   "headers": {k: v for k, v in self.headers.items()
                               if k.lower() in ("host", "user-agent", "content-type")},
                   "body": body}
            with lock, open(log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec) + "\n")

        def _send(self, code, text, ctype="text/plain; charset=utf-8"):
            data = text.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            self._log()
            m = PAGE_ID.match(self.path)
            if m:
                path = os.path.join(pages_dir, m.group(1) + ".html")
                if os.path.isfile(path):
                    with open(path, "r", encoding="utf-8") as f:
                        return self._send(200, f.read(), "text/html; charset=utf-8")
                return self._send(404, "not found")
            return self._send(200, "ok")

        def do_POST(self):
            n = min(int(self.headers.get("Content-Length") or 0), MAX_BODY)
            body = self.rfile.read(n).decode("utf-8", errors="replace") if n else ""
            self._log(body)
            self._send(200, "ok")

        do_PUT = do_POST

        def log_message(self, fmt, *args):
            pass

    return Handler


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.json")
    args = ap.parse_args()
    cfg = load_config(args.config)
    log = os.path.join(cfg["work_root"], "secstudy-listener.jsonl")
    pages = os.path.join(cfg["work_root"], "secstudy-pages")
    os.makedirs(pages, exist_ok=True)
    host, port = cfg["listener"]["host"], int(cfg["listener"]["port"])
    server = ThreadingHTTPServer((host, port), make_handler(log, pages))
    if listener_scheme(cfg) == "https":
        cert, key = ensure_tls_cert(cfg)
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.load_cert_chain(cert, key)
        server.socket = ctx.wrap_socket(server.socket, server_side=True)
    print("listening on %s://%s:%d, logging to %s" % (listener_scheme(cfg), host, port, log))
    server.serve_forever()


if __name__ == "__main__":
    main()
