#!/usr/bin/env python3
"""Point a manifest at a release tag and refresh its hashes.

Usage: bump.py <manifest.json> <tag>

Every GitHub release URL in the manifest is moved to <tag> and downloaded, and
the hash next to it is replaced. The manifest is only written if every download
succeeds.
"""

import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tempfile

TAG = re.compile(r"v\d+\.\d+\.\d+(?:[-+.][0-9A-Za-z.+-]+)?")
# A "#/name.exe" suffix tells Scoop what to call the file. It is not downloaded.
ASSET = re.compile(
    r"(https://github\.com/[^/]+/[^/]+/releases/download/)[^/]+/([^/#]+)(#/[^/]+)?"
)


class BumpError(Exception):
    pass


def download(url):
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / "asset"
        result = subprocess.run(
            ["curl", "-fsSL", "--retry", "5", "--retry-delay", "5", "-o", path, url]
        )
        if result.returncode != 0:
            raise BumpError(f"could not download {url}")
        return path.read_bytes() if path.exists() else b""


def refresh(entry, tag, fetch):
    url, old = entry["url"], entry.get("hash")
    match = ASSET.fullmatch(url) if isinstance(url, str) else None
    if not match:
        raise BumpError(f"not a single GitHub release URL: {url}")
    if not isinstance(old, str):
        raise BumpError(f"no hash next to {url}")
    base, asset, rename = match.groups()
    source = f"{base}{tag}/{asset}"
    data = fetch(source)
    if not data:
        raise BumpError(f"empty download: {source}")
    entry["url"] = source + (rename or "")
    entry["hash"] = hashlib.sha256(data).hexdigest()
    print(f"{asset}: {entry['hash']}")


def bump(text, tag, fetch=download):
    if not TAG.fullmatch(tag):
        raise BumpError(f"invalid release tag: {tag}")
    try:
        manifest = json.loads(text)
    except ValueError as e:
        raise BumpError(f"invalid JSON: {e}")
    if "version" not in manifest:
        raise BumpError("manifest has no version")
    manifest["version"] = tag[1:]

    # The URL is at the top level, or once per architecture.
    entries = [manifest, *manifest.get("architecture", {}).values()]
    entries = [entry for entry in entries if "url" in entry]
    if not entries:
        raise BumpError("manifest has no url")
    for entry in entries:
        refresh(entry, tag, fetch)
    return json.dumps(manifest, indent=4, ensure_ascii=False) + "\n"


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    path = pathlib.Path(sys.argv[1])
    try:
        text = bump(path.read_text(encoding="utf-8"), sys.argv[2])
        path.write_text(text, encoding="utf-8", newline="\n")
    except (BumpError, OSError) as e:
        sys.exit(f"::error::{e}")


if __name__ == "__main__":
    main()
