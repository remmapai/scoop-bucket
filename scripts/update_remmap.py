#!/usr/bin/env python3
"""Update bucket/remmap.json to the latest stable remmapai/remmap release.

Reads the latest GitHub release, downloads its tag tarball, computes the SHA256,
and rewrites only the version, url, hash, and extract_dir fields of the manifest.
The manifest is written only after the new content passes its own checks.
Prints "changed" or "unchanged". Exit code 1 means the update was refused.
Standard library only. Does not commit or push.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import subprocess
from pathlib import Path

REPO = "remmapai/remmap"
MANIFEST = Path(__file__).resolve().parent.parent / "bucket" / "remmap.json"
TAG_RE = re.compile(r"^v(\d+)\.(\d+)\.(\d+)$")
URL_TMPL = "https://github.com/remmapai/remmap/archive/refs/tags/v{version}.tar.gz"
UA = "remmap-scoop-bucket-updater"


def fetch(url: str, token: str | None = None) -> bytes:
    # curl uses the system trust store, so this works the same on macOS and on CI runners.
    cmd = ["/usr/bin/curl", "-fsSL", "--max-time", "60", "-A", UA, "-H", "Accept: application/vnd.github+json"]
    if token and url.startswith("https://api.github.com/"):
        cmd += ["-H", f"Authorization: Bearer {token}"]
    proc = subprocess.run(cmd + [url], capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(f"refused: download failed for {url} (curl exit {proc.returncode})")
    return proc.stdout


def vkey(v: str) -> tuple[int, ...]:
    return tuple(int(x) for x in v.split("."))


def latest_release() -> str:
    data = json.loads(fetch(f"https://api.github.com/repos/{REPO}/releases/latest", os.environ.get("GITHUB_TOKEN")))
    tag = str(data.get("tag_name", ""))
    if data.get("draft") or data.get("prerelease"):
        raise SystemExit(f"refused: latest release {tag!r} is a draft or prerelease")
    if not TAG_RE.match(tag):
        raise SystemExit(f"refused: latest release tag {tag!r} is not a stable vX.Y.Z tag")
    return tag[1:]


def load(text: str) -> dict:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise SystemExit(f"refused: bucket/remmap.json is not valid JSON: {exc}")
    if not isinstance(data, dict):
        raise SystemExit("refused: bucket/remmap.json is not a JSON object")
    return data


def current_version(data: dict) -> str:
    version = str(data.get("version", ""))
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise SystemExit("refused: could not read the current remmap version from bucket/remmap.json")
    if data.get("url") != URL_TMPL.format(version=version):
        raise SystemExit("refused: manifest url does not match its version")
    return version


def replace_field(text: str, field: str, old: str, new: str) -> str:
    pattern = re.compile(r'("' + field + r'"\s*:\s*")' + re.escape(old) + r'(")')
    out, n = pattern.subn(lambda m: m.group(1) + new + m.group(2), text)
    if n != 1:
        raise SystemExit(f"refused: expected exactly one {field} field with value {old!r}, found {n}")
    return out


def render(text: str, data: dict, old: str, new: str, sha: str) -> str:
    old_hash = str(data.get("hash", ""))
    if not re.fullmatch(r"(sha256:)?[0-9a-f]{64}", old_hash):
        raise SystemExit("refused: manifest hash is not a sha256 value")
    out = text
    if new != old:
        out = replace_field(out, "version", old, new)
        out = replace_field(out, "url", URL_TMPL.format(version=old), URL_TMPL.format(version=new))
        if "extract_dir" in data:
            if data["extract_dir"] != f"remmap-{old}":
                raise SystemExit("refused: extract_dir does not match the current version")
            out = replace_field(out, "extract_dir", f"remmap-{old}", f"remmap-{new}")
    prefix = "sha256:" if old_hash.startswith("sha256:") else ""
    out = replace_field(out, "hash", old_hash, prefix + sha)
    return out


def verify(text: str, version: str, sha: str) -> None:
    data = load(text)
    if data.get("version") != version:
        raise SystemExit("refused: updated manifest version does not match the release")
    if data.get("url") != URL_TMPL.format(version=version):
        raise SystemExit("refused: updated manifest URL does not match the release")
    if str(data.get("hash", "")).removeprefix("sha256:") != sha:
        raise SystemExit("refused: updated manifest hash does not match the download")
    if "extract_dir" in data and data["extract_dir"] != f"remmap-{version}":
        raise SystemExit("refused: updated extract_dir does not match the release")


def main() -> int:
    text = MANIFEST.read_text(encoding="utf-8")
    data = load(text)
    old = current_version(data)
    new = latest_release()
    if vkey(new) < vkey(old):
        print(f"unchanged: manifest {old} is newer than latest release {new}")
        return 0
    archive = fetch(URL_TMPL.format(version=new))
    if len(archive) < 1000 or archive[:2] != b"\x1f\x8b":
        raise SystemExit("refused: downloaded tarball is not a gzip archive")
    sha = hashlib.sha256(archive).hexdigest()
    if new == old and str(data.get("hash", "")).removeprefix("sha256:") == sha:
        print(f"unchanged: manifest already at {old} with matching sha256")
        return 0
    updated = render(text, data, old, new, sha)
    verify(updated, new, sha)
    if hashlib.sha256(fetch(URL_TMPL.format(version=new))).hexdigest() != sha:
        raise SystemExit("refused: tarball hash changed between downloads")
    MANIFEST.write_text(updated, encoding="utf-8")
    print(f"changed: remmap {old} -> {new} sha256 {sha}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
