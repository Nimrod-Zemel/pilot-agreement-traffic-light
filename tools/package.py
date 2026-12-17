#!/usr/bin/env python3
"""Build the release package: dist/pilot-agreement-traffic-light.zip (and .skill)

    python3 tools/package.py

The package is the skill folder and nothing else. It is written twice, byte
for byte the same, under two names: .zip is what Claude's "Upload a skill"
asks for, .skill is what skill tooling produces. The build is reproducible:
files are added in sorted order, uncompressed, with a fixed timestamp and
fixed header fields, so the same tree gives the same bytes and the same sha256
on any machine and any supported Python. It refuses to package tables that
fail their own self-check.
"""

import hashlib
import os
import sys
import zipfile

import _paths
from light_engine import __version__, tables

FIXED_TIME = (2026, 1, 1, 0, 0, 0)
NAMES = ("%s.zip" % _paths.SKILL_NAME, "%s.skill" % _paths.SKILL_NAME)
SKIP_DIRS = {"__pycache__", ".no-bytecode-cache"}


def walk(base):
    """Every file under a folder, as sorted paths relative to it."""
    out = []
    for folder, dirs, files in os.walk(base):
        dirs[:] = sorted(name for name in dirs if name not in SKIP_DIRS and not name.startswith("."))
        for name in sorted(files):
            if name.endswith((".pyc", ".pyo", ".tmp")) or name.startswith("."):
                continue
            out.append(os.path.relpath(os.path.join(folder, name), base).replace(os.sep, "/"))
    return sorted(out)


def members():
    """(archive path, file path) of everything that goes in, sorted by archive path."""
    return [("%s/%s" % (_paths.SKILL_NAME, rel), os.path.join(_paths.SKILL, *rel.split("/"))) for rel in walk(_paths.SKILL)]


def build(dist):
    """Write the package into `dist` under both names. Returns (count, sha256)."""
    os.makedirs(dist, exist_ok=True)
    first = os.path.join(dist, NAMES[0])
    rows = members()
    # Stored, not deflated: compressed bytes differ between zlib builds.
    with zipfile.ZipFile(first, "w", zipfile.ZIP_STORED) as archive:
        for name, path in rows:
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
            info.compress_type = zipfile.ZIP_STORED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            with open(path, "rb") as handle:
                archive.writestr(info, handle.read().replace(b"\r\n", b"\n"))
    with open(first, "rb") as handle:
        payload = handle.read()
    with open(os.path.join(dist, NAMES[1]), "wb") as handle:
        handle.write(payload)
    digest = hashlib.sha256(payload).hexdigest()
    with open(os.path.join(dist, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as handle:
        for name in NAMES:
            handle.write("%s  %s\n" % (digest, name))
    return len(rows), digest


def main():
    problems = tables.problems(tables.read())
    if problems:
        print("Refusing to package: the tables fail their self-check.")
        for row in problems[:20]:
            print("  - %s" % row)
        return 1
    count, digest = build(os.path.join(_paths.REPO, "dist"))
    print("Packaged %d files, version %s" % (count, __version__))
    for name in NAMES:
        print("  dist/%s" % name)
    print("  sha256 %s (both files are the same bytes)" % digest)
    return 0


if __name__ == "__main__":
    sys.exit(main())
