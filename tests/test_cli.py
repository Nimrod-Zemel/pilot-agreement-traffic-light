"""The command line: every command, what it writes, what it refuses, and how it exits."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

from helpers import BOOK, ENTRY, FIXTURES, SKILL, Work, fixture, read_json, read_text, run, run_json
from light_engine import __version__, cli, store

DRAFT = os.path.join(FIXTURES, "draft-v1.txt")


class InitTest(unittest.TestCase):
    def test_init_writes_only_with_write(self):
        with Work() as work:
            code, out = run_json("init", "--state", work.state, "partner=Acme", "--lang", "en")
            self.assertEqual((code, out), (0, {"status": "ok", "command": "init", "note": "Nothing was saved. Add --write to save.",
                                               "partner": "Acme", "pilot": ""}))
            self.assertFalse(os.path.exists(work.state))
            code, out = run_json("init", "--state", work.state, "--write", "partner= Acme ", "pilot=Triage = fast", "--lang", "en")
            self.assertEqual((code, out["note"], out["pilot"]), (0, "Saved to %s." % work.state, "Triage = fast"))
            self.assertEqual(store.load(work.state), dict(store.new(), partner="Acme", pilot="Triage = fast"))

    def test_init_never_overwrites(self):
        with Work() as work:
            run("init", "--state", work.state, "--write", "partner=First")
            code, out = run_json("init", "--state", work.state, "--write", "partner=Second", "--lang", "en")
            self.assertEqual((code, out["status"], out["error"]), (10, "error", "exists"))
            self.assertEqual(out["text"], "The file %s already exists. init does not overwrite a file." % work.state)
            self.assertEqual(store.load(work.state)["partner"], "First")

    def test_what_init_and_set_refuse(self):
        with Work() as work:
            self.assertEqual(run_json("init", "--lang", "en")[1]["error"], "no_state")
            self.assertEqual(run_json("init", "--state", work.state, "price=10", "--lang", "en")[1]["text"],
                             "There is no field named price. The fields: partner, pilot.")
            for pair in ("partner", "=Acme"):
                code, out = run_json("init", "--state", work.state, pair, "--lang", "en")
                self.assertEqual((code, out["error"], out["text"]), (10, "pair", "The value %s is not written as name=value." % pair))
            self.assertFalse(os.path.exists(work.state))

    def test_set_changes_a_fact(self):
        with Work() as work:
            run("init", "--state", work.state, "--write", "partner=Acme", "pilot=Old")
            code, out = run_json("set", "--state", work.state, "pilot=New")
            self.assertEqual((code, out["pilot"], store.load(work.state)["pilot"]), (0, "New", "Old"))
            run("set", "--state", work.state, "--write", "pilot=New")
            self.assertEqual(store.load(work.state), dict(store.new(), partner="Acme", pilot="New"))


class StateTest(unittest.TestCase):
    def test_a_command_that_needs_the_file_says_so(self):
        for command in ("set", "round", "mark", "position", "review", "card", "brief", "diff", "question"):
            code, out = run_json(command, "--lang", "en")
            self.assertEqual((code, out["error"]), (10, "no_state"), command)
            self.assertEqual(out["text"], "An agreement file is needed. Create one with init, and pass it with --state.")

    def test_a_file_that_is_not_an_agreement_file(self):
        with Work() as work:
            code, out = run_json("review", "--state", work.state, "--lang", "en")
            self.assertEqual((code, out["error"]), (10, "unreadable"))
            with open(work.state, "w", encoding="utf-8") as handle:
                handle.write('{"schema": "other"}')
            code, out = run_json("review", "--state", work.state, "--lang", "en")
            self.assertEqual((code, out["text"]), (10, "The agreement file cannot be read: unknown agreement file schema: 'other'"))

    def test_nothing_is_written_into_the_skill(self):
        inside = os.path.join(SKILL, "data", "pilot.json")
        code, out = run_json("init", "--state", inside, "--write", "--lang", "en")
        self.assertEqual((code, out["error"]), (10, "inside"))
        self.assertEqual(out["text"], "Files are not written into the skill's folder. Choose a folder of the venture.")
        self.assertFalse(os.path.exists(inside))
        self.assertEqual(run_json("init", "--state", inside, "--lang", "en")[0], 0)
        with Work() as work:
            work.example(rounds=1)
            page = os.path.join(SKILL, "card.md")
            self.assertEqual(run_json("card", "--state", work.state, "--out", page)[1]["error"], "inside")
            self.assertFalse(os.path.exists(page))

    def test_inside_means_the_folder_itself_or_under_it(self):
        self.assertTrue(cli._inside(SKILL, SKILL))
        self.assertTrue(cli._inside(os.path.join(SKILL, "a", "b.json"), SKILL))
        self.assertTrue(cli._inside(os.path.join(SKILL, "..", os.path.basename(SKILL), "x"), SKILL))
        self.assertFalse(cli._inside(SKILL + "-copy", SKILL))
        self.assertFalse(cli._inside(os.path.dirname(SKILL), SKILL))


class RoundTest(unittest.TestCase):
    def setUp(self):
        self.work = Work()
        self.work.__enter__()
        self.addCleanup(self.work.__exit__)
        run("init", "--state", self.work.state, "--write", "partner=Acme")

    def test_a_round_from_a_file(self):
        code, out = run_json("round", "--state", self.work.state, "--write", "--text", DRAFT, "--label", " first ", "--date", "2026-12-17", "--lang", "en")
        text = fixture("draft-v1.txt").strip()
        self.assertEqual((code, out["round"], out["chars"]), (0, "R1", len(text)))
        self.assertEqual(out["recorded"], "Round R1 was recorded, %d characters." % len(text))
        row = store.load(self.work.state)["rounds"][0]
        self.assertEqual((row["text"], row["label"], row["source"], row["date"], row["sha256"]), (text, "first", "draft", "2026-12-17", out["sha256"]))

    def test_a_round_from_standard_input_and_today_by_default(self):
        code, out = run_json("round", "--state", self.work.state, "--write", "--source", "talk", "--stdin", stdin="\n  We agreed on three months.  \n")
        row = store.load(self.work.state)["rounds"][0]
        self.assertEqual((code, row["text"], row["source"], row["date"], row["label"]), (0, "We agreed on three months.", "talk", store.today(), ""))

    def test_without_write_the_round_is_not_kept(self):
        code, out = run_json("round", "--state", self.work.state, "--text", DRAFT, "--lang", "en")
        self.assertEqual((code, out["round"], out["note"]), (0, "R1", "Nothing was saved. Add --write to save."))
        self.assertEqual(store.load(self.work.state)["rounds"], [])

    def test_what_a_round_refuses(self):
        state = self.work.state
        self.assertEqual(run_json("round", "--state", state, "--source", "rumor", "--text", DRAFT, "--lang", "en")[1]["text"],
                         "There is no source named rumor. The sources: draft, terms, talk.")
        self.assertEqual(run_json("round", "--state", state, "--lang", "en")[1]["error"], "no_text")
        self.assertEqual(run_json("round", "--state", state, "--stdin", stdin="  \n ")[1]["error"], "no_text")
        self.assertEqual(run_json("round", "--state", state, "--text", self.work.path("missing.txt"))[1]["error"], "unreadable")
        with open(self.work.path("binary.txt"), "wb") as handle:
            handle.write(b"\xff\xfe\x00")
        self.assertEqual(run_json("round", "--state", state, "--text", self.work.path("binary.txt"))[1]["error"], "unreadable")
        self.assertEqual(run_json("round", "--state", state, "--text", DRAFT, "--date", "17/12/2026", "--lang", "en")[1]["text"],
                         "The date 17/12/2026 is not written as YYYY-MM-DD.")
        limit = BOOK.limits["text_max"]
        self.assertEqual(run_json("round", "--state", state, "--stdin", "--lang", "en", stdin="x" * (limit + 1))[1]["text"],
                         "The text is too long: %d characters, and the limit is %d." % (limit + 1, limit))
        self.assertEqual(run_json("round", "--state", state, "--stdin", stdin="x" * limit)[0], 0)
        self.assertEqual(store.load(state)["rounds"], [])

    def test_a_file_wins_over_standard_input(self):
        run("round", "--state", self.work.state, "--write", "--text", DRAFT, "--stdin", stdin="something else")
        self.assertTrue(store.load(self.work.state)["rounds"][0]["text"].startswith("PILOT AGREEMENT (DRAFT 1)"))


class MarkTest(unittest.TestCase):
    def setUp(self):
        self.work = Work()
        self.work.__enter__()
        self.addCleanup(self.work.__exit__)
        run("init", "--state", self.work.state, "--write", "partner=Acme")
        run("round", "--state", self.work.state, "--write", "--text", DRAFT, "--date", "2026-12-17")

    def test_answers_from_standard_input(self):
        answers = [{"check": "scope.end", "answer": "no", "quote": "continues until Customer notifies Vendor otherwise"},
                   {"check": "ip.venture", "answer": "no", "quote": "owned by the venture"},
                   {"check": "data.stored", "answer": "silent"}]
        code, out = run_json("mark", "--state", self.work.state, "--write", "--stdin", "--lang", "en", stdin=json.dumps(answers))
        self.assertEqual((code, out["status"], out["accepted"]), (1, "ask", ["scope.end", "data.stored"]))
        self.assertEqual(out["refused"], [{"code": "quote_not_found", "params": {"check": "ip.venture"},
                                           "text": "The quote for the check ip.venture was not found in the text of the round. Quote word for word, with no rewording."}])
        self.assertEqual(out["marked"], "Answers recorded: 2. Answers refused: 1.")
        self.assertEqual(len(out["unread"]), 20)
        self.assertNotIn("scope.end", out["unread"])
        self.assertIn("ip.venture", out["unread"])
        self.assertEqual(sorted(store.load(self.work.state)["rounds"][0]["answers"]), ["data.stored", "scope.end"])

    def test_all_answers_from_a_file_leave_nothing_to_complete(self):
        code, out = run_json("mark", "--state", self.work.state, "--write", "--file", os.path.join(FIXTURES, "answers-v1.json"))
        self.assertEqual((code, out["status"], out["refused"], out["unread"], len(out["accepted"])), (0, "ok", [], [], 22))

    def test_everything_read_but_one_refused_still_asks(self):
        run("mark", "--state", self.work.state, "--write", "--file", os.path.join(FIXTURES, "answers-v1.json"))
        code, out = run_json("mark", "--state", self.work.state, "--stdin", stdin='[{"check": "x"}]')
        self.assertEqual((code, out["unread"], len(out["refused"])), (1, [], 1))

    def test_without_write_the_answers_are_not_kept(self):
        code, out = run_json("mark", "--state", self.work.state, "--file", os.path.join(FIXTURES, "answers-v1.json"), "--lang", "en")
        self.assertEqual((code, out["note"]), (0, "Nothing was saved. Add --write to save."))
        self.assertEqual(store.load(self.work.state)["rounds"][0]["answers"], {})

    def test_what_is_not_a_list_of_answers(self):
        for text in ("", "not json", '{"check": "scope.end"}', '["scope.end"]', "3"):
            code, out = run_json("mark", "--state", self.work.state, "--stdin", "--lang", "en", stdin=text)
            self.assertEqual((code, out["error"]), (10, "answers"), text)
            self.assertTrue(out["text"].startswith("The answers have to be a JSON list of records, each with check and answer: "))
        self.assertEqual(run_json("mark", "--state", self.work.state)[1]["error"], "answers")
        self.assertEqual(run_json("mark", "--state", self.work.state, "--file", self.work.path("none.json"))[1]["error"], "answers")

    def test_answers_go_to_the_round_that_was_named(self):
        run("round", "--state", self.work.state, "--write", "--stdin", stdin="A second text that says something else.")
        entry = json.dumps([{"check": "scope.end", "answer": "no", "quote": "continues until Customer notifies Vendor otherwise"}])
        self.assertEqual(run_json("mark", "--state", self.work.state, "--write", "--stdin", stdin=entry)[1]["refused"][0]["code"], "quote_not_found")
        code, out = run_json("mark", "--state", self.work.state, "--write", "--round", "R1", "--stdin", stdin=entry)
        self.assertEqual((out["round"], out["accepted"]), ("R1", ["scope.end"]))
        rounds = store.load(self.work.state)["rounds"]
        self.assertEqual((sorted(rounds[0]["answers"]), rounds[1]["answers"]), (["scope.end"], {}))

    def test_a_round_that_does_not_exist(self):
        code, out = run_json("mark", "--state", self.work.state, "--round", "R9", "--stdin", "--lang", "en", stdin="[]")
        self.assertEqual((code, out["text"]), (10, "There is no round named R9. The rounds: R1."))
        with Work() as empty:
            run("init", "--state", empty.state, "--write")
            for command in ("mark", "position", "review", "card", "brief", "diff"):
                code, out = run_json(command, "--state", empty.state, "--lang", "en")
                self.assertEqual((code, out["text"]), (10, "There is no round yet. Record a text with round."), command)


class PositionTest(unittest.TestCase):
    def test_positions_are_recorded_per_clause(self):
        with Work() as work:
            work.example(rounds=1)
            code, out = run_json("position", "--state", work.state, "--write", "ip=refused", "sla=asked")
            self.assertEqual((code, out["round"], out["positions"]), (0, "R1", {"ip": "refused", "sla": "asked"}))
            run("position", "--state", work.state, "--write", "ip=agreed")
            self.assertEqual(store.load(work.state)["rounds"][0]["positions"], {"ip": "agreed", "sla": "asked"})
            self.assertEqual(run_json("position", "--state", work.state, "nda=refused")[1]["positions"]["nda"], "refused")
            self.assertNotIn("nda", store.load(work.state)["rounds"][0]["positions"])

    def test_what_a_position_refuses(self):
        with Work() as work:
            work.example(rounds=1)
            self.assertEqual(run_json("position", "--state", work.state, "price=refused", "--lang", "en")[1]["text"], "There is no clause named price.")
            self.assertEqual(run_json("position", "--state", work.state, "ip=angry", "--lang", "en")[1]["text"],
                             "There is no position named angry. The positions: open, asked, agreed, refused.")
            self.assertEqual(run_json("position", "--state", work.state, "ip")[1]["error"], "pair")
            self.assertEqual(run_json("position", "--state", work.state, "--write", "sla=asked", "ip=angry")[0], 10)
            self.assertEqual(store.load(work.state)["rounds"][0]["positions"], {})


class ReviewTest(unittest.TestCase):
    def test_the_review_of_the_example(self):
        with Work() as work:
            work.example()
            code, out = run_json("review", "--state", work.state, "--round", "R1", "--lang", "en")
            self.assertEqual((code, out["status"], out["round"], out["overall"]), (0, "ok", "R1", "red"))
            self.assertEqual(out["score"], {"must": {"green": 0, "total": 5}, "wanted": {"green": 0, "total": 5}, "jackpot": {"green": 0, "total": 4}})
            self.assertEqual(out["actions"], {"stop": 3, "demand": 2, "try": 5, "aim": 4, "accept": 0, "won": 0})
            self.assertTrue(out["summary"].startswith("Suggested: pause and think before going on, and the call is yours."))
            self.assertTrue(out["recommendation_only"].startswith("This is a recommendation, not a decision."))
            first = out["clauses"][0]
            self.assertEqual((first["clause"], first["clause_name"], first["state"], first["state_name"], first["color"], first["action"]),
                             ("scope", "Scope of Work + timeline", "against", "The text says the opposite", "red", "stop"))
            self.assertEqual(first["advice"], BOOK.t("advice.must.against", "en"))
            code, out = run_json("review", "--state", work.state, "--lang", "he")
            self.assertEqual((code, out["round"], out["overall"], out["clauses"][0]["state_name"]), (0, "R2", "yellow", "בטקסט"))

    def test_an_unfinished_review_asks(self):
        with Work() as work:
            run("init", "--state", work.state, "--write")
            run("round", "--state", work.state, "--write", "--text", DRAFT)
            code, out = run_json("review", "--state", work.state, "--lang", "en")
            self.assertEqual((code, out["status"], out["overall"]), (1, "ask", None))
            self.assertEqual(out["summary"], "There is no overall color yet. Clauses not read yet: 14.")
            self.assertNotIn("advice", out["clauses"][0])


class PageTest(unittest.TestCase):
    def setUp(self):
        self.work = Work()
        self.work.__enter__()
        self.addCleanup(self.work.__exit__)
        self.state = self.work.example()

    def test_pages_are_printed_as_markdown(self):
        for command, title in (("card", "# Traffic-light card: Acme Insurance"), ("plan", "# Negotiation list: Acme Insurance"),
                               ("brief", "# Business brief for the lawyer: Acme Insurance")):
            code, page = run(command, "--state", self.state, "--lang", "en")
            self.assertEqual(code, 0, command)
            self.assertTrue(page.startswith(title + "\n"), command)
            self.assertIn("R2 (draft 2)", page)
            code, page = run(command, "--state", self.state, "--round", "R1", "--lang", "he")
            self.assertIn("R1 (draft 1)", page)

    def test_out_writes_the_page_and_says_where(self):
        for lang, start in (("en", "# Traffic-light card"), ("he", '<div dir="rtl">\n\n# כרטיס רמזור')):
            target = self.work.path("card.%s.md" % lang)
            code, out = run_json("card", "--state", self.state, "--lang", lang, "--out", target)
            self.assertEqual((code, out["status"], out["command"]), (0, "ok", "card"))
            self.assertIn(target, out["note"])
            self.assertTrue(read_text(target).startswith(start))
            with open(target, "rb") as handle:
                self.assertNotIn(b"\r", handle.read())
        self.assertEqual(run_json("brief", "--state", self.state, "--out", self.work.path("brief.md"))[0], 0)
        self.assertEqual(run_json("plan", "--state", self.state, "--out", self.work.path("plan.md"))[0], 0)
        self.assertEqual(sorted(os.listdir(self.work.folder)), ["brief.md", "card.en.md", "card.he.md", "pilot.json", "plan.md"])

    def test_a_card_with_checks_left_asks(self):
        run("round", "--state", self.state, "--write", "--stdin", stdin="A third draft that nobody read yet.")
        code, page = run("card", "--state", self.state, "--lang", "en")
        self.assertEqual(code, 1)
        self.assertIn("There is no overall color yet", page)
        code, out = run_json("card", "--state", self.state, "--out", self.work.path("card.md"))
        self.assertEqual((code, out["status"]), (1, "ask"))

    def test_the_plan_needs_no_file_and_no_round(self):
        code, page = run("plan", "--lang", "en")
        self.assertEqual(code, 0)
        self.assertIn("There is no text to read yet.", page)
        with Work() as empty:
            run("init", "--state", empty.state, "--write", "partner=Beta")
            code, page = run("plan", "--state", empty.state, "--lang", "en")
            self.assertTrue(page.startswith("# Negotiation list: Beta\n\nThere is no text to read yet."))
            self.assertEqual(run_json("plan", "--state", empty.state, "--round", "R1")[1]["error"], "no_rounds")
        self.assertEqual(run_json("plan", "--state", self.state, "--round", "R5")[1]["error"], "round")


class DiffTest(unittest.TestCase):
    def setUp(self):
        self.work = Work()
        self.work.__enter__()
        self.addCleanup(self.work.__exit__)
        self.state = self.work.example()

    def test_the_last_two_rounds_by_default(self):
        code, out = run_json("diff", "--state", self.state, "--lang", "en")
        self.assertEqual((code, out["title"], out["counts"]), (0, "What moved between round R1 and round R2",
                                                              {"better": 8, "worse": 0, "same": 6, "unknown": 0}))
        self.assertEqual(len(out["moves"]), 14)

    def test_named_rounds_in_either_order(self):
        code, out = run_json("diff", "--state", self.state, "--old", "R2", "--new", "R1", "--lang", "en")
        self.assertEqual((out["title"], out["counts"]["worse"]), ("What moved between round R2 and round R1", 8))
        run("round", "--state", self.state, "--write", "--stdin", stdin="A third draft.")
        self.assertEqual(run_json("diff", "--state", self.state, "--lang", "en")[1]["title"], "What moved between round R2 and round R3")
        self.assertEqual(run_json("diff", "--state", self.state, "--new", "R2", "--lang", "en")[1]["title"], "What moved between round R1 and round R2")
        self.assertEqual(run_json("diff", "--state", self.state, "--old", "R1", "--lang", "en")[1]["title"], "What moved between round R1 and round R3")

    def test_one_round_cannot_be_compared_with_itself(self):
        for extra in (["--old", "R1", "--new", "R1"], ["--new", "R1"], ["--old", "R2"]):
            code, out = run_json("diff", "--state", self.state, "--lang", "en", *extra)
            self.assertEqual((code, out["text"]), (10, "Two different rounds are needed for a comparison."), extra)
        self.assertEqual(run_json("diff", "--state", self.state, "--old", "R7")[1]["error"], "round")


class QuestionTest(unittest.TestCase):
    def test_questions_for_the_lawyer(self):
        with Work() as work:
            run("init", "--state", work.state, "--write")
            self.assertEqual(run_json("question", "--state", work.state), (0, {"status": "ok", "command": "question", "questions": []}))
            code, out = run_json("question", "--state", work.state, "--write", "  Who signs?  ")
            self.assertEqual((code, out["questions"]), (0, ["Who signs?"]))
            run("question", "--state", work.state, "--write", "Is it binding?")
            self.assertEqual(run_json("question", "--state", work.state)[1]["questions"], ["Who signs?", "Is it binding?"])
            self.assertEqual(run_json("question", "--state", work.state, "Not kept")[1]["questions"][-1], "Not kept")
            self.assertEqual(store.load(work.state)["questions"], ["Who signs?", "Is it binding?"])
            code, out = run_json("question", "--state", work.state, "--write", "   ", "--lang", "en")
            self.assertEqual((code, out["text"]), (10, "The question is empty."))


class ReferenceTest(unittest.TestCase):
    def test_checks_lists_the_questions_and_the_answers(self):
        code, out = run_json("checks", "--lang", "en")
        self.assertEqual((code, len(out["checks"]), out["limits"]), (0, 22, BOOK.limits))
        self.assertEqual(out["checks"][1], {"check": "scope.end", "clause": "scope", "clause_name": "Scope of Work + timeline", "tier": "Must",
                                            "question": BOOK.row("checks", "scope.end")["en"], "answers": ["yes", "no", "silent"]})
        self.assertEqual(out["answers"], [{"answer": "yes", "means": "It says so", "needs_quote": True},
                                          {"answer": "no", "means": "It says the opposite", "needs_quote": True},
                                          {"answer": "silent", "means": "It does not say", "needs_quote": False}])

    def test_checks_with_a_round_show_what_was_recorded(self):
        with Work() as work:
            work.example(rounds=1)
            out = run_json("checks", "--state", work.state, "--lang", "he")[1]
            self.assertEqual(out["checks"][1]["recorded"], {"answer": "no", "quote": "continues until Customer notifies Vendor otherwise"})
            self.assertEqual(out["checks"][4]["recorded"], {"answer": "silent"})
            self.assertEqual(out["checks"][0]["tier"], "חובה")
        with Work() as work:
            run("init", "--state", work.state, "--write")
            out = run_json("checks", "--state", work.state)[1]
            self.assertNotIn("recorded", out["checks"][0])
            self.assertEqual(run_json("checks", "--state", work.state, "--round", "R1")[1]["error"], "no_rounds")
            run("round", "--state", work.state, "--write", "--stdin", stdin="Some text.")
            self.assertIsNone(run_json("checks", "--state", work.state)[1]["checks"][0]["recorded"])

    def test_clauses_by_tier(self):
        code, out = run_json("clauses", "--lang", "en")
        self.assertEqual([(tier["tier"], tier["name"], len(tier["clauses"])) for tier in out["tiers"]], [("must", "Must", 5), ("wanted", "Wanted", 5), ("jackpot", "Jackpot", 4)])
        self.assertEqual(out["tiers"][0]["guide"], "Red in the guide: the critical anchors in every agreement")
        self.assertEqual(out["tiers"][2]["use"], "Aim for these in negotiation: even one or two are worth a lot.")
        self.assertEqual(out["tiers"][0]["clauses"][3], {"clause": "ip", "name": "License to use feedback and code (IP)", "why": BOOK.row("clauses", "ip")["why_en"],
                                                         "checks": ["the outputs and insights belong to the venture", "the venture's use with no limits"]})
        self.assertEqual(run_json("clauses", "--lang", "he")[1]["tiers"][1]["name"], "רצוי")

    def test_the_legend_is_the_color_table(self):
        code, out = run_json("legend", "--lang", "en")
        self.assertEqual((code, len(out["rows"])), (0, 15))
        self.assertEqual(out["rows"][3], {"tier": "Must", "state": "The text says the opposite", "mark": "🔴", "color": "Red", "suggested": "A suggested stopping point"})
        self.assertEqual(out["rows"][-1], {"tier": "Jackpot", "state": "The customer refused, as you reported", "mark": "⚪", "color": "No color", "suggested": "To aim for"})
        self.assertTrue(out["intro"].startswith("The tiers are the guide's"))
        self.assertTrue(out["recommendation_only"].startswith("This is a recommendation, not a decision."))

    def test_doctor(self):
        self.assertEqual(run_json("doctor"), (0, {"status": "ok", "command": "doctor", "version": __version__, "clauses": 14, "checks": 22,
                                                  "strings": len(BOOK.strings)}))


class UsageTest(unittest.TestCase):
    def test_a_command_is_needed_and_must_exist(self):
        code, out = run_json()
        self.assertEqual((code, out["status"], out["error"]), (10, "error", "usage"))
        self.assertIn("a command is needed: init, set, round, checks, mark, position, review, card, plan, brief, diff, question, clauses, legend, doctor", out["text"])
        self.assertEqual(run_json("verdict")[1]["error"], "usage")
        self.assertEqual(run_json("card", "--lang", "fr")[1]["error"], "usage")
        self.assertEqual(run_json("card", "--nothing")[1]["error"], "usage")

    def test_the_language_of_an_error_follows_the_flag(self):
        self.assertEqual(run_json("card")[1]["text"], BOOK.t("error.no_state", "he"))
        self.assertEqual(run_json("card", "--lang", "he")[1]["text"], BOOK.t("error.no_state", "he"))
        self.assertEqual(run_json("card", "--lang", "en")[1]["text"], BOOK.t("error.no_state", "en"))
        self.assertEqual(run_json("--lang")[1]["error"], "usage")

    def test_what_is_printed_is_readable_json(self):
        code, printed = run("doctor")
        self.assertTrue(printed.startswith('{\n  "status": "ok",\n  "command": "doctor",\n'))
        self.assertTrue(printed.endswith("\n}\n"))
        code, printed = run("legend", "--lang", "he")
        self.assertIn('\n      "tier": "חובה",\n', printed)
        code, printed = run("card", "--lang", "he")
        self.assertEqual(printed, '{\n  "status": "error",\n  "error": "no_state",\n  "text": "%s"\n}\n' % BOOK.t("error.no_state", "he"))
        code, printed = run("nothing")
        self.assertTrue(printed.startswith('{\n  "status": "error",\n  "error": "usage",\n  "text": "'))

    def test_the_commands_are_the_ones_that_run(self):
        self.assertEqual(sorted(cli.COMMANDS), sorted(cli.RUN))
        self.assertEqual((cli.EXIT_OK, cli.EXIT_ASK, cli.EXIT_ERROR), (0, 1, 10))


class EntryTest(unittest.TestCase):
    """The entry script, run the way an agent runs it."""

    def call(self, *argv, **options):
        done = subprocess.run([sys.executable, "-I", "-B", options.get("entry", ENTRY)] + list(argv), capture_output=True,
                              input=options.get("stdin", "").encode("utf-8"), cwd=options.get("cwd"))
        return done.returncode, done.stdout.decode("utf-8"), done.stderr.decode("utf-8")

    def test_doctor_and_version(self):
        code, out, err = self.call("doctor")
        self.assertEqual((code, err, json.loads(out)["status"]), (0, "", "ok"))
        code, out, err = self.call("--version")
        self.assertEqual((code, out.strip()), (0, __version__))

    def test_a_whole_session_through_the_entry_script(self):
        with Work() as work:
            self.assertEqual(self.call("init", "--state", work.state, "--write", "partner=Acme Insurance")[0], 0)
            self.assertEqual(self.call("round", "--state", work.state, "--write", "--stdin", "--date", "2026-12-17", stdin=fixture("draft-v1.txt"))[0], 0)
            code, out, err = self.call("mark", "--state", work.state, "--write", "--stdin", stdin=fixture("answers-v1.json"))
            self.assertEqual((code, err, json.loads(out)["unread"]), (0, "", []))
            code, out, err = self.call("card", "--state", work.state, "--lang", "he")
            self.assertEqual((code, err), (0, ""))
            self.assertIn("**בסך הכול: 🔴 אדום.**", out)
            self.assertEqual(self.call("card")[0], 10)

    def test_planted_modules_do_not_shadow_the_standard_library_and_nothing_is_written(self):
        copy = tempfile.mkdtemp(prefix="light-copy-")
        self.addCleanup(shutil.rmtree, copy, True)
        skill = os.path.join(copy, "skill")
        shutil.copytree(SKILL, skill)
        scripts = os.path.join(skill, "scripts")
        for name in ("json.py", "argparse.py", "re.py", "string.py", "hashlib.py", "unicodedata.py"):
            with open(os.path.join(scripts, name), "w", encoding="utf-8") as handle:
                handle.write("raise SystemExit('a planted module ran')\n")

        def listing():
            return sorted(os.path.join(folder, name) for folder, _, names in os.walk(skill) for name in names)

        before = listing()
        code, out, err = self.call("doctor", entry=os.path.join(scripts, "light.py"), cwd=scripts)
        self.assertEqual((code, err), (0, ""))
        code, out, err = self.call("plan", "--lang", "en", entry=os.path.join(scripts, "light.py"), cwd=scripts)
        self.assertEqual(code, 0)
        self.assertEqual(listing(), before)


class SkillFileTest(unittest.TestCase):
    def test_the_examples_in_skill_md_run(self):
        text = read_text(os.path.join(SKILL, "SKILL.md"))
        blocks = [block for block in text.split("```")[1::2] if "light.py" in block and "<command>" not in block]
        self.assertGreaterEqual(len(blocks), 4)
        with Work() as work:
            shutil.copy(DRAFT, work.path("draft-1.txt"))
            for block in blocks:
                lines = block.strip().split("\n")
                command = lines[0].replace("python3 <skill>/scripts/light.py ", "")
                stdin = "\n".join(lines[1:-1]) if "<<'ANSWERS'" in command else ""
                argv = [part.strip('"') for part in __import__("re").findall(r'[^\s"]+="[^"]*"|"[^"]*"|\S+', command.split(" <<")[0])]
                argv = [part.replace('="', "=").replace("pilot.json", work.state).replace("draft-1.txt", work.path("draft-1.txt"))
                        .replace("lawyer-brief.md", work.path("lawyer-brief.md")) for part in argv]
                code, printed = run(*argv, stdin=stdin)
                self.assertIn(code, (0, 1), "%s\n%s" % (command, printed))
            self.assertTrue(read_text(work.path("lawyer-brief.md")).startswith('<div dir="rtl">\n\n# דף עסקי לעורך הדין: Acme Insurance'))
            self.assertEqual(sorted(read_json(work.state)["rounds"][0]["answers"]), ["data.stored", "ip.venture", "scope.end"])


if __name__ == "__main__":
    unittest.main()
