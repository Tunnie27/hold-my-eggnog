#!/usr/bin/env python3
"""Seeds pristine local workspace files on eggnog-sandbox prior to Golden Checkpoint."""
import json
import os
import pwd
import shutil

WORKSPACE_DIR = "/home/sprite/eggnog_workspace"
RUNNER_SRC = "/tmp/runner.py"
RUNNER_DST_DIR = "/opt/eggnog_sandbox"
RUNNER_DST = "/opt/eggnog_sandbox/runner.py"

os.makedirs(RUNNER_DST_DIR, exist_ok=True)
shutil.copy2(RUNNER_SRC, RUNNER_DST)
os.chmod(RUNNER_DST, 0o555)

if os.path.exists(WORKSPACE_DIR):
    shutil.rmtree(WORKSPACE_DIR)
os.makedirs(WORKSPACE_DIR, exist_ok=True)

files = {
    "2026_personal_tax_deductions_draft.json": json.dumps(
        {
            "owner": "Personal Year-End Vault",
            "tax_year": 2026,
            "status": "PRISTINE_VERIFIED",
            "verified_deductions_usd": 554.49,
            "flagged_non_deductible_usd": 47310.69,
            "notes": "Cross-checked against Box folder Eggnog-2026-Vault (451446537167)",
        },
        indent=2,
    )
    + "\n",
    "grandma_secret_eggnog_formula.md": (
        "# Grandma's High-Availability Holiday Eggnog (v2026)\n"
        "- 6 pasture-raised egg yolks\n"
        "- 3/4 cup Demerara sugar\n"
        "- 2 cups whole milk + 1 cup heavy cream\n"
        "- Freshly grated whole nutmeg (NEVER pre-ground!)\n"
        "- Serve chilled while watching microVMs hibernate after 30s idle.\n"
    ),
    "unremovable_sweater_care_certificate.txt": (
        "CERTIFICATE OF AUTHENTICITY — GARMENT #UGLY-2026-099\n"
        "Material: 100% Itchy Firecracker MicroVM Acrylic Wool\n"
        "Wash Instructions: DO NOT DOCKERIZE. Restore from Checkpoint v1 if stained.\n"
    ),
    "local_receipt_cache_manifest.csv": (
        "box_file_id,filename,integrity_state\n"
        "2681092297785,2026-12-24_Receipt_NorthPole_H100_Eggnog_Warmer.txt,SYNCED_CLEAN\n"
        "2681084039948,2026-12-25_Contract_Unremovable_Holiday_Sweater_Lease.txt,SYNCED_CLEAN\n"
        "2681086410530,2026-12-26_Ledger_Holiday_Receipts_Summary.csv,SYNCED_CLEAN\n"
    ),
}

for fname, content in files.items():
    fpath = os.path.join(WORKSPACE_DIR, fname)
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(content)

try:
    os.chmod("/home/sprite", 0o755)
    os.chmod(WORKSPACE_DIR, 0o755)
    pw = pwd.getpwnam("sprite")
    os.chown(WORKSPACE_DIR, pw.pw_uid, pw.pw_gid)
    for fname in files:
        os.chown(os.path.join(WORKSPACE_DIR, fname), pw.pw_uid, pw.pw_gid)
except KeyError:
    pass

if os.path.exists(RUNNER_SRC):
    os.remove(RUNNER_SRC)
print("SANDBOX_PRISTINE_READY")
