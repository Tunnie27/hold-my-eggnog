#!/usr/bin/env python3
"""
HOLD MY EGGNOG — Stateless Zero-Token-on-Sprite Control-Plane Micro-Relay.
Runs outside all Sprites as a tiny Fly Machine holding an attenuated Macaroon
scoped strictly to `--sprite eggnog-sandbox` (pinned to Checkpoint v2).
Authenticated exclusively via Sprites Custom API Connector header injection.
"""

import hmac
import http.server
import json
import os
import socketserver
import time
import urllib.error
import urllib.request

SPRITES_API_BASE = "https://api.sprites.dev"
TARGET_SPRITE = "eggnog-sandbox"
PINNED_CHECKPOINT = "v2"

RELAY_SECRET = os.environ.get("RELAY_SHARED_SECRET", "")
SPRITES_TOKEN = os.environ.get("SPRITES_SCOPED_TOKEN", "")


def call_sprites_api(method, path, timeout=25):
    url = f"{SPRITES_API_BASE}{path}"
    body = b"{}" if method == "POST" else None
    headers = {
        "Authorization": f"Bearer {SPRITES_TOKEN}",
        "Accept": "application/json",
        "User-Agent": "eggnog-ctrl-relay/1.0",
    }
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            ms = round((time.perf_counter() - t0) * 1000, 1)
            return resp.status, ms, raw
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        ms = round((time.perf_counter() - t0) * 1000, 1)
        return exc.code, ms, raw


class RelayHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _send_json(self, code, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _authorized(self):
        if not RELAY_SECRET:
            return False
        for hdr in ("X-Eggnog-Relay-Auth", "Authorization", "X-Api-Key"):
            provided = self.headers.get(hdr, "").strip()
            if not provided:
                continue
            if provided.lower().startswith("bearer "):
                provided = provided[7:].strip()
            if hmac.compare_digest(provided, RELAY_SECRET):
                return True
        return False

    def do_GET(self):
        if self.path == "/healthz":
            self._send_json(
                200,
                {
                    "ok": True,
                    "service": "eggnog-ctrl-relay",
                    "pinned_sprite": TARGET_SPRITE,
                    "pinned_checkpoint": PINNED_CHECKPOINT,
                    "token_attenuation": f"--sprite {TARGET_SPRITE}",
                },
            )
            return

        if not self._authorized():
            self._send_json(401, {"error": "unauthorized — missing Sprites Gateway connector header"})
            return

        if self.path == "/v1/sandbox/status":
            code, ms, raw = call_sprites_api("GET", f"/v1/sprites/{TARGET_SPRITE}")
            self._send_json(
                code,
                {
                    "upstream_status": code,
                    "latency_ms": ms,
                    "sprite": TARGET_SPRITE,
                    "upstream_body": raw[:1200],
                },
            )
            return

        self._send_json(404, {"error": "route not allowed"})

    def do_POST(self):
        if not self._authorized():
            self._send_json(401, {"error": "unauthorized — missing Sprites Gateway connector header"})
            return

        if self.path == "/v1/sandbox/restore":
            restore_path = f"/v1/sprites/{TARGET_SPRITE}/checkpoints/{PINNED_CHECKPOINT}/restore"
            code, ms, raw = call_sprites_api("POST", restore_path, timeout=25)
            woke_first = False
            if code >= 400 and "sprite_not_running" in raw:
                woke_first = True
                call_sprites_api("POST", f"/v1/sprites/{TARGET_SPRITE}/start", timeout=15)
                time.sleep(0.4)
                code, ms, raw = call_sprites_api("POST", restore_path, timeout=25)

            self._send_json(
                200 if code < 400 else code,
                {
                    "ok": code < 400,
                    "sprite": TARGET_SPRITE,
                    "restored_checkpoint": PINNED_CHECKPOINT,
                    "restore_ms": ms,
                    "woke_from_sleep_first": woke_first,
                    "token_scope": f"--sprite {TARGET_SPRITE} (Checkpoint {PINNED_CHECKPOINT})",
                    "upstream_status": code,
                    "upstream_excerpt": raw[:800],
                },
            )
            return

        self._send_json(404, {"error": f"only pinned checkpoint {PINNED_CHECKPOINT} restore is permitted"})


class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    ThreadedServer(("0.0.0.0", port), RelayHandler).serve_forever()
