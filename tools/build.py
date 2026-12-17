#!/usr/bin/env python3
"""Check and rebuild everything that is generated.

    python3 tools/build.py              self-check, examples, tests
    python3 tools/build.py --check      fail if a generated file is stale, write nothing
    python3 tools/build.py --no-tests   self-check and examples only
    python3 tools/build.py --package    and build the release package

The pages under docs/examples are what the engine prints for the invented
example of the documentation: Claimly, a venture, and two drafts of a pilot
agreement from Acme Insurance. They are written here, never by hand, so the
documentation shows what the engine really says. Run this after every change
to a table, a sentence or the engine.
"""

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

import _paths
from light_engine import cli, tables

LANGS = ("en", "he")
ROUNDS = ((1, "2026-12-17"), (2, "2026-12-24"))
QUESTION = {"en": "Does the license the customer receives limit us with other insurers?",
            "he": "האם הרישיון שהלקוח מקבל מגביל אותנו מול מבטחים אחרים?"}


def run(*argv):
    out = io.StringIO()
    code = cli.main(list(argv), stdin=io.StringIO(""), stdout=out)
    if code == cli.EXIT_ERROR:
        raise SystemExit("the engine refused: %s\n%s" % (" ".join(argv), out.getvalue()))
    return out.getvalue()


def examples():
    """Every example page as {file name: content}, made by running the engine on the invented example."""
    pages = {}
    work = tempfile.mkdtemp(prefix="light-build-")
    try:
        for lang in LANGS:
            state = os.path.join(work, "pilot-%s.json" % lang)
            run("init", "--state", state, "--write", "partner=Acme Insurance", "pilot=Claims triage on the motor line")
            pages["first-conversation.%s.md" % lang] = run("plan", "--lang", lang)
            for number, date in ROUNDS:
                run("round", "--state", state, "--write", "--text", os.path.join(_paths.FIXTURES, "draft-v%d.txt" % number),
                    "--label", "draft %d" % number, "--date", date)
                run("mark", "--state", state, "--write", "--file", os.path.join(_paths.FIXTURES, "answers-v%d.json" % number))
                pages["card-draft-%d.%s.md" % (number, lang)] = run("card", "--state", state, "--lang", lang)
            run("position", "--state", state, "--write", "sla=asked", "logo=refused")
            run("question", "--state", state, "--write", QUESTION[lang])
            pages["negotiation-list.%s.md" % lang] = run("plan", "--state", state, "--lang", lang)
            pages["lawyer-brief.%s.md" % lang] = run("brief", "--state", state, "--lang", lang)
            moved = json.loads(run("diff", "--state", state, "--lang", lang))
            lines = ["# " + moved["title"], "", moved["summary"], ""]
            lines += ["- " + move["text"] for move in moved["moves"] if move["direction"] != "same"]
            pages["what-moved.%s.md" % lang] = "\n".join(lines) + "\n"
    finally:
        shutil.rmtree(work, True)
    return {name: cli.as_file(content, name.split(".")[-2]) for name, content in pages.items()}


def stale():
    """The generated files that differ from what is on disk."""
    found = []
    pages = examples()
    for name, content in sorted(pages.items()):
        path = os.path.join(_paths.EXAMPLES, name)
        try:
            with open(path, encoding="utf-8") as handle:
                if handle.read() != content:
                    found.append(name)
        except OSError:
            found.append(name)
    on_disk = sorted(name for name in os.listdir(_paths.EXAMPLES)) if os.path.isdir(_paths.EXAMPLES) else []
    found += [name for name in on_disk if name not in pages and name != "README.md"]
    return found


def write():
    os.makedirs(_paths.EXAMPLES, exist_ok=True)
    for name, content in sorted(examples().items()):
        with open(os.path.join(_paths.EXAMPLES, name), "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--no-tests", action="store_true")
    parser.add_argument("--package", action="store_true")
    args = parser.parse_args()
    print("1/4 self-check of the tables")
    problems = tables.problems(tables.read())
    for row in problems:
        print("    ERROR  %s" % row)
    if problems:
        return 1
    if args.check:
        found = stale()
        for name in found:
            print("    STALE  docs/examples/%s" % name)
        print("2/4 examples are %s" % ("stale: run python3 tools/build.py" if found else "fresh"))
        return 1 if found else 0
    print("2/4 examples")
    write()
    if args.no_tests:
        print("3/4 tests skipped")
    else:
        print("3/4 tests")
        done = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", "-t", "tests"], cwd=_paths.REPO)
        if done.returncode != 0:
            return done.returncode
    if args.package:
        print("4/4 package")
        import package
        return package.main()
    print("4/4 package skipped (pass --package)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
