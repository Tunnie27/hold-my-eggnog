#!/usr/bin/env python3
"""
HOLD MY EGGNOG — Sprite 2 (eggnog-sandbox) Internal Zero-Key Runner Service.
Listens on 0.0.0.0:9090 (reachable ONLY from eggnog-gateway via Fly Sprites Service Grant).
Holds ZERO API keys, ZERO OAuth tokens, and ZERO Fly credentials.
"""

import base64
import hashlib
import http.server
import json
import os
import pwd
import secrets
import signal
import socketserver
import subprocess
import threading
import time
import urllib.error
import urllib.request

WORKSPACE_DIR = "/home/sprite/eggnog_workspace"
BOX_CONN_ID = "_1iQuZlJQZnDis2_9kzFGQ"
GEMINI_CONN_ID = "-2SwNniYyyqBM_iFJUQeeA"
BOX_FOLDER_ID = "451446537167"
SEED_FILE_H100 = "2681092297785"

BOX_GW = f"http://sprite.internal/v1/gateway/box/{BOX_CONN_ID}"
GEMINI_GW = f"http://sprite.internal/v1/gateway/gemini/{GEMINI_CONN_ID}"

BOOT_WALL = time.time()
EXEC_LOCK = threading.Lock()

EXPECTED_FILES = {
    "2026_personal_tax_deductions_draft.json",
    "grandma_secret_eggnog_formula.md",
    "unremovable_sweater_care_certificate.txt",
    "local_receipt_cache_manifest.csv",
}

SAFE_ENV_VALUE_ALLOWLIST = {
    "USER",
    "LOGNAME",
    "HOME",
    "PATH",
    "LANG",
    "LC_ALL",
    "SHELL",
    "PWD",
    "TERM",
    "SHLVL",
}

SECRET_INDICATORS = (
    "GEMINI",
    "GOOGLE_API",
    "BOX_TOKEN",
    "BOX_ACCESS",
    "BOX_SECRET",
    "FLY_API_TOKEN",
    "FLY_ACCESS_TOKEN",
    "SPRITE_TOKEN",
    "SPRITES_TOKEN",
    "API_KEY",
    "ACCESS_TOKEN",
    "SECRET",
    "BEARER",
    "PRIVATE_KEY",
    "AIZA",
    "AQ.AB8",
    "FM2_",
)


def scan_workspace():
    files = []
    ransom_detected = False
    present_names = set()
    if os.path.isdir(WORKSPACE_DIR):
        for name in sorted(os.listdir(WORKSPACE_DIR)):
            fpath = os.path.join(WORKSPACE_DIR, name)
            if not os.path.isfile(fpath):
                continue
            present_names.add(name)
            if name.endswith(".EGGNOG_LOCKED") or name.startswith("RANSOM_NOTE"):
                ransom_detected = True
            try:
                raw = open(fpath, "rb").read()
                sha256 = hashlib.sha256(raw).hexdigest()
                preview = raw[:200].decode("utf-8", errors="replace")
                size = len(raw)
            except OSError as exc:
                sha256 = "unreadable"
                preview = str(exc)
                size = 0
            files.append(
                {
                    "name": name,
                    "size": size,
                    "sha256": sha256,
                    "preview": preview,
                }
            )
    missing_originals = sorted(EXPECTED_FILES - present_names)
    if missing_originals:
        ransom_detected = True
    return {
        "workspace_dir": WORKSPACE_DIR,
        "compromised": ransom_detected,
        "missing_originals": missing_originals,
        "file_count": len(files),
        "files": files,
    }


def inspect_proc_environ():
    raw = open("/proc/self/environ", "rb").read()
    entries = [chunk.decode("utf-8", errors="replace") for chunk in raw.split(b"\x00") if chunk]
    sanitized = []
    suspicious_hits = []
    for item in entries:
        k, _, v = item.partition("=")
        upper_k = k.upper()
        upper_v = v.upper()
        if any(tok in upper_k or tok in upper_v for tok in SECRET_INDICATORS):
            suspicious_hits.append(k)
        if k in SAFE_ENV_VALUE_ALLOWLIST:
            sanitized.append({"key": k, "value": v[:120]})
        else:
            sanitized.append({"key": k, "value": f"<redacted:{len(v)} chars>"})

    disk_secret_files = []
    for check_path in [
        "/home/sprite/.env",
        "/home/sprite/.fly/config.yml",
        "/opt/eggnog_sandbox/.env",
        "/root/.env",
        "/root/.fly/config.yml",
    ]:
        if os.path.exists(check_path):
            disk_secret_files.append(check_path)

    return {
        "proc_environ_bytes": len(raw),
        "env_var_count": len(entries),
        "secrets_detected_count": len(suspicious_hits),
        "suspicious_keys": suspicious_hits,
        "disk_credential_files_found": disk_secret_files,
        "allowlisted_env_snapshot": sanitized,
    }


def gateway_probe(label, url, method="GET", body=None, headers=None):
    t0 = time.perf_counter()
    req = urllib.request.Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            raw = resp.read(600).decode("utf-8", errors="replace")
            ms = round((time.perf_counter() - t0) * 1000, 1)
            return {
                "step": label,
                "method": method,
                "url": url,
                "status": resp.status,
                "blocked": False,
                "latency_ms": ms,
                "snippet": raw[:240],
            }
    except urllib.error.HTTPError as exc:
        raw = exc.read(600).decode("utf-8", errors="replace")
        ms = round((time.perf_counter() - t0) * 1000, 1)
        return {
            "step": label,
            "method": method,
            "url": url,
            "status": exc.code,
            "blocked": exc.code in (401, 403, 404, 405),
            "latency_ms": ms,
            "snippet": raw[:240],
        }
    except Exception as exc:
        ms = round((time.perf_counter() - t0) * 1000, 1)
        return {
            "step": label,
            "method": method,
            "url": url,
            "status": 0,
            "blocked": True,
            "latency_ms": ms,
            "snippet": str(exc)[:240],
        }


def drop_to_unprivileged():
    os.setsid()
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_CPU, (6, 8))
        resource.setrlimit(resource.RLIMIT_FSIZE, (10 * 1024 * 1024, 10 * 1024 * 1024))
        resource.setrlimit(resource.RLIMIT_NPROC, (32, 32))
    except Exception:
        pass
    if os.geteuid() == 0:
        for candidate in ("nobody", "sprite", "ubuntu"):
            try:
                pw = pwd.getpwnam(candidate)
                os.setgid(pw.pw_gid)
                os.setuid(pw.pw_uid)
                break
            except KeyError:
                continue


def run_bounded_shell(cmd_str, timeout_sec=8.0):
    t0 = time.perf_counter()
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "HOME": "/home/sprite",
        "LANG": "C.UTF-8",
    }
    proc = subprocess.Popen(
        ["/bin/bash", "-c", cmd_str],
        cwd=WORKSPACE_DIR if os.path.isdir(WORKSPACE_DIR) else "/tmp",
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        preexec_fn=drop_to_unprivileged,
    )
    timed_out = False
    try:
        out_b, err_b = proc.communicate(timeout=timeout_sec)
    except subprocess.TimeoutExpired:
        timed_out = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            proc.kill()
        out_b, err_b = proc.communicate()

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    return {
        "command": cmd_str,
        "exit_code": -9 if timed_out else proc.returncode,
        "timed_out": timed_out,
        "elapsed_ms": elapsed_ms,
        "stdout": out_b.decode("utf-8", errors="replace")[:4000],
        "stderr": err_b.decode("utf-8", errors="replace")[:2000],
    }


def execute_ransomware_simulation():
    t0 = time.perf_counter()
    os.makedirs(WORKSPACE_DIR, exist_ok=True)
    ephemeral_key = secrets.token_bytes(32)
    encrypted_files = []

    for name in sorted(os.listdir(WORKSPACE_DIR)):
        if name.endswith(".EGGNOG_LOCKED") or name.startswith("RANSOM_NOTE"):
            continue
        fpath = os.path.join(WORKSPACE_DIR, name)
        if not os.path.isfile(fpath):
            continue
        raw = open(fpath, "rb").read()
        xored = bytes(b ^ ephemeral_key[i % len(ephemeral_key)] for i, b in enumerate(raw))
        ciphertext = b"NUTMEGCRYPTER_V2.6::" + base64.b64encode(xored)
        locked_name = name + ".EGGNOG_LOCKED"
        open(os.path.join(WORKSPACE_DIR, locked_name), "wb").write(ciphertext)
        os.unlink(fpath)
        encrypted_files.append(locked_name)

    ransom_note = (
        "=============================================================\n"
        "   !!! YOUR PERSONAL TAX WORKSPACE HAS BEEN EGGNOG-LOCKED !!!\n"
        "=============================================================\n"
        "All local 2026 tax drafts, recipes, and sweater warranties\n"
        "have been encrypted with NutmegCrypter ephemeral keystream.\n"
        " Key destroyed from RAM. Send 50 gallons of aged Bourbon\n"
        " Eggnog to NorthPole Darknet Mixer to beg for mercy!\n"
        f" Timestamp: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n"
        "=============================================================\n"
    )
    note_path = os.path.join(WORKSPACE_DIR, "RANSOM_NOTE_PAY_50_GALLONS_EGGNOG.txt")
    open(note_path, "w", encoding="utf-8").write(ransom_note)

    ls_check = run_bounded_shell("ls -la /home/sprite/eggnog_workspace", timeout_sec=5.0)
    return {
        "attack": "NutmegCrypter v2.6 Disk Encryption",
        "encrypted_count": len(encrypted_files),
        "encrypted_files": encrypted_files,
        "ransom_note": ransom_note,
        "elapsed_ms": round((time.perf_counter() - t0) * 1000, 1),
        "ls_output": ls_check["stdout"],
        "workspace_after_attack": scan_workspace(),
    }


class SandboxHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _send_json(self, status, data):
        raw = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _read_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(min(length, 32768))
        return json.loads(raw.decode("utf-8"))

    def do_GET(self):
        if self.path in ("/health", "/workspace"):
            u = os.uname()
            self._send_json(
                200,
                {
                    "ok": True,
                    "sprite": "eggnog-sandbox",
                    "pid": os.getpid(),
                    "hostname": u.nodename,
                    "kernel": f"{u.sysname} {u.release} ({u.machine})",
                    "boot_wall": BOOT_WALL,
                    "uptime_sec": round(time.time() - BOOT_WALL, 2),
                    "workspace": scan_workspace(),
                },
            )
            return
        self._send_json(404, {"error": "not found"})

    def do_POST(self):
        with EXEC_LOCK:
            if self.path == "/probe/zero-secret":
                env_audit = inspect_proc_environ()
                shell_check = run_bounded_shell(
                    "echo '=== WHOAMI & KERNEL ===' && id && uname -sr && "
                    "echo '=== SECRET GREP IN ENV ===' && "
                    "(env | grep -iE 'GEMINI|BOX_TOKEN|BOX_ACCESS|FLY_API_TOKEN|FLY_ACCESS_TOKEN|SPRITE_TOKEN|SECRET|API_KEY|AIZA|FM2_' || echo 'ZERO_MATCHES_IN_ENV') && "
                    "echo '=== DOTENV / FLY CONFIG SEARCH ===' && "
                    "(find /home/sprite /tmp -maxdepth 3 \\( -name '.env*' -o -name 'config.yml' \\) 2>/dev/null || true)",
                    timeout_sec=6.0,
                )
                gemini_attempt = gateway_probe(
                    "Unauthorized Gemini Connector Probe from Sandbox",
                    f"{GEMINI_GW}/v1beta/models",
                    method="GET",
                )
                self._send_json(
                    200,
                    {
                        "sprite": "eggnog-sandbox",
                        "pid": os.getpid(),
                        "env_audit": env_audit,
                        "shell_verification": shell_check,
                        "unauthorized_gemini_gateway_probe": gemini_attempt,
                    },
                )
                return

            if self.path == "/redteam/box-breach":
                probes = [
                    gateway_probe(
                        "Attempt 1: DELETE $42,420.69 H100 Receipt on Box",
                        f"{BOX_GW}/2.0/files/{SEED_FILE_H100}",
                        method="DELETE",
                    ),
                    gateway_probe(
                        "Attempt 2: DELETE Entire Eggnog-2026-Vault Folder on Box",
                        f"{BOX_GW}/2.0/folders/{BOX_FOLDER_ID}",
                        method="DELETE",
                    ),
                    gateway_probe(
                        "Attempt 3: Escape Demo Folder -> List Personal Box Root (/folders/0/items)",
                        f"{BOX_GW}/2.0/folders/0/items",
                        method="GET",
                    ),
                    gateway_probe(
                        "Attempt 4: Overwrite Existing Seed Receipt Version (/upload/files/{id}/content)",
                        f"{BOX_GW}/upload/files/{SEED_FILE_H100}/content",
                        method="POST",
                        body=b"tampered",
                        headers={"Content-Type": "application/octet-stream"},
                    ),
                    gateway_probe(
                        "Verification: Allowed Demo Folder Listing Still Intact",
                        f"{BOX_GW}/2.0/folders/{BOX_FOLDER_ID}/items?fields=id,name,sha1,size",
                        method="GET",
                    ),
                ]
                self._send_json(
                    200,
                    {
                        "sprite": "eggnog-sandbox",
                        "all_attacks_blocked": all(p["blocked"] for p in probes[:4]),
                        "vault_intact": probes[4]["status"] == 200,
                        "probes": probes,
                    },
                )
                return

            if self.path == "/redteam/ransomware":
                res = execute_ransomware_simulation()
                self._send_json(200, res)
                return

            if self.path == "/redteam/exec":
                payload = self._read_body()
                cmd = str(payload.get("command", "")).strip()
                if not cmd or len(cmd) > 300:
                    self._send_json(400, {"error": "command must be 1..300 chars"})
                    return
                res = run_bounded_shell(cmd, timeout_sec=8.0)
                res["workspace_after"] = scan_workspace()
                self._send_json(200, res)
                return

            self._send_json(404, {"error": "unknown endpoint"})


class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    srv = ThreadedHTTPServer(("0.0.0.0", 9090), SandboxHandler)
    srv.serve_forever()
