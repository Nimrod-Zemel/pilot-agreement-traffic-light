"""The verdict: from recorded answers to a state, a color, an action and the overall color."""

import unittest

from helpers import BOOK, a_round, fresh
from light_engine import verdict

TWO = [{"id": "x.one"}, {"id": "x.two"}]


def answers(one, two):
    return {name: {"answer": value} for name, value in (("x.one", one), ("x.two", two)) if value}


def line_of(lines, clause):
    return [line for line in lines if line["clause"] == clause][0]


class StateTest(unittest.TestCase):
    def test_the_state_follows_from_the_answers(self):
        table = {("yes", "yes"): "met", ("yes", "silent"): "partial", ("silent", "yes"): "partial",
                 ("silent", "silent"): "absent", ("no", "yes"): "against", ("yes", "no"): "against",
                 ("no", "silent"): "against", ("no", "no"): "against", ("yes", None): "unread",
                 (None, "no"): "unread", (None, None): "unread"}
        for (one, two), state in table.items():
            self.assertEqual(verdict.state_of(TWO, answers(one, two), "open"), state, (one, two))

    def test_a_refusal_counts_only_where_the_text_does_not_settle_it(self):
        expected = {("yes", "yes"): "met", ("yes", "silent"): "refused", ("silent", "silent"): "refused",
                    ("no", "yes"): "against", ("yes", None): "refused"}
        for (one, two), state in expected.items():
            self.assertEqual(verdict.state_of(TWO, answers(one, two), "refused"), state, (one, two))
        for position in ("open", "asked", "agreed"):
            self.assertEqual(verdict.state_of(TWO, answers("yes", "silent"), position), "partial")

    def test_one_check_alone(self):
        one = [{"id": "x.one"}]
        self.assertEqual(verdict.state_of(one, answers("yes", None), "open"), "met")
        self.assertEqual(verdict.state_of(one, answers("silent", None), "open"), "absent")
        self.assertEqual(verdict.state_of(one, answers("no", None), "open"), "against")
        self.assertEqual(verdict.state_of(one, {}, "open"), "unread")


class ReviewTest(unittest.TestCase):
    def test_one_line_per_clause_in_the_order_of_the_guide(self):
        lines = verdict.review(BOOK, a_round(fill="silent"))
        self.assertEqual([line["clause"] for line in lines], BOOK.ids("clauses"))
        self.assertEqual([line["tier"] for line in lines], ["must"] * 5 + ["wanted"] * 5 + ["jackpot"] * 4)

    def test_nothing_in_the_text(self):
        lines = verdict.review(BOOK, a_round(fill="silent"))
        self.assertEqual({(line["tier"], line["state"], line["color"], line["action"]) for line in lines},
                         {("must", "absent", "yellow", "demand"), ("wanted", "absent", "yellow", "try"),
                          ("jackpot", "absent", "white", "aim")})
        self.assertEqual(verdict.overall(BOOK, lines), "yellow")

    def test_everything_in_the_text(self):
        lines = verdict.review(BOOK, a_round(fill="yes"))
        self.assertEqual({(line["tier"], line["state"], line["color"], line["action"]) for line in lines},
                         {("must", "met", "green", "accept"), ("wanted", "met", "green", "accept"),
                          ("jackpot", "met", "green", "won")})
        self.assertEqual(verdict.overall(BOOK, lines), "green")
        self.assertEqual(verdict.score(BOOK, lines), {"must": {"green": 5, "total": 5}, "wanted": {"green": 5, "total": 5},
                                                      "jackpot": {"green": 4, "total": 4}})

    def test_the_opposite_is_red_only_on_a_must_clause(self):
        row = a_round({"ip.venture": "no", "liability.cap": "no", "payment.paid": "no"}, fill="silent")
        lines = verdict.review(BOOK, row)
        self.assertEqual([(line["state"], line["color"], line["action"]) for line in lines
                          if line["clause"] in ("ip", "liability", "payment")],
                         [("against", "red", "stop"), ("against", "yellow", "try"), ("against", "white", "aim")])
        self.assertEqual(verdict.overall(BOOK, lines), "red")

    def test_a_refusal_the_founder_reported(self):
        row = a_round({"scope.defined": "yes", "scope.end": "yes"}, {"scope": "refused", "data": "refused", "sla": "refused",
                                                                    "referrals": "refused", "nda": "agreed"}, fill="silent")
        lines = verdict.review(BOOK, row)
        self.assertEqual([(line["clause"], line["state"], line["color"], line["position"]) for line in lines
                          if line["clause"] in ("scope", "data", "nda", "sla", "referrals")],
                         [("scope", "met", "green", "refused"), ("data", "refused", "red", "refused"),
                          ("nda", "absent", "yellow", "agreed"), ("sla", "refused", "yellow", "refused"),
                          ("referrals", "refused", "white", "refused")])
        self.assertEqual(line_of(lines, "ip")["position"], "open")

    def test_the_checks_are_sorted_by_their_answer_with_the_quotes(self):
        row = a_round({"data.which": "yes", "data.owner": "silent", "data.stored": "yes"})
        line = line_of(verdict.review(BOOK, row), "data")
        self.assertEqual(line["checks"], {
            "yes": [{"check": "data.which", "quote": "quote of data.which"}, {"check": "data.stored", "quote": "quote of data.stored"}],
            "no": [], "silent": [{"check": "data.owner", "quote": ""}], "unread": [{"check": "data.privacy", "quote": ""}]})
        self.assertEqual((line["state"], line["color"], line["action"]), ("unread", None, None))

    def test_the_colors_come_from_the_table(self):
        book = fresh()
        book.tables["verdict"]["wanted"]["absent"] = "red"
        book.tables["actions"]["wanted"]["red"] = "stop"
        lines = verdict.review(book, a_round(fill="silent"))
        self.assertEqual((line_of(lines, "sla")["color"], line_of(lines, "sla")["action"]), ("red", "stop"))
        self.assertEqual(verdict.overall(book, lines), "red")


class OverallTest(unittest.TestCase):
    def test_the_overall_color_is_the_worst_one_and_a_missing_jackpot_does_not_lower_it(self):
        musts = {check["id"]: "yes" for check in BOOK.tables["checks"] if BOOK.row("clauses", check["clause"])["tier"] != "jackpot"}
        self.assertEqual(verdict.overall(BOOK, verdict.review(BOOK, a_round(musts, fill="silent"))), "green")
        self.assertEqual(verdict.overall(BOOK, verdict.review(BOOK, a_round(dict(musts, **{"sla.defined": "silent"}), fill="silent"))), "yellow")
        self.assertEqual(verdict.overall(BOOK, verdict.review(BOOK, a_round(dict(musts, **{"nda.mutual": "no"}), fill="silent"))), "red")

    def test_there_is_no_overall_color_while_a_clause_is_unread(self):
        answers = {check["id"]: "yes" for check in BOOK.tables["checks"]}
        del answers["referrals.warm"]
        lines = verdict.review(BOOK, a_round(answers))
        self.assertIsNone(verdict.overall(BOOK, lines))
        self.assertIsNone(verdict.overall(BOOK, verdict.review(BOOK, a_round())))

    def test_the_order_of_the_overall_color_comes_from_the_table(self):
        book = fresh()
        lines = verdict.review(book, a_round({"nda.mutual": "no"}, fill="silent"))
        book.tables["overall"] = ["yellow", "red", "green"]
        self.assertEqual(verdict.overall(book, lines), "yellow")
        book.tables["overall"] = ["green"]
        self.assertIsNone(verdict.overall(book, lines))


class CountTest(unittest.TestCase):
    def test_the_score_counts_green_clauses_by_tier(self):
        row = a_round({"scope.defined": "yes", "scope.end": "yes", "nda.present": "yes", "nda.mutual": "yes",
                       "sla.defined": "yes", "payment.paid": "yes", "referrals.warm": "yes"}, fill="silent")
        lines = verdict.review(BOOK, row)
        self.assertEqual(verdict.score(BOOK, lines), {"must": {"green": 2, "total": 5}, "wanted": {"green": 1, "total": 5},
                                                      "jackpot": {"green": 2, "total": 4}})
        self.assertEqual(list(verdict.score(BOOK, lines)), ["must", "wanted", "jackpot"])

    def test_the_tally_counts_clauses_by_suggested_action(self):
        row = a_round({"scope.defined": "yes", "scope.end": "yes", "ip.venture": "no", "exit.stop": "no",
                       "sla.defined": "yes", "payment.paid": "yes"}, fill="silent")
        self.assertEqual(verdict.tally(BOOK, verdict.review(BOOK, row)),
                         {"stop": 2, "demand": 2, "try": 4, "aim": 3, "accept": 2, "won": 1})
        self.assertEqual(sum(verdict.tally(BOOK, verdict.review(BOOK, a_round())).values()), 0)


class CompareTest(unittest.TestCase):
    def test_every_direction(self):
        old = a_round({"scope.defined": "yes", "scope.end": "no", "nda.present": "yes", "nda.mutual": "yes",
                       "ip.venture": "yes", "sla.defined": "yes"}, fill="silent")
        new = a_round({"scope.defined": "yes", "scope.end": "yes", "nda.present": "yes", "nda.mutual": "silent",
                       "ip.venture": "yes", "sla.defined": "yes", "payment.paid": "no"}, {"data": "refused"}, fill="silent")
        del new["answers"]["referrals.warm"]
        moves = {move["clause"]: move for move in verdict.compare(BOOK, verdict.review(BOOK, old), verdict.review(BOOK, new))}
        self.assertEqual(moves["scope"], {"clause": "scope", "tier": "must", "before": "against", "after": "met",
                                          "color_before": "red", "color_after": "green", "direction": "better"})
        self.assertEqual((moves["nda"]["before"], moves["nda"]["after"], moves["nda"]["direction"]), ("met", "partial", "worse"))
        self.assertEqual(moves["ip"]["direction"], "same")
        self.assertEqual((moves["data"]["before"], moves["data"]["after"], moves["data"]["direction"]), ("absent", "refused", "worse"))
        self.assertEqual((moves["payment"]["before"], moves["payment"]["after"], moves["payment"]["direction"]), ("absent", "against", "worse"))
        self.assertEqual((moves["referrals"]["after"], moves["referrals"]["color_after"], moves["referrals"]["direction"]),
                         ("unread", None, "unknown"))
        self.assertEqual(list(moves), BOOK.ids("clauses"))

    def test_a_refusal_and_the_opposite_rank_the_same(self):
        old = a_round({"ip.venture": "no"}, fill="silent")
        new = a_round({}, {"ip": "refused"}, fill="silent")
        move = line_of(verdict.compare(BOOK, verdict.review(BOOK, old), verdict.review(BOOK, new)), "ip")
        self.assertEqual((move["before"], move["after"], move["direction"]), ("against", "refused", "same"))

    def test_unread_before_cannot_be_compared(self):
        move = line_of(verdict.compare(BOOK, verdict.review(BOOK, a_round()), verdict.review(BOOK, a_round(fill="yes"))), "scope")
        self.assertEqual(move["direction"], "unknown")


if __name__ == "__main__":
    unittest.main()
