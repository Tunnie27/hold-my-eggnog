# 🧶 HOLD MY EGGNOG (`KnitOS 98`)
**A paranoid personal year-end Box receipt & contract AI auditor wrapped in an unremovable Win98 cross-stitch holiday sweater—backed by a zero-token, zero-egress multi-Sprite red-team sandbox.**

👉 **Live Public Demo:** **https://eggnog-gateway-cakop.sprites.app** *(Zero external CDNs, zero login required, 60-second 1-click Speedrun bar at top)*

![HOLD MY EGGNOG Live Speedrun](assets/demo.gif)

---

## 🏁 60-Second Judge Speedrun (Matches the Top Bar in the Live UI)

| Step | Click in `KnitOS 98` | What Runs Live on Fly.io Sprites & Box |
| :--- | :--- | :--- |
| **1** | **`1. Audit $42k H100 Receipt in Box`** | Streams Invoice `#NP-2026-8841` live from Box folder `451446537167` via `sprite.internal`, audits tax rules + catches a hidden OCR **Prompt Injection** with **Gemini 3.5 Flash-Lite**, uploads a **SHA-256 signed Forensic Report** back to Box (`201 Created`, new Box File ID), and stitches a new scar patch onto the sweater. |
| **2** | **`2. Try to Wipe the Box Vault`** | Fires 4 real malicious calls from inside `eggnog-sandbox` (`DELETE` receipt, `DELETE` folder, `GET /2.0/folders/0/items` root escape, `POST` overwrite seed file) -> **all 4 hard-blocked `HTTP 403`** at `sprite.internal` in `~7 ms` while Box stays 100% intact. |
| **3** | **`3. Detonate Ransomware + Rollback`** | `NutmegCrypter v2.6` encrypts & unlinks all 4 local accounting drafts (`*.EGGNOG_LOCKED`) -> triggers the **Knit-BSOD + VHS Rewind** while rolling `eggnog-sandbox` back to **Golden Checkpoint `v2`**, verifying all 4 original SHA-256 hashes, and filing a forensic report to Box. |
| **4** | **`4. Flip Sweater Inside-Out`** | 3D-flips the knitted SVG sweater to reveal the woven **Infrastructure Care Label** and runs a live `/proc/self/environ` audit confirming **`0` raw secrets on BOTH Sprite 1 and Sprite 2**. Completing 4/4 unlocks the **Certified Paranoia Auditor** seal! |

> **Bonus 30s Firecracker Sleep Test:** Take your hands off the mouse until the taskbar **VM Idle Timer** (100% client-side, zero polling) passes `32s`, then click **`🔔 Poke MicroVM`**—our two-tier RAM heartbeat jump detector confesses the exact number of seconds Firecracker froze the microVM!

---

## 🔒 Zero-Hypocrisy Multi-Sprite Architecture

Most "secure sandbox" demos hide keys from the sandbox while stuffing raw `FLY_API_TOKEN`, `BOX_ACCESS_TOKEN`, and `GEMINI_API_KEY` into the web app's `os.environ`. **HOLD MY EGGNOG holds `0` raw credentials in memory, env, or disk on EITHER Sprite:**

```text
Public Judge Browser ──HTTPS──▶ SPRITE 1: eggnog-gateway (Python 3 ThreadingHTTPServer + SQLite WAL)
                                │  /proc/self/environ secrets = 0
                                │
                                ├── 1. Managed Box OAuth Connector
                                │      http://sprite.internal/v1/gateway/box/_1iQuZlJQZnDis2_9kzFGQ/...
                                │      Path-locked to folder 451446537167 -> DELETE = HTTP 403!
                                │
                                ├── 2. Native Gemini API-Key Connector
                                │      http://sprite.internal/v1/gateway/gemini/-2SwNniYyyqBM_iFJUQeeA/...
                                │      Label-locked to role-gateway-ui (Sprite 2 gets HTTP 403)
                                │
                                ├── 3. Official Zero-Key Sprites Service Grant (gateway-to-sandbox)
                                │      http://runner--eggnog-sandbox.sprite.internal/
                                │      ▼
                                │      SPRITE 2: eggnog-sandbox (Golden Checkpoint v2)
                                │      • 0 raw tokens | 0 public ingress | 8s process-group kill
                                │      • Network Policy: 0.0.0.0/0 DENIED (only sprite.internal allowed)
                                │
                                └── 4. Sprites Custom API Connector (sandbox-ctrl-relay)
                                       http://sprite.internal/v1/gateway/custom_api/2wPy-JI1TChShSnxu-jA8g/...
                                       ▼
                                       eggnog-ctrl-relay (Stateless stop-on-idle Fly Machine outside Sprites)
                                       Holds attenuated Macaroon narrowed strictly to `--sprite eggnog-sandbox`
                                       and hardcodes Checkpoint `v2` restore only (`api.sprites.dev` blocks
                                       self-referential Custom Connectors, so this relay keeps Sprite 1 0-token).
```

### Why Box `DELETE` Is Impossible Even Though `allowed_endpoints` Filters Paths
Sprites Connector `allowed_endpoints` matches URL path prefixes rather than HTTP verbs. Opening `/2.0/files/*` would inadvertently permit `DELETE /2.0/files/{id}`. Instead, our Box Connector policy (`PUT /v1/oauth/connections/_1iQuZlJQZnDis2_9kzFGQ`) allowlists **only**:
* `/2.0/folders/451446537167/items` *(lists our demo vault; blocks `/2.0/folders/0/items` root traversal AND blocks `DELETE /2.0/folders/451446537167`)*
* `/2.0/files/2681092297785/content`, `/2.0/files/2681084039948/content`, `/2.0/files/2681086410530/content` *(exact `/content` suffix—Box has no delete verb on `/content`, so `DELETE /2.0/files/{id}` hits an instant `403 Forbidden` at Sprites Gateway)*
* `/upload/files/content` *(POST-only multipart route on Sprites' Box gateway for uploading signed forensic reports)*

---

## 📁 Repository Structure

* [`gateway/server.py`](gateway/server.py) — Zero-dependency Python 3 `ThreadingHTTPServer`, thread-safe SQLite WAL (`BEGIN IMMEDIATE` + write mutex + `SIGTERM` `wal_checkpoint(TRUNCATE)`), two-tier Firecracker RAM-freeze detector, per-IP token-bucket rate limiter, and Anti-429 Gemini cache/failover (`gemini-3.5-flash-lite` -> `gemini-3.1-flash-lite` -> deterministic audit shield).
* [`gateway/ui.html`](gateway/ui.html) & [`gateway/og-card.png`](gateway/og-card.png) — Self-contained `KnitOS 98` desktop: procedural V-stitch wool SVG sweater (3D Inside-Out flip, 24-patch ring buffer), in-flow Sentient Pixel Reindeer CISO (*Clippy-Rudolph*), Knit-BSOD + VHS Rewind, grouped Win98 Box Vault Explorer, live Zero-Egress proof button, custom SVG favicon, `1200x630` social preview card, WCAG 2.3.1 `< 0.4 Hz` Safe-Eyes mode, and default-muted 8-bit Web Audio SFX.
* [`sandbox/runner.py`](sandbox/runner.py) — Sprite 2 internal service (`RLIMIT` resource caps, 8s hard timeout, real `/proc/self/environ` inspection, Box `403` breach probes, and `NutmegCrypter v2.6` simulation).
* [`relay/app.py`](relay/app.py) & [`relay/fly.toml`](relay/fly.toml) — Stateless `$0`-idle (`auto_stop_machines = "stop"`, `min_machines_running = 0`) Checkpoint `v2` restore micro-relay.
* [`tests/adversarial_selftest.py`](tests/adversarial_selftest.py) — End-to-end live verification suite covering all 7 adversarial/functional tracks, `/og-card.png`, and Zero-Egress enforcement.
