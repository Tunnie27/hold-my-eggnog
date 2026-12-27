#!/usr/bin/env python3
import os
import shutil

DST = "/opt/eggnog_gateway"
os.makedirs(DST, exist_ok=True)
for fname in ("server.py", "ui.html", "runtime_config.json", "og-card.png"):
    src = f"/tmp/{fname}"
    if not os.path.exists(src):
        continue
    dst = os.path.join(DST, fname)
    shutil.copy2(src, dst)
    os.remove(src)

os.chmod(os.path.join(DST, "server.py"), 0o755)
os.makedirs("/home/sprite/eggnog_gateway_data", exist_ok=True)
try:
    import pwd
    pw = pwd.getpwnam("sprite")
    os.chown("/home/sprite/eggnog_gateway_data", pw.pw_uid, pw.pw_gid)
except Exception:
    os.chmod("/home/sprite/eggnog_gateway_data", 0o777)
print("GATEWAY_FILES_INSTALLED")
