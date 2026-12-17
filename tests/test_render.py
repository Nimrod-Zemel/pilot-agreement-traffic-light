"""The pages: the card, the negotiation list, the page for the lawyer and the comparison."""

import io
import os
import unittest

from helpers import BOOK, ROOT, Work, a_round, fixture, fresh, read_text
from light_engine import cli, render, store, verdict

EXAMPLES = os.path.join(ROOT, "docs", "examples")


def data_of(row=None, partner="Acme", pilot="Triage", questions=()):
    return {"schema": store.SCHEMA, "partner": partner, "pilot": pilot, "questions": list(questions), "rounds": [row] if row else []}


class ExampleTest(unittest.TestCase):
    """The pages under docs/examples are what the engine prints for the invented example."""

    def setUp(self):
        self.work = Work()
        self.work.__enter__()
        self.addCleanup(self.work.__exit__)
        self.data = store.load(self.work.example())
        cli.main(["position", "--state", self.work.state, "--write", "sla=asked", "logo=refused"], stdout=io.StringIO())
        self.first, self.second = self.data["rounds"]

    def example(self, name):
        return read_text(os.path.join(EXAMPLES, name))

    def test_the_cards(self):
        for number, row in ((1, self.first), (2, self.second)):
            for lang in ("en", "he"):
                page = cli.as_file(render.card(BOOK, self.data, row, lang), lang)
                self.assertEqual(page, self.example("card-draft-%d.%s.md" % (number, lang)))

    def test_the_first_card_says_what_the_draft_deserves(self):
        page = render.card(BOOK, self.data, self.first, "en")
        self.assertIn("**Overall: 🔴 Red.** Suggested: pause and think before going on, and the call is yours. "
                      "Suggested stopping points: 3. To ask for before signing: 2. To try for: 5.", page)
        self.assertIn("Score: Must 0 of 5 green, Wanted 0 of 5, Jackpot 0 of 4.", page)
        self.assertIn("| 🔴 | License to use feedback and code (IP) | Must | The text says the opposite | A suggested stopping point |", page)
        self.assertIn('- It says the opposite (the outputs and insights belong to the venture): "shall be owned exclusively by Customer"', page)
        self.assertIn("| ⚪ | Payment for the pilot | Jackpot | The text says the opposite | To aim for |", page)
        self.assertLess(page.index("### 🔴 Scope of Work + timeline"), page.index("### 🟡 Access to and use of data"))
        self.assertLess(page.index("### 🟡 Liability cap"), page.index("### ⚪ Payment for the pilot"))

    def test_the_second_card_is_yellow_and_lists_the_green_ones_last(self):
        page = render.card(BOOK, self.data, self.second, "en")
        self.assertIn("**Overall: 🟡 Yellow.** Suggested: there is something to talk about before signing. "
                      "To ask for before signing: 1. To try for: 3.", page)
        self.assertIn("Score: Must 4 of 5 green, Wanted 2 of 5, Jackpot 1 of 4.", page)
        self.assertLess(page.index("### ⚪ Warm referrals"), page.index("### 🟢 Scope of Work + timeline"))
        self.assertIn("| 🟢 | Payment for the pilot | Jackpot | In the text | Secured |", page)

    def test_the_other_pages(self):
        for lang in ("en", "he"):
            self.assertEqual(cli.as_file(render.plan(BOOK, store.new(), None, lang), lang), self.example("first-conversation.%s.md" % lang))
        data = store.load(self.work.state)
        data["questions"] = ["Does the license the customer receives limit us with other insurers?"]
        self.assertEqual(render.plan(BOOK, data, data["rounds"][1], "en"), self.example("negotiation-list.en.md"))
        self.assertEqual(render.brief(BOOK, data, data["rounds"][1], "en"), self.example("lawyer-brief.en.md"))
        moved = render.moves(BOOK, data["rounds"][0], data["rounds"][1], "en")
        page = self.example("what-moved.en.md")
        self.assertEqual(page.split("\n")[:3], ["# What moved between round R1 and round R2", "", moved["summary"]])
        self.assertEqual([line[2:] for line in page.split("\n") if line.startswith("- ")],
                         [move["text"] for move in moved["moves"] if move["direction"] != "same"])

    def test_a_hebrew_page_reads_right_to_left_in_a_file(self):
        page = self.example("card-draft-1.he.md")
        self.assertTrue(page.startswith('<div dir="rtl">\n\n# כרטיס רמזור: Acme Insurance\n'))
        self.assertTrue(page.endswith("\n\n</div>\n"))
        self.assertEqual(cli.as_file("page\n", "en"), "page\n")
        self.assertEqual(cli.as_file("page\n", "he"), '<div dir="rtl">\n\npage\n\n</div>\n')


class CardTest(unittest.TestCase):
    def test_a_card_before_everything_was_read_gives_no_overall_color(self):
        row = a_round({"scope.defined": "yes", "scope.end": "yes", "data.which": "yes"})
        page = render.card(BOOK, data_of(row), row, "en")
        self.assertIn("**There is no overall color yet. Clauses not read yet: 13.**", page)
        self.assertIn("| ? | Access to and use of data | Must | Not read yet |  |", page)
        self.assertIn("### ? Access to and use of data\n\n- Why it matters:", page)
        self.assertIn("- Not read yet: who owns the data, where the data is stored, privacy rules, for example GDPR", page)
        self.assertIn("### 🟢 Scope of Work + timeline\n\nFrom the business side this looks covered", page)
        self.assertNotIn("Overall:", page)

    def test_all_green(self):
        row = a_round(fill="yes")
        page = render.card(BOOK, data_of(row), row, "en")
        self.assertIn("**Overall: 🟢 Green.** Suggested: from the business side it is fine to move on.", page)
        self.assertIn("Score: Must 5 of 5 green, Wanted 5 of 5, Jackpot 4 of 4.", page)
        self.assertNotIn("It does not say", page)

    def test_the_title_falls_back_and_the_label_is_optional(self):
        row = a_round(fill="silent")
        page = render.card(BOOK, data_of(row, partner=""), row, "en")
        self.assertTrue(page.startswith("# Traffic-light card: Pilot agreement\n\nRound R1: A draft the customer sent, 2026-12-17.\n"))
        row["label"] = "v3"
        self.assertIn("Round R1 (v3): A draft the customer sent", render.card(BOOK, data_of(row), row, "en"))

    def test_a_position_is_shown_unless_it_is_open(self):
        row = a_round(positions={"sla": "asked", "ip": "refused", "nda": "open"}, fill="silent")
        page = render.card(BOOK, data_of(row), row, "en")
        self.assertEqual(page.count("- With the customer:"), 2)
        self.assertIn("- With the customer: You asked, and there is no answer yet", page)
        self.assertIn("| 🔴 | License to use feedback and code (IP) | Must | The customer refused, as you reported | A suggested stopping point |", page)
        self.assertIn("As you reported, the customer refused. This is a suggested stopping point", page)

    def test_every_page_ends_with_the_same_reminder(self):
        row = a_round(fill="silent")
        for page in (render.card(BOOK, data_of(row), row, "en"), render.plan(BOOK, data_of(row), row, "en"),
                     render.brief(BOOK, data_of(row), row, "en")):
            tail = page[page.index("## Before you decide"):]
            self.assertEqual(tail.count("\n- "), 8)
            self.assertIn("- This is a recommendation, not a decision.", tail)
            self.assertIn("- Every engagement with a design partner is different.", tail)
            self.assertIn("- This is a business view only.", tail)
            self.assertLess(tail.index("## What was checked"), tail.index("## What was not checked"))
            self.assertIn("- Nobody checked that the quotes were understood correctly.", tail)
            self.assertNotIn("what you told", tail)

    def test_what_the_founder_told_is_marked_as_such(self):
        row = a_round(fill="silent", source="talk")
        page = render.card(BOOK, data_of(row), row, "en")
        self.assertIn("Round R1: What was agreed in conversation, as you told it, 2026-12-17.", page)
        self.assertTrue(page.endswith("- The text of this round is what you told, not a document of the customer. What the customer writes may differ.\n"))
        self.assertEqual(page[page.index("## What was not checked"):].count("\n- "), 4)

    def test_a_bar_in_a_clause_name_does_not_break_the_table(self):
        book = fresh()
        book.tables["clauses"][0]["en"] = "Scope | timeline"
        row = a_round(fill="silent")
        self.assertIn("| 🟡 | Scope / timeline | Must |", render.card(book, data_of(row), row, "en"))


class PlanTest(unittest.TestCase):
    def test_before_any_text_the_list_is_the_guides(self):
        page = render.plan(BOOK, store.new(), None, "en")
        self.assertTrue(page.startswith("# Negotiation list: Pilot agreement\n\nThere is no text to read yet."))
        self.assertNotIn("A suggested stopping point", page)
        self.assertEqual([line for line in page.split("\n") if line.startswith("## ")],
                         ["## To ask for before signing", "## To try for", "## To aim for", "## Already in the text", "## Before you decide"])
        self.assertEqual(page.count("\n### "), 14)
        self.assertIn("- What to ask to have written: what the pilot covers, an end date or a fixed length", page)
        self.assertIn("## Already in the text\n\nNone\n", page)
        self.assertNotIn("What was checked", page)
        self.assertNotIn("It says", page)

    def test_with_a_round_every_group_is_named_and_what_is_there_is_listed(self):
        row = a_round({"scope.defined": "yes", "scope.end": "yes", "ip.venture": "no", "sla.defined": "yes"}, fill="silent")
        page = render.plan(BOOK, data_of(row), row, "en")
        self.assertIn("## A suggested stopping point\n\n### 🔴 License to use feedback and code (IP)\n\n"
                      "- What to ask to have written: the outputs and insights belong to the venture, the venture's use with no limits\n"
                      "- The argument: Makes clear in advance", page)
        self.assertIn('- It says the opposite (the outputs and insights belong to the venture): "quote of ip.venture"', page)
        self.assertNotIn("- It does not say", page)
        self.assertIn("## Already in the text\n\n- Scope of Work + timeline\n- Service level & support (SLA)\n", page)
        self.assertIn("What to insist on and what to let go is your decision.", page)

    def test_an_empty_group_says_none_when_there_is_a_round(self):
        row = a_round(fill="yes")
        page = render.plan(BOOK, data_of(row), row, "en")
        for heading in ("A suggested stopping point", "To ask for before signing", "To try for", "To aim for"):
            self.assertIn("## %s\n\nNone\n" % heading, page)
        self.assertEqual(page.count("\n### "), 0)

    def test_unread_checks_are_asked_for_too(self):
        row = a_round({"exit.kpi": "yes"})
        self.assertNotIn("Exit / termination", render.plan(BOOK, data_of(row), row, "en").split("## Already")[0])
        row = a_round({"exit.kpi": "yes"}, fill="silent")
        del row["answers"]["exit.stop"]
        page = render.plan(BOOK, data_of(row), row, "en")
        self.assertNotIn("### ? Exit", page)


class BriefTest(unittest.TestCase):
    def test_the_page_for_the_lawyer(self):
        row = a_round({"scope.defined": "yes", "scope.end": "yes", "ip.venture": "no"}, {"sla": "asked"}, fill="silent")
        page = render.brief(BOOK, data_of(row, questions=["Is joint ownership a problem?", "Who signs?"]), row, "en")
        self.assertTrue(page.startswith("# Business brief for the lawyer: Acme\n\nThis page holds the business side only. It holds no contract wording"))
        self.assertIn("- The pilot: Triage\n- Based on round R1: A draft the customer sent, 2026-12-17.\n", page)
        self.assertIn("### 🔴 License to use feedback and code (IP) (Must)\n\n- State: The text says the opposite\n- What matters to the venture: Makes clear", page)
        self.assertLess(page.index("### 🔴 License"), page.index("### 🟡 Access to and use of data (Must)"))
        self.assertLess(page.index("### 🟡 Liability cap (Wanted)"), page.index("### ⚪ Payment for the pilot (Jackpot)"))
        self.assertIn("## What is already in the text\n\n### 🟢 Scope of Work + timeline\n\n- It says (what the pilot covers): \"quote of scope.defined\"", page)
        self.assertIn("## The founder's questions for the lawyer\n\n- Is joint ownership a problem?\n- Who signs?\n", page)
        self.assertIn("- With the customer: You asked, and there is no answer yet", page)

    def test_empty_parts_say_none(self):
        row = a_round(fill="yes")
        page = render.brief(BOOK, data_of(row, pilot=""), row, "en")
        self.assertIn("- The pilot: Not recorded\n", page)
        self.assertIn("## What asks for attention\n\nNone\n", page)
        self.assertIn("## The founder's questions for the lawyer\n\nNone\n", page)
        row = a_round(fill="silent")
        self.assertIn("## What is already in the text\n\nNone\n", render.brief(BOOK, data_of(row), row, "en"))

    def test_an_unread_clause_asks_for_attention_after_the_others(self):
        row = a_round(fill="silent")
        del row["answers"]["nda.mutual"]
        page = render.brief(BOOK, data_of(row), row, "en")
        self.assertIn("### ? Mutual NDA / confidentiality (Must)\n\n- State: Not read yet\n", page)
        self.assertLess(page.index("### ⚪ Warm referrals"), page.index("### ? Mutual NDA"))


class SummaryTest(unittest.TestCase):
    def test_the_sentence_beside_the_overall_color(self):
        lines = verdict.review(BOOK, a_round({"ip.venture": "no"}, fill="silent"))
        self.assertEqual(render.summary(BOOK, lines, "en"), ("red", BOOK.t("overall.red", "en", stop=1, demand=4, tries=5)))
        self.assertEqual(render.summary(BOOK, lines, "he")[1], BOOK.t("overall.red", "he", stop=1, demand=4, tries=5))
        lines = verdict.review(BOOK, a_round({"ip.venture": "no", "ip.unlimited": "silent"}))
        self.assertEqual(render.summary(BOOK, lines, "en"), (None, "There is no overall color yet. Clauses not read yet: 13."))

    def test_the_score_line(self):
        lines = verdict.review(BOOK, a_round({"sla.defined": "yes"}, fill="silent"))
        self.assertEqual(render.score_line(BOOK, lines, "en"), "Score: Must 0 of 5 green, Wanted 1 of 5, Jackpot 0 of 4.")
        self.assertEqual(render.score_line(BOOK, lines, "he"), "ציון: חובה 0 מתוך 5 בירוק, רצוי 1 מתוך 5, ג'קפוט 0 מתוך 4.")

    def test_a_blank_round_has_nothing_in_it(self):
        row = render.blank_round(BOOK)
        self.assertEqual(sorted(row["answers"]), sorted(check["id"] for check in BOOK.tables["checks"]))
        self.assertEqual({answer["answer"] for answer in row["answers"].values()}, {"silent"})
        self.assertEqual(row["positions"], {})


class MovesTest(unittest.TestCase):
    def test_the_comparison_counts_every_direction_and_words_each_move(self):
        old = a_round({"scope.defined": "yes", "scope.end": "no", "nda.present": "yes", "nda.mutual": "yes"}, fill="silent")
        new = a_round({"scope.defined": "yes", "scope.end": "yes", "nda.present": "yes"}, fill="silent", ident="R2")
        del new["answers"]["referrals.warm"]
        moved = render.moves(BOOK, old, new, "en")
        self.assertEqual(moved["title"], "What moved between round R1 and round R2")
        self.assertEqual(moved["counts"], {"better": 1, "worse": 1, "same": 11, "unknown": 1})
        self.assertEqual(moved["summary"], "Better: 1. Worse: 1. Unchanged: 11. Cannot be compared: 1.")
        texts = {move["clause"]: move["text"] for move in moved["moves"]}
        self.assertEqual(texts["scope"], "Scope of Work + timeline: 🔴 The text says the opposite, then 🟢 In the text. Better.")
        self.assertEqual(texts["nda"], "Mutual NDA / confidentiality: 🟢 In the text, then 🟡 Partly in the text. Worse.")
        self.assertEqual(texts["ip"], "License to use feedback and code (IP): 🟡 Not in the text, then 🟡 Not in the text. Unchanged.")
        self.assertEqual(texts["referrals"], "Warm referrals to potential customers / investors: ⚪ Not in the text, then ? Not read yet. "
                                             "Cannot be compared, since the clause was not read in one of the rounds.")


class FixtureTest(unittest.TestCase):
    def test_every_quote_of_the_example_is_in_its_draft(self):
        import json
        for number in (1, 2):
            draft = fixture("draft-v%d.txt" % number)
            answers = json.loads(fixture("answers-v%d.json" % number))
            self.assertEqual([entry["check"] for entry in answers], [check["id"] for check in BOOK.tables["checks"]])
            for entry in answers:
                if "quote" in entry:
                    self.assertIn(entry["quote"], draft)

    def test_the_example_is_invented(self):
        for number in (1, 2):
            self.assertIn('Between Acme Insurance Ltd. ("Customer") and Claimly Ltd. ("Vendor").', fixture("draft-v%d.txt" % number))


if __name__ == "__main__":
    unittest.main()
