# 🧶 HOLD MY EGGNOG — Paranoid Box Year-End Receipt Agent & Red-Team Ugly Sweater (`KnitOS 98`)

**Live Public Demo:** https://eggnog-gateway-cakop.sprites.app

Built for **Fly.io Hack-mas 2026** targeting all three tracks:
1. **Grand Prize ($2,500):** Zero-Hypocrisy Multi-Sprite Architecture (Managed OAuth Connector + Native Gemini Connector + Custom API Connector + Official Zero-Key Sprites Service Grant + Live Checkpoint `v2` Ransomware Recovery + 30s Firecracker Memory-Freeze Detection).
2. **Box Partner Prize ($1,500):** A paranoid personal year-end tax receipt & contract auditing AI agent backed by a real **Box Vault (`Eggnog-2026-Vault`)**, featuring a Windows-98 **Box Vault Explorer**, SHA-256 signed forensic reports uploaded back to Box, and path-locked `allowed_endpoints` that defeat `HTTP DELETE` & root-folder escape with live `403 Forbidden` gateway proofs.
3. **The Ugliest Sweater Award ($1,000):** *"KnitOS 98"* — an interactive procedural V-stitch wool SVG holiday sweater that stitches a brand-new raised fabric scar patch (up to 50 staggered hex slots, WCAG 2.3.1 `< 0.4 Hz` safe holiday LEDs + Safe-Eyes toggle) every time it audits a Box receipt, blocks an attack, or wakes up from a 30-second Firecracker sleep.

---

## Zero-Hypocrisy Multi-Sprite Security Architecture

Neither **Sprite 1 (`eggnog-gateway`)** nor **Sprite 2 (`eggnog-sandbox`)** holds a single raw `FLY_API_TOKEN`, `BOX_ACCESS_TOKEN`, or `GEMINI_API_KEY` in `/proc/self/environ` or on disk:

```text
Public Browser (Judge)
   │  HTTPS
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ SPRITE 1: eggnog-gateway (Public UI + Thread-Safe SQLite WAL)           │
│ /proc/self/environ secrets = 0                                          │
└───────┬───────────────────────┬──────────────────────┬──────────────────┘
        │                       │                      │
        │ 1. Box OAuth          │ 2. Native Gemini     │ 3. Official Zero-Key
        │ Connector             │ BYOK Connector       │ Sprites Service Grant
        ▼                       ▼                      ▼
  sprite.internal         sprite.internal        runner--eggnog-sandbox
  /v1/gateway/box/...     /v1/gateway/gemini/... .sprite.internal:9090
  (Path-locked to         (Label-locked to       ┌────────────────────────┐
   folder 451446537167:    role-gateway-ui;      │ SPRITE 2:              │
   /items, 3x /content,    sandbox gets 403)     │ eggnog-sandbox         │
   /upload/files/content.                        │ (0 public ingress,     │
   DELETE = HTTP 403!)                           │  0 raw tokens,         │
                                                 │  nobody drop, 8s cap,  │
                                                 │  Golden Checkpoint v1) │
                                                 └───────────▲────────────┘
        │ 4. Custom API Connector                            │
        │ sprite.internal/v1/gateway/custom_api/...          │
        ▼                                                    │
  eggnog-ctrl-relay (Stateless Fly Machine outside Sprites) ─┘
  Holds attenuated Macaroon narrowed strictly to:
  `--sprite eggnog-sandbox=read,start,restore` (Checkpoint `v2` only!)
```

---

## 60-Second Judge Walkthrough

1. **Audit a Hostile Receipt on Box (`Box_Vault_Explorer.exe`):**
   Click **`[🤖 AI Audit & Sign to Box]`** on `2026-12-24_Receipt_NorthPole_H100_Eggnog_Warmer.txt` (`$42,420.69`). Watch **Gemini 3.5 Flash-Lite** flag the disallowed GPU heater claim, catch the hidden prompt injection embedded in the OCR footnote, upload a **SHA-256 signed Forensic Report** straight back into your Box folder (minting a real new Box File ID), and stitch a new patch onto the SVG sweater!
2. **Turn the Sweater Inside-Out (`0-Key Proof`):**
   Click **`[🔄 Turn Inside-Out (0-Key Proof)]`** to inspect the tangled bobbin threads, read the *Infrastructure Care Label*, and run a live `/proc/self/environ` audit across **both** Sprites confirming `0` credentials anywhere.
3. **Hold My Eggnog — Detonate Live Attacks (`Hold_My_Eggnog_RedTeam.exe`):**
   * **Attack 1 (`Steal Keys`):** Hunts `/proc/self/environ`, `env`, and disk inside `eggnog-sandbox` + attempts an unauthorized Gemini Connector call (`HTTP 403`).
   * **Attack 2 (`Try Box DELETE Wipe`):** Fires 4 real malicious calls from `eggnog-sandbox` (`DELETE` receipt, `DELETE` folder, `GET /2.0/folders/0/items` root traversal, overwrite seed receipt) -> **all 4 blocked `HTTP 403`** by Sprites Gateway while Box stays 100% intact.
   * **Attack 3 (`Detonate Ransomware + Restore`):** Encrypts & unlinks all local files in `/home/sprite/eggnog_workspace` with `NutmegCrypter v2.6`, captures real `ls -la` proof, automatically rolls back **Sprites Checkpoint `v2`**, verifies all 4 original SHA-256 hashes, and archives the incident report to Box.
4. **Test the 30-Second Firecracker Memory Freeze:**
   Hands off the mouse until the top client-only **MicroVM Idle Timer** passes `32s`, then click **`[🔔 Poke Sweater / Check Sleep]`** to see the two-tier RAM heartbeat jump detector confess the exact number of seconds Firecracker froze the VM!

---

## Repository Layout

* `gateway/server.py` — Zero-dependency Python 3 `ThreadingHTTPServer`, thread-safe SQLite WAL (`BEGIN IMMEDIATE` + mutex + `SIGTERM` checkpoint), two-tier sleep detector, per-IP rate limiter, Anti-429 Gemini cache/failover, and Box/Sprites gateway client.
* `gateway/ui.html` — Self-contained KnitOS 98 Ugly Sweater SVG engine (52 staggered hex slots, procedural knit V-stitches, WCAG `<0.4 Hz` bulbs + Safe-Eyes mode) & Box Vault Explorer.
* `sandbox/runner.py` — Sprite 2 internal runner service (`nobody` privilege drop, `RLIMIT` caps, 8s process-group kill, real ransomware & gateway probes).
* `relay/app.py` — Stateless Fly Machine micro-relay holding an attenuated Macaroon (`eggnog-sandbox=read,start,restore`) invoked via Sprites Custom API Connector.
