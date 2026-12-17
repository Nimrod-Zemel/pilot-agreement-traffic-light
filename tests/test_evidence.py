"""The evidence gate: an answer about a text is recorded only with words that are in the text."""

import unittest

from helpers import BOOK, TEXT, a_round, fresh
from light_engine import evidence

QUOTE = "The pilot ends on 31 March 2027"


def entry(check="scope.end", answer="yes", quote=QUOTE):
    row = {"check": check, "answer": answer}
    if quote is not None:
        row["quote"] = quote
    return row


class PlainTest(unittest.TestCase):
    def test_spacing_case_quotes_and_marks_do_not_matter(self):
        self.assertEqual(evidence.plain("  The   PILOT\n\tends "), "the pilot ends")
        self.assertEqual(evidence.plain("Customer\u2019s \u201cdata\u201d"), "customer's \"data\"")
        self.assertEqual(evidence.plain("Design\u2011Partner"), "design-partner")
        self.assertEqual(evidence.plain("\u05e1\u05b0\u05e2\u05b4\u05d9\u05e3"), "\u05e1\u05e2\u05d9\u05e3")
        self.assertEqual(evidence.plain("a\u200fb\u200bc"), "abc")
        self.assertEqual(evidence.plain("\uff21\uff22"), "ab")
        self.assertEqual(evidence.plain(None), "none")

    def test_every_spelling_of_a_quote_mark_and_a_hyphen_is_one(self):
        for code in (0x2018, 0x2019, 0x201A, 0x201B, 0x05F3, 0x2032):
            self.assertEqual(evidence.plain("a" + chr(code) + "b"), "a'b", hex(code))
        for code in (0x201C, 0x201D, 0x201E, 0x201F, 0x05F4):
            self.assertEqual(evidence.plain("a" + chr(code) + "b"), 'a"b', hex(code))
        for code in (0x2010, 0x2011, 0x2012, 0x05BE):
            self.assertEqual(evidence.plain("a" + chr(code) + "b"), "a-b", hex(code))
        self.assertEqual(evidence.plain("a" + chr(0x2014) + "b"), "a" + chr(0x2014) + "b")

    def test_a_quote_is_found_only_when_its_words_are_there(self):
        self.assertTrue(evidence.found("the PILOT  ends on", TEXT))
        self.assertTrue(evidence.found("other party\u2019s information", TEXT))
        self.assertFalse(evidence.found("the pilot ends in March", TEXT))
        self.assertFalse(evidence.found("", TEXT))
        self.assertFalse(evidence.found("   ", TEXT))
        self.assertFalse(evidence.found(TEXT + " and more", TEXT))


class WeighTest(unittest.TestCase):
    def refused(self, row, text=TEXT, book=BOOK):
        verdict = evidence.weigh(row, text, book)
        return verdict[0] if verdict else None

    def test_an_answer_with_its_words_in_the_text_passes(self):
        self.assertIsNone(evidence.weigh(entry(), TEXT, BOOK))
        self.assertIsNone(evidence.weigh(entry(answer="no"), TEXT, BOOK))
        self.assertIsNone(evidence.weigh(entry(answer="silent", quote=None), TEXT, BOOK))
        self.assertIsNone(evidence.weigh(entry(answer="silent", quote="   "), TEXT, BOOK))
        self.assertIsNone(evidence.weigh(entry(quote="  " + QUOTE + "\n"), TEXT, BOOK))

    def test_every_reason_to_refuse(self):
        self.assertEqual(evidence.weigh({"answer": "yes"}, TEXT, BOOK), ("unknown_check", {"check": None}))
        self.assertEqual(evidence.weigh(entry(check="scope.nothing"), TEXT, BOOK), ("unknown_check", {"check": "scope.nothing"}))
        self.assertEqual(evidence.weigh(entry(answer="maybe"), TEXT, BOOK),
                         ("bad_answer", {"check": "scope.end", "answer": "maybe", "allowed": "yes, no, silent"}))
        self.assertEqual(evidence.weigh({"check": "scope.end"}, TEXT, BOOK),
                         ("bad_answer", {"check": "scope.end", "answer": None, "allowed": "yes, no, silent"}))
        self.assertEqual(evidence.weigh(entry(answer="silent"), TEXT, BOOK), ("quote_with_silent", {"check": "scope.end"}))
        self.assertEqual(evidence.weigh(entry(quote=None), TEXT, BOOK), ("quote_missing", {"check": "scope.end"}))
        self.assertEqual(evidence.weigh(entry(quote=" "), TEXT, BOOK), ("quote_missing", {"check": "scope.end"}))
        self.assertEqual(evidence.weigh(entry(quote=7), TEXT, BOOK), ("quote_missing", {"check": "scope.end"}))
        self.assertEqual(evidence.weigh(entry(quote="The pilot ends on 30 March 2027"), TEXT, BOOK),
                         ("quote_not_found", {"check": "scope.end"}))

    def test_a_presence_check_cannot_be_answered_no(self):
        self.assertEqual(evidence.weigh(entry(check="scope.defined", answer="no"), TEXT, BOOK),
                         ("bad_answer", {"check": "scope.defined", "answer": "no", "allowed": "yes, silent"}))
        self.assertIsNone(evidence.weigh(entry(check="scope.defined"), TEXT, BOOK))

    def test_the_length_of_a_quote_is_bounded_on_both_sides(self):
        low, high = BOOK.limits["quote_min"], BOOK.limits["quote_max"]
        text = "x" * (high + 5)
        self.assertEqual(evidence.weigh(entry(quote="x" * (low - 1)), text, BOOK), ("quote_short", {"check": "scope.end", "limit": low}))
        self.assertIsNone(evidence.weigh(entry(quote="x" * low), text, BOOK))
        self.assertIsNone(evidence.weigh(entry(quote="x" * high), text, BOOK))
        self.assertEqual(evidence.weigh(entry(quote="x" * (high + 1)), text, BOOK), ("quote_long", {"check": "scope.end", "limit": high}))
        self.assertEqual(self.refused(entry(quote="x " * low), "x " * 400), None)
        self.assertEqual(self.refused(entry(quote="  x   y  "), "x y" * 9), "quote_short")

    def test_the_limits_come_from_the_table(self):
        book = fresh()
        book.limits["quote_min"] = 40
        self.assertEqual(self.refused(entry(), TEXT, book), "quote_short")
        book.limits.update(quote_min=2, quote_max=10)
        self.assertEqual(self.refused(entry(), TEXT, book), "quote_long")

    def test_whether_an_answer_needs_a_quote_comes_from_the_table(self):
        book = fresh()
        book.row("answers", "silent")["quote"] = True
        self.assertEqual(self.refused(entry(answer="silent", quote=None), TEXT, book), "quote_missing")


class RecordTest(unittest.TestCase):
    def test_what_passes_is_recorded_and_what_does_not_is_reported(self):
        row = a_round()
        entries = [entry(), entry(check="nda.mutual", answer="yes", quote=" other party's information confidential "),
                   entry(check="data.stored", answer="silent", quote=None),
                   entry(check="ip.venture", answer="no", quote="owned exclusively by Customer"),
                   entry(check="nothing.here")]
        accepted, refused = evidence.record(entries, row, BOOK)
        self.assertEqual(accepted, ["scope.end", "nda.mutual", "data.stored"])
        self.assertEqual(refused, [{"code": "quote_not_found", "params": {"check": "ip.venture"}},
                                   {"code": "unknown_check", "params": {"check": "nothing.here"}}])
        self.assertEqual(row["answers"], {
            "scope.end": {"answer": "yes", "quote": QUOTE},
            "nda.mutual": {"answer": "yes", "quote": "other party's information confidential"},
            "data.stored": {"answer": "silent"}})

    def test_a_new_answer_replaces_the_old_one_and_a_refused_one_does_not(self):
        row = a_round()
        evidence.record([entry()], row, BOOK)
        evidence.record([entry(answer="no", quote="The pilot ends never")], row, BOOK)
        self.assertEqual(row["answers"]["scope.end"], {"answer": "yes", "quote": QUOTE})
        evidence.record([entry(answer="silent", quote=None)], row, BOOK)
        self.assertEqual(row["answers"]["scope.end"], {"answer": "silent"})

    def test_the_quote_is_looked_for_in_the_text_of_that_round(self):
        row = a_round(text="Something else entirely is written here.")
        self.assertEqual(evidence.record([entry()], row, BOOK), ([], [{"code": "quote_not_found", "params": {"check": "scope.end"}}]))


if __name__ == "__main__":
    unittest.main()
