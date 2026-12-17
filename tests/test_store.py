"""The agreement file: what counts as one, how it is written, and how rounds are numbered."""

import hashlib
import json
import os
import unittest

from helpers import Work
from light_engine import store


class FileTest(unittest.TestCase):
    def test_a_new_file_is_an_agreement_file(self):
        data = store.new()
        self.assertEqual(data, {"schema": "pilot-agreement-traffic-light/agreement@1", "partner": "", "pilot": "",
                                "questions": [], "rounds": []})
        self.assertEqual(store.loads(store.dumps(data)), data)
        self.assertEqual(store.dumps(data), '{\n  "schema": "pilot-agreement-traffic-light/agreement@1",\n  "partner": "",\n'
                                            '  "pilot": "",\n  "questions": [],\n  "rounds": []\n}\n')

    def test_what_is_not_an_agreement_file_is_refused(self):
        good = store.new()
        broken = [
            "not json", "[]", json.dumps({"schema": "something else"}),
            json.dumps(dict(good, partner=3)), json.dumps(dict(good, pilot=None)),
            json.dumps(dict(good, questions="one")), json.dumps(dict(good, rounds={})),
            json.dumps(dict(good, questions=[1])),
            json.dumps(dict(good, rounds=["R1"])),
            json.dumps(dict(good, rounds=[{"id": 1, "text": ""}])),
            json.dumps(dict(good, rounds=[{"id": "R1"}])),
            json.dumps(dict(good, rounds=[{"id": "R1", "text": "", "answers": []}])),
            json.dumps(dict(good, rounds=[{"id": "R1", "text": "", "positions": "x"}])),
            json.dumps(dict(good, rounds=[{"id": "R1", "text": ""}, {"id": "R1", "text": ""}])),
        ]
        for text in broken:
            with self.assertRaises(store.StoreError, msg=text):
                store.loads(text)

    def test_missing_parts_are_filled_in(self):
        data = store.loads(json.dumps({"schema": store.SCHEMA, "rounds": [{"id": "R1", "text": "x"}]}))
        self.assertEqual((data["partner"], data["pilot"], data["questions"]), ("", "", []))
        self.assertEqual((data["rounds"][0]["answers"], data["rounds"][0]["positions"]), ({}, {}))

    def test_saving_writes_the_whole_file_and_leaves_no_temporary_one(self):
        with Work() as work:
            data = store.new()
            data["partner"] = "שותף"
            store.save(work.state, data)
            self.assertEqual(os.listdir(work.folder), ["pilot.json"])
            self.assertEqual(store.load(work.state), data)
            with open(work.state, "rb") as handle:
                raw = handle.read()
            self.assertIn("שותף".encode("utf-8"), raw)
            self.assertTrue(raw.endswith(b"}\n"))
            self.assertNotIn(b"\r", raw)


class RoundTest(unittest.TestCase):
    def test_rounds_are_numbered_above_every_number_in_use(self):
        data = store.new()
        self.assertEqual(store.next_id(data), "R1")
        data["rounds"] = [{"id": "R1"}, {"id": "R7"}, {"id": "draft"}, {"id": "X9"}, {"id": "R"}]
        self.assertEqual(store.next_id(data), "R8")

    def test_a_round_keeps_the_text_and_its_fingerprint(self):
        data = store.new()
        row = store.add_round(data, "the text", "draft", "2026-12-17", "first")
        self.assertEqual(row, {"id": "R1", "label": "first", "source": "draft", "date": "2026-12-17",
                               "sha256": hashlib.sha256(b"the text").hexdigest(),
                               "text": "the text", "answers": {}, "positions": {}})
        self.assertEqual(data["rounds"], [row])
        second = store.add_round(data, "another", "talk", "2026-12-18")
        self.assertEqual((second["id"], second["label"]), ("R2", ""))
        self.assertNotEqual(second["sha256"], row["sha256"])

    def test_a_round_is_found_by_its_id_and_the_last_one_by_default(self):
        data = store.new()
        self.assertIsNone(store.round_of(data))
        first = store.add_round(data, "one", "draft", "2026-12-17")
        second = store.add_round(data, "two", "draft", "2026-12-18")
        self.assertIs(store.round_of(data), second)
        self.assertIs(store.round_of(data, "R1"), first)
        self.assertIs(store.round_of(data, "R2"), second)
        self.assertIsNone(store.round_of(data, "R3"))

    def test_only_a_real_date_is_a_date(self):
        for text in ("2026-12-17", "2028-02-29", store.today()):
            self.assertTrue(store.is_date(text), text)
        for text in ("2026-13-01", "2027-02-29", "17-12-2026", "2026-12-17 ", "2026/12/17", "", None, 20261217):
            self.assertFalse(store.is_date(text), text)


if __name__ == "__main__":
    unittest.main()
