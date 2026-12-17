#!/usr/bin/env python3
"""The twin check: is the copy of this skill inside bizdev-cbo still the same skill?

    python3 tools/twin.py                   print the fingerprint of the skill folder
    python3 tools/twin.py --against PATH    compare the skill folder with another copy of it

The skill lives in two places by the owner's decision of 17 December 2026: in
this repository, for founders who want this one skill, and inside the
bizdev-cbo package, for founders who want all of them. Every change is made in
both. This tool is how a machine notices when one copy was changed and the
other was not: it compares the two folders file by file and names every file
that differs, is missing, or is extra.

The fingerprint is a sha256 over the sorted file paths and their bytes, with
line endings made the same. Two copies with the same fingerprint are the same
skill.
"""

import hashlib
import os
import sys

import _paths
import package


def files(folder):
    """Every file of a skill folder as {relative path: bytes}, the way the package takes them."""
    found = {}
    for rel in package.walk(folder):
        with open(os.path.join(folder, *rel.split("/")), "rb") as handle:
            found[rel] = handle.read().replace(b"\r\n", b"\n")
    return found


def fingerprint(folder):
    digest = hashlib.sha256()
    for rel, content in sorted(files(folder).items()):
        digest.update(rel.encode("utf-8") + b"\0" + hashlib.sha256(content).digest())
    return digest.hexdigest()


def differences(here, there):
    """What sets two copies apart, as sentences. An empty list means they are the same skill."""
    ours, theirs = files(here), files(there)
    found = ["only here: %s" % rel for rel in sorted(set(ours) - set(theirs))]
    found += ["only there: %s" % rel for rel in sorted(set(theirs) - set(ours))]
    found += ["differs: %s" % rel for rel in sorted(set(ours) & set(theirs)) if ours[rel] != theirs[rel]]
    return found


def main(argv):
    if "--against" not in argv:
        print(fingerprint(_paths.SKILL))
        return 0
    other = argv[argv.index("--against") + 1]
    if not os.path.isfile(os.path.join(other, "SKILL.md")):
        print("No copy of the skill at %s" % other)
        return 1
    found = differences(_paths.SKILL, other)
    for row in found:
        print("  " + row)
    if found:
        print("The two copies differ in %d files. Make the change in both places." % len(found))
        return 1
    print("The two copies are the same skill: %s" % fingerprint(_paths.SKILL))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
