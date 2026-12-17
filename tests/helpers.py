"""What the tests share: the paths, the engine, the book, and a way to run a command."""

import copy
import io
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_NAME = "pilot-agreement-traffic-light"
SKILL = os.path.join(ROOT, "skills", SKILL_NAME)
SCRIPTS = os.path.join(SKILL, "scripts")
ENTRY = os.path.join(SCRIPTS, "light.py")
FIXTURES = os.path.join(ROOT, "tests", "fixtures")

sys.dont_write_bytecode = True
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

from light_engine import cli, tables  # noqa: E402

BOOK = tables.read()
CHECKS = [check["id"] for check in BOOK.tables["checks"]]
TEXT = "The pilot ends on 31 March 2027. Each party keeps the other party's information confidential."


def fresh():
    """A copy of the book that a test may break."""
    return tables.Book(copy.deepcopy(BOOK.tables), copy.deepcopy(BOOK.strings))


def read_text(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def read_json(path):
    return json.loads(read_text(path))


def fixture(name):
    return read_text(os.path.join(FIXTURES, name))


def run(*argv, **options):
    """Run one command of the engine in this process: (exit code, what it printed)."""
    out = io.StringIO()
    code = cli.main(list(argv), stdin=io.StringIO(options.get("stdin", "")), stdout=out)
    return code, out.getvalue()


def run_json(*argv, **options):
    code, printed = run(*argv, **options)
    return code, json.loads(printed)


def a_round(answers=None, positions=None, text=TEXT, source="draft", ident="R1", fill=None):
    """A round as the agreement file holds it. `fill` answers every check that `answers` leaves out."""
    kept = {}
    for check in CHECKS:
        answer = (answers or {}).get(check, fill)
        if answer is not None:
            kept[check] = {"answer": answer} if answer == "silent" else {"answer": answer, "quote": "quote of " + check}
    return {"id": ident, "label": "", "source": source, "date": "2026-12-17", "sha256": "", "text": text,
            "answers": kept, "positions": dict(positions or {})}


class Work:
    """A temporary folder of a founder, with an agreement file in it."""

    def __enter__(self):
        self.folder = tempfile.mkdtemp(prefix="light-test-")
        self.state = os.path.join(self.folder, "pilot.json")
        return self

    def __exit__(self, *exc):
        shutil.rmtree(self.folder, True)

    def path(self, name):
        return os.path.join(self.folder, name)

    def example(self, rounds=2, lang="en"):
        """The invented example of the documentation: Claimly and Acme Insurance, one or two drafts."""
        run("init", "--state", self.state, "--write", "partner=Acme Insurance", "pilot=Claims triage on the motor line")
        for number, date in ((1, "2026-12-17"), (2, "2026-12-24"))[:rounds]:
            run("round", "--state", self.state, "--write", "--text", os.path.join(FIXTURES, "draft-v%d.txt" % number),
                "--label", "draft %d" % number, "--date", date)
            code, _printed = run("mark", "--state", self.state, "--write", "--file",
                                 os.path.join(FIXTURES, "answers-v%d.json" % number))
            assert code == 0, "the example answers are refused"
        return self.state
