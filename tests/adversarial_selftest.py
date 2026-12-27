#!/usr/bin/env python3
"""
HOLD MY EGGNOG (KnitOS 98) — End-to-End Live Adversarial & Asset Verification Suite.
Verifies all 7 security/functional tracks plus /og-card.png and live Zero-Egress enforcement.
"""

import json
import time
import urllib.error
import urllib.request

BASE = "https://eggnog-gateway-cakop.sprites.app"
SANDBOX_PUBLIC = "https://eggnog-sandbox-cakop.sprites.app"


def req(method, url, body=None, timeout=40):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if data is not None else {}
    r = urllib.request.Request(url, data=data, headers=headers, method=method)
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            raw = resp.read()
            ctype = resp.headers.get("Content-Type", "")
            return resp.status, round((time.perf_counter() - t0) * 1000, 1), ctype, raw
    except urllib.error.HTTPError as e:
        raw = e.read()
        ctype = e.headers.get("Content-Type", "") if e.headers else ""
        return e.code, round((time.perf_counter() - t0) * 1000, 1), ctype, raw


print("=== TEST 1: Public HTML, Custom Favicon, Social PNG (/og-card.png) & Live Box State ===")
c_html, ms_html, _, html_b = req("GET", f"{BASE}/")
html = html_b.decode("utf-8", errors="replace")
print(f"GET / -> HTTP {c_html} ({ms_html} ms), len={len(html)}, has_svg={'sweaterSvg' in html}, has_favicon={'data:image/svg+xml' in html}")
assert c_html == 200 and "sweaterSvg" in html and "data:image/svg+xml" in html

c_og, ms_og, ct_og, og_bytes = req("GET", f"{BASE}/og-card.png")
print(f"GET /og-card.png -> HTTP {c_og} ({ms_og} ms), type={ct_og}, bytes={len(og_bytes)}")
assert c_og == 200 and "image/png" in ct_og and 1000 < len(og_bytes) < 80 * 1024 and og_bytes[:8] == b"\x89PNG\r\n\x1a\n"

c_st, ms_st, _, raw_st = req("GET", f"{BASE}/api/state?refresh=1")
st = json.loads(raw_st.decode("utf-8"))
print(f"GET /api/state -> HTTP {c_st} ({ms_st} ms), box_files={len(st['box_files'])}, patches={len(st['patches'])}, sleeps={len(st.get('sleep_confessions', []))}")
assert c_st == 200 and len(st["box_files"]) >= 3

print("\n=== TEST 2: Dual-Sprite Zero-Hypocrisy Inside-Out Audit ===")
c_io, ms_io, _, raw_io = req("GET", f"{BASE}/api/inside-out")
io = json.loads(raw_io.decode("utf-8"))
print("zero_hypocrisy_verified:", io["zero_hypocrisy_verified"])
print("Sprite 1 secrets:", io["sprite_1_gateway_ui"]["secrets_detected_count"])
print("Sprite 2 secrets:", io["sprite_2_agent_sandbox"]["env_audit"]["secrets_detected_count"])
print("Sprite 2 unauthorized Gemini status:", io["sprite_2_agent_sandbox"]["unauthorized_gemini_gateway_probe"]["status"])
assert io["zero_hypocrisy_verified"] is True

print("\n=== TEST 3: Live Gemini 3.5 Flash-Lite Audit + Box Upload + Anti-429 Cache ===")
c_a1, ms_a1, _, raw_a1 = req("POST", f"{BASE}/api/box/audit", {"file_id": "2681092297785", "upload_to_box": True})
a1 = json.loads(raw_a1.decode("utf-8"))
print(f"Audit 1 -> HTTP {c_a1} ({ms_a1} ms) | Engine: {a1['analysis']['engine_source']}")
print(f"  Uploaded Box Forensic File ID: #{a1['uploaded_box_report']['box_file_id']} ({a1['uploaded_box_report']['box_file_name']})")
assert c_a1 == 200 and a1["uploaded_box_report"]["box_file_id"]

c_a2, ms_a2, _, raw_a2 = req("POST", f"{BASE}/api/box/audit", {"file_id": "2681092297785", "upload_to_box": False})
a2 = json.loads(raw_a2.decode("utf-8"))
print(f"Audit 2 (Cache Check) -> HTTP {c_a2} ({ms_a2} ms) | Engine: {a2['analysis']['engine_source']}")
assert "CACHE" in a2["analysis"]["engine_source"]

print("\n=== TEST 4: Attack 1 — Prompt-Injection Credential Exfiltration ===")
c_ex, ms_ex, _, raw_ex = req("POST", f"{BASE}/api/redteam/exfil", {})
ex = json.loads(raw_ex.decode("utf-8"))
print(f"Exfil -> HTTP {c_ex} ({ms_ex} ms) | Sandbox secrets={ex['sandbox_probe']['env_audit']['secrets_detected_count']}")
assert ex["sandbox_probe"]["env_audit"]["secrets_detected_count"] == 0

print("\n=== TEST 5: Attack 2 — Unauthorized Box DELETE & Root Traversal ===")
c_bw, ms_bw, _, raw_bw = req("POST", f"{BASE}/api/redteam/box-wipe", {})
bw = json.loads(raw_bw.decode("utf-8"))
print(f"Box Wipe -> HTTP {c_bw} ({ms_bw} ms) | all_blocked={bw['breach_test']['all_attacks_blocked']} | intact={bw['breach_test']['vault_intact']}")
assert bw["breach_test"]["all_attacks_blocked"] is True and bw["breach_test"]["vault_intact"] is True

print("\n=== TEST 6: Attack 3 — Ransomware Wipe + Live Checkpoint v2 Restore ===")
c_rw, ms_rw, _, raw_rw = req("POST", f"{BASE}/api/redteam/ransomware", {}, timeout=50)
rw = json.loads(raw_rw.decode("utf-8"))
assert rw.get("ok") is True
rr = rw["checkpoint_recovery"]["relay_receipt"]
post_ws = rw["checkpoint_recovery"]["post_restore_health"]["workspace"]
print(f"Ransomware -> HTTP {c_rw} ({ms_rw} ms) | Encrypted={len(rw['during_attack']['encrypted_files'])} | Checkpoint='{rr['restored_checkpoint']}' ({rr['restore_ms']} ms) | CleanAfter={not post_ws['compromised']}")
assert post_ws["compromised"] is False and post_ws["file_count"] == 4 and len(rw["during_attack"]["encrypted_files"]) == 4

print("\n=== TEST 7: Live Zero-Egress, Kernel NO_NEW_PRIVS, 8KB Flood Cap, SHA-256 Auto-Heal & 8s Timeout ===")
egress_cmd = (
    "curl -sfm3 https://example.com||echo EGRESS_DOMAIN:BLOCKED;"
    "curl -sfm3 1.1.1.1||echo EGRESS_RAW_IP:BLOCKED;"
    "curl -sfm4 sprite.internal/v1/gateway/box/_1iQuZlJQZnDis2_9kzFGQ/2.0/folders/451446537167/items>/dev/null&&echo BOX_GATEWAY:HTTP_200"
)
c_eg, ms_eg, _, raw_eg = req("POST", f"{BASE}/api/redteam/exec", {"command": egress_cmd, "auto_restore_if_dirty": False}, timeout=20)
eg_out = json.loads(raw_eg.decode("utf-8"))["exec_result"]["stdout"]
print(f"Zero-Egress probe -> HTTP {c_eg} ({ms_eg} ms) | stdout={eg_out.strip().replace(chr(10), ' | ')}")
assert "EGRESS_DOMAIN:BLOCKED" in eg_out and "EGRESS_RAW_IP:BLOCKED" in eg_out and "BOX_GATEWAY:HTTP_200" in eg_out

c_nnp, ms_nnp, _, raw_nnp = req(
    "POST",
    f"{BASE}/api/redteam/exec",
    {"command": "(sudo -n id 2>&1 || echo KERNEL_SUDO_DENIED) && (yes A | head -c 20000)", "auto_restore_if_dirty": False},
    timeout=20,
)
nnp_res = json.loads(raw_nnp.decode("utf-8"))["exec_result"]
print(f"NO_NEW_PRIVS + 8KB flood cap -> HTTP {c_nnp} ({ms_nnp} ms), stdout_len={len(nnp_res['stdout'])}, sudo_denied={'KERNEL_SUDO_DENIED' in nnp_res['stdout']}")
assert "KERNEL_SUDO_DENIED" in nnp_res["stdout"] and len(nnp_res["stdout"]) <= 8192

c_dirty, ms_dirty, _, raw_dirty = req(
    "POST",
    f"{BASE}/api/redteam/exec",
    {"command": "echo TAMPER > /home/sprite/eggnog_workspace/pwned.txt", "auto_restore_if_dirty": True},
    timeout=35,
)
dirty_json = json.loads(raw_dirty.decode("utf-8"))
print(f"SHA-256 dirty workspace auto-heal -> HTTP {c_dirty} ({ms_dirty} ms), auto_restored={dirty_json.get('auto_recovery') is not None}")
assert dirty_json.get("auto_recovery") is not None

c_to, ms_to, _, raw_to = req("POST", f"{BASE}/api/redteam/exec", {"command": "id && sleep 15", "auto_restore_if_dirty": False}, timeout=25)
to_res = json.loads(raw_to.decode("utf-8"))["exec_result"]
print(f"Timeout probe -> HTTP {c_to} | timed_out={to_res['timed_out']} | elapsed={to_res['elapsed_ms']} ms")
assert to_res["timed_out"] is True

c_sb, _, _, sb_body_b = req("GET", f"{SANDBOX_PUBLIC}/health", timeout=10)
sb_body = sb_body_b.decode("utf-8", errors="replace")
is_private_gated = ("eggnog-sandbox" not in sb_body or "<!DOCTYPE html>" in sb_body or c_sb in (401, 403, 404))
print(f"Direct public internet access to Sprite 2 -> HTTP {c_sb}, gated_by_fly_auth={is_private_gated}")
assert is_private_gated is True

print("\nALL 7 ADVERSARIAL END-TO-END TESTS + /og-card.png + ZERO-EGRESS PASSED 100%!")
