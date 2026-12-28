#!/usr/bin/env python3
"""Check that bucket/remmap.json is valid JSON and its SHA256 matches the downloaded tarball."""
import hashlib
import json
import sys
import subprocess
from pathlib import Path

m = json.loads((Path(__file__).resolve().parent.parent / "bucket" / "remmap.json").read_text(encoding="utf-8"))
proc = subprocess.run(["/usr/bin/curl", "-fsSL", "--max-time", "60", "-A", "remmap-scoop-bucket-updater", m["url"]], capture_output=True)
if proc.returncode != 0:
    print(f"FAIL download error (curl exit {proc.returncode})")
    sys.exit(1)
data = proc.stdout
digest = hashlib.sha256(data).hexdigest()
if digest != str(m["hash"]).removeprefix("sha256:"):
    print(f"FAIL sha256 mismatch: manifest {m['hash']} download {digest}")
    sys.exit(1)
if not str(m["url"]).endswith(f"/v{m['version']}.tar.gz"):
    print("FAIL url does not match version")
    sys.exit(1)
if m.get("extract_dir") not in (None, f"remmap-{m['version']}"):
    print("FAIL extract_dir does not match version")
    sys.exit(1)
print(f"OK remmap {m['version']} {len(data)} bytes sha256 {digest}")
