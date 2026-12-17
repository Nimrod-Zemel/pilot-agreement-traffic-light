"""The tables: they are sound, the self-check notices when they are not, and they say what the guide says."""

import ast
import os
import re
import unittest

from helpers import BOOK, ROOT, SCRIPTS, SKILL, fresh, read_json, read_text
from light_engine import cli, tables

GUIDE = os.path.join(ROOT, "docs", "guide")
HEBREW = re.compile("[%s-%s]" % (chr(0x0590), chr(0x05FF)))
ENGINE = os.path.join(SCRIPTS, "light_engine")
FAMILIES = ("card.col_", "standing.", "checked.", "unchecked.", "diff.", "error.", "refused.")


def literals():
    """Every string the engine's code holds."""
    found = set()
    for leaf in sorted(os.listdir(ENGINE)):
        if leaf.endswith(".py"):
            for node in ast.walk(ast.parse(read_text(os.path.join(ENGINE, leaf)))):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    found.add(node.value)
    return found


class SoundTest(unittest.TestCase):
    def test_the_tables_have_no_problems(self):
        self.assertEqual(tables.problems(BOOK), [])

    def test_the_shape_of_the_guide(self):
        tiers = [clause["tier"] for clause in BOOK.tables["clauses"]]
        self.assertEqual(BOOK.ids("tiers"), ["must", "wanted", "jackpot"])
        self.assertEqual(tiers, ["must"] * 5 + ["wanted"] * 5 + ["jackpot"] * 4)
        self.assertEqual(len(BOOK.tables["checks"]), 22)
        for clause in BOOK.ids("clauses"):
            self.assertIn(len(BOOK.checks_of(clause)), (1, 2, 3, 4), clause)
        self.assertEqual([check["clause"] for check in BOOK.tables["checks"]],
                         sorted([check["clause"] for check in BOOK.tables["checks"]], key=BOOK.ids("clauses").index))

    def test_the_color_table_is_the_one_the_author_approved(self):
        """17 December 2026: red only for a must clause the text turns around or the customer refused, and a missing jackpot has no color."""
        self.assertEqual(BOOK.tables["verdict"], {
            "must": {"met": "green", "partial": "yellow", "absent": "yellow", "against": "red", "refused": "red"},
            "wanted": {"met": "green", "partial": "yellow", "absent": "yellow", "against": "yellow", "refused": "yellow"},
            "jackpot": {"met": "green", "partial": "white", "absent": "white", "against": "white", "refused": "white"}})
        self.assertEqual(BOOK.tables["overall"], ["red", "yellow", "green"])
        self.assertEqual(BOOK.tables["actions"], {"must": {"green": "accept", "yellow": "demand", "red": "stop"},
                                                  "wanted": {"green": "accept", "yellow": "try"},
                                                  "jackpot": {"green": "won", "white": "aim"}})

    def test_a_term_can_be_turned_around_and_a_presence_cannot(self):
        self.assertEqual(BOOK.tables["kinds"], {"presence": ["yes", "silent"], "term": ["yes", "no", "silent"]})
        self.assertEqual([row["quote"] for row in BOOK.tables["answers"]], [True, True, False])
        for check in BOOK.tables["checks"]:
            says_no = "Answer no when" in check["en"]
            self.assertEqual(says_no, check["kind"] == "term", check["id"])
            self.assertEqual("התשובה לא כש" in check["he"], check["kind"] == "term", check["id"])
            self.assertEqual(BOOK.allowed(check), BOOK.tables["kinds"][check["kind"]])

    def test_lookups(self):
        self.assertEqual(BOOK.name("tiers", "must", "en"), "Must")
        self.assertEqual(BOOK.row("colors", "red")["mark"], "🔴")
        self.assertEqual([check["id"] for check in BOOK.checks_of("ip")], ["ip.venture", "ip.unlimited"])
        self.assertEqual(BOOK.t("card.title", "en", partner="Acme"), "Traffic-light card: Acme")
        with self.assertRaises(KeyError):
            BOOK.row("colors", "blue")
        self.assertEqual(tables.blanks("{b} and {a} and {a}, no {{c}}"), ["a", "b"])


class SelfCheckTest(unittest.TestCase):
    """Break one thing in a copy of the tables, and the self-check names it."""

    def broken(self, change):
        book = fresh()
        change(book)
        return tables.problems(book)

    def expect(self, change, sentence):
        found = self.broken(change)
        self.assertIn(sentence, found)

    def test_ids(self):
        self.expect(lambda b: b.tables["clauses"].append(dict(b.tables["clauses"][0])), "an id appears twice in clauses")
        self.expect(lambda b: b.tables["colors"].append(dict(b.tables["colors"][0])), "an id appears twice in colors")

    def test_clauses_and_checks(self):
        self.expect(lambda b: b.tables["clauses"][0].update(tier="soon"), "clause scope has an unknown tier")
        self.expect(lambda b: b.tables["checks"].__delitem__(slice(0, 2)), "clause scope has no check")
        self.expect(lambda b: b.tables["checks"][0].update(clause="nothing"), "check scope.defined belongs to no clause")
        self.expect(lambda b: b.tables["checks"][0].update(clause="data"), "check scope.defined is not named after its clause")
        self.expect(lambda b: b.tables["checks"][0].update(id="scopedefined"), "check scopedefined is not named after its clause")
        self.expect(lambda b: b.tables["checks"][0].update(kind="guess"), "check scope.defined has an unknown kind")
        self.expect(lambda b: b.tables["kinds"].update(term=["yes", "perhaps"]), "kind term allows an unknown answer")
        self.expect(lambda b: b.tables["kinds"].update(term=[]), "kind term allows an unknown answer")

    def test_the_color_table(self):
        self.expect(lambda b: b.tables["verdict"].pop("jackpot"), "verdict does not cover exactly the tiers")
        self.expect(lambda b: b.tables["actions"].update(extra={}), "actions does not cover exactly the tiers")
        self.expect(lambda b: b.tables["verdict"]["must"].pop("refused"), "verdict of must does not cover exactly the states")
        self.expect(lambda b: b.tables["verdict"]["must"].update(unread="white"), "verdict of must does not cover exactly the states")
        self.expect(lambda b: b.tables["verdict"]["must"].update(met="blue"), "verdict of must names an unknown color")
        self.expect(lambda b: b.tables["verdict"]["wanted"].update(against="red"), "no action for a wanted clause that is red")
        self.expect(lambda b: b.tables["actions"]["must"].update(red="run"), "no action for a must clause that is red")
        self.expect(lambda b: b.strings.pop("advice.jackpot.refused"), "no advice for a jackpot clause that is refused")
        self.expect(lambda b: b.tables["overall"].append("white"), "the overall order names a color with no text: white")
        self.expect(lambda b: b.tables["overall"].append("blue"), "the overall order names a color with no text: blue")
        self.expect(lambda b: b.tables["states"].pop(), "the states do not name the unread one")

    def test_limits(self):
        sentence = "the limits are not three rising whole numbers"
        self.expect(lambda b: b.limits.update(quote_min=0), sentence)
        self.expect(lambda b: b.limits.update(quote_min=300), sentence)
        self.expect(lambda b: b.limits.update(quote_max=400000), sentence)
        self.expect(lambda b: b.limits.update(quote_max=12.5), sentence)
        self.expect(lambda b: b.limits.update(text_max=True), sentence)
        self.expect(lambda b: b.limits.pop("text_max"), sentence)
        self.assertEqual(self.broken(lambda b: b.limits.update(quote_min=1, quote_max=2, text_max=3)), [])

    def test_strings(self):
        self.expect(lambda b: b.strings["card.title"].pop("he"), "string card.title is not in exactly the two languages")
        self.expect(lambda b: b.strings["card.title"].update(fr="x"), "string card.title is not in exactly the two languages")
        self.expect(lambda b: b.strings["card.title"].update(en="Card"), "string card.title leaves different blanks in the two languages")
        self.expect(lambda b: b.strings["plan.none"].update(en="  "), "plan.none is empty in en")
        self.expect(lambda b: b.tables["clauses"][3].update(why_he=""), "clauses.ip.why_he is empty in he")
        for code in (0x2013, 0x2014, 0x2015):
            self.expect(lambda b: b.strings["plan.none"].update(he="אין " + chr(code)), "plan.none holds a long dash")
        self.expect(lambda b: b.tables["checks"][0].update(short_en="a " + chr(0x2014) + " b"), "checks.scope.defined.short_en holds a long dash")

    def test_tone_no_order_enters_the_advice(self):
        self.expect(lambda b: b.strings["advice.must.against"].update(en=BOOK.strings["advice.must.against"]["en"] + " You MUST walk away."),
                    "advice.must.against (en) gives an order: you must")
        self.expect(lambda b: b.strings["advice.wanted.met"].update(he="אפשר לקבל, אבל אסור לוותר."), "advice.wanted.met (he) gives an order: אסור")
        self.expect(lambda b: b.strings["standing.unique"].update(en="Never sign a red."), "standing.unique (en) gives an order: never")
        self.expect(lambda b: b.strings["overall.green"].update(en="Suggested: fine. Do not sign yet."), "overall.green (en) gives an order: do not sign")
        self.assertEqual(self.broken(lambda b: b.strings["error.answers"].update(en="{detail} have to be a list")), [])

    def test_tone_every_piece_of_advice_reads_as_a_suggestion(self):
        self.expect(lambda b: b.strings["advice.jackpot.absent"].update(en="Not in the text."), "advice.jackpot.absent (en) does not read as a suggestion")
        self.expect(lambda b: b.strings["overall.yellow"].update(he="יש על מה לדבר. {demand} {tries}"), "overall.yellow (he) does not read as a suggestion")
        self.assertEqual(self.broken(lambda b: b.strings["overall.incomplete"].update(en="No color yet: {unread}.")), [])
        self.assertEqual(self.broken(lambda b: b.strings["standing.business"].update(en="A business view only.")), [])

    def test_tone_a_red_leaves_the_call_with_the_founder(self):
        self.expect(lambda b: b.strings["advice.must.against"].update(en="Suggested: stop here."),
                    "advice.must.against (en) does not leave the call with the founder")
        self.expect(lambda b: b.strings["advice.must.refused"].update(he="המלצה: לעצור."), "advice.must.refused (he) does not leave the call with the founder")
        self.expect(lambda b: b.strings["overall.red"].update(en="Suggested: pause. {stop} {demand} {tries}"),
                    "overall.red (en) does not leave the call with the founder")
        self.assertEqual(self.broken(lambda b: b.strings["advice.must.absent"].update(en="Suggested: ask to add it.")), [])
        found = self.broken(lambda b: (b.tables["verdict"]["wanted"].update(against="red"), b.tables["actions"]["wanted"].update(red="stop")))
        self.assertEqual(found, ["advice.wanted.against (he) does not leave the call with the founder",
                                 "advice.wanted.against (en) does not leave the call with the founder"])

    def test_the_tone_words_come_from_the_table(self):
        self.expect(lambda b: b.tables["tone"]["forbidden"]["en"].append("WORTH"), "advice.must.met (en) gives an order: WORTH")
        found = self.broken(lambda b: b.tables["tone"]["suggests"].update(en=["perhaps"]))
        self.assertIn("overall.green (en) does not read as a suggestion", found)
        self.assertNotIn("overall.green (he) does not read as a suggestion", found)


class StringsTest(unittest.TestCase):
    def test_no_string_is_dead_and_none_is_missing(self):
        found = literals()
        used = {key for key in BOOK.strings if key in found}
        for family in FAMILIES:
            self.assertIn(family, found, family)
            used |= {family + leaf for leaf in found if family + leaf in BOOK.strings}
        used |= {"advice.%s.%s" % (tier, state) for tier in BOOK.tables["verdict"] for state in BOOK.tables["verdict"][tier]}
        used |= {"overall." + color for color in BOOK.tables["overall"]}
        for pattern in ("advice.%s.%s", "overall."):
            self.assertIn(pattern, found)
        self.assertEqual(sorted(BOOK.strings), sorted(used))

    def test_every_problem_a_command_can_raise_has_a_sentence(self):
        source = read_text(os.path.join(ENGINE, "cli.py"))
        codes = set(re.findall(r'Problem\("([a-z_]+)"', source))
        self.assertGreaterEqual(len(codes), 15)
        self.assertEqual(sorted("error." + code for code in codes if code != "usage"),
                         sorted(key for key in BOOK.strings if key.startswith("error.")))
        refusals = set(re.findall(r'return "([a-z_]+)", \{', read_text(os.path.join(ENGINE, "evidence.py"))))
        self.assertEqual(sorted("refused." + code for code in refusals), sorted(key for key in BOOK.strings if key.startswith("refused.")))

    def test_each_language_is_written_in_its_own_letters(self):
        for where, lang, text in tables._texts(BOOK):
            if lang == "en":
                self.assertIsNone(HEBREW.search(text), where)
            elif not where.startswith(("clauses.scope.he", "clauses.exit.he")):
                self.assertIsNotNone(HEBREW.search(text), where)

    def test_the_texts_the_self_check_reads_are_all_of_them(self):
        seen = {where for where, _lang, _text in tables._texts(BOOK)}
        self.assertEqual(len(seen), len(BOOK.strings) + 3 * 6 + 14 * 4 + 22 * 4 + 2 * (3 + 3 + 4 + 6 + 4 + 6))
        self.assertIn("checks.ip.venture.short_he", seen)
        self.assertIn("tiers.must.guide_en", seen)


class GuideTest(unittest.TestCase):
    def table_rows(self, leaf):
        rows = re.findall(r"^\| \d+ \| \*\*(.+?)\*\* \|", read_text(os.path.join(GUIDE, leaf)), re.M)
        return [row.replace("\\\\", "\\").replace("  ", " ") for row in rows]

    def test_the_fourteen_clause_names_are_the_guides_word_for_word(self):
        coverage = read_json(os.path.join(GUIDE, "coverage.json"))
        self.assertEqual([(row["table"], row["field"]) for row in coverage["verbatim"]], [("clauses", "he"), ("clauses", "en")])
        for row in coverage["verbatim"]:
            names = self.table_rows(row["copy"])
            self.assertEqual(len(names), 14)
            self.assertEqual([clause[row["field"]] for clause in BOOK.tables["clauses"]], names, row["copy"])

    def test_every_section_of_the_guide_is_accounted_for(self):
        coverage = read_json(os.path.join(GUIDE, "coverage.json"))
        self.assertEqual(coverage["skill"], "pilot-agreement-traffic-light")
        headings = re.findall(r"^## (.+)$", read_text(os.path.join(GUIDE, coverage["reading_copy"])), re.M)
        self.assertEqual([section["heading"] for section in coverage["sections"]], headings)
        self.assertEqual(len(re.findall(r"^## ", read_text(os.path.join(GUIDE, coverage["copies"]["en"])), re.M)), len(headings))
        for section in coverage["sections"]:
            self.assertEqual(section["status"], "engine")
            self.assertGreaterEqual(len(section["where"]), 3)
            for place in section["where"]:
                kind, _colon, name = place.partition(":")
                if kind == "table":
                    self.assertIn(name, BOOK.tables, place)
                elif kind == "command":
                    self.assertIn(name, cli.COMMANDS, place)
                elif kind == "string":
                    self.assertIn(name, BOOK.strings, place)
                else:
                    self.assertEqual(kind, "file", place)
                    self.assertTrue(os.path.isfile(os.path.join(SKILL, name)), place)

    def test_the_tiers_carry_the_guides_own_headings(self):
        for copy, lang in (("pilot-traffic-light.he.md", "he"), ("pilot-traffic-light.en.md", "en")):
            guide = read_text(os.path.join(GUIDE, copy)).casefold()
            for tier in BOOK.tables["tiers"]:
                phrase = tier["guide_" + lang].partition(": ")[2].casefold()
                self.assertTrue(phrase and phrase.replace("a jackpot", "jackpot") in guide.replace("jackpot אם", "ג'קפוט אם"), tier["id"] + lang)

    def test_the_copies_say_where_they_came_from_and_are_not_open_source(self):
        for copy in ("pilot-traffic-light.he.md", "pilot-traffic-light.en.md"):
            self.assertTrue(read_text(os.path.join(GUIDE, copy)).startswith("<!-- Reading copy of the "), copy)
        self.assertIn("**These files are not open source.**", read_text(os.path.join(GUIDE, "README.md")))


if __name__ == "__main__":
    unittest.main()
