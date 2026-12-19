"""Paired support review with a fixed policy, one shared solver and separate states."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / "research/cases/case-0004-technical-support"
sys.path.insert(0, str(CASE / "utils"))
import review_ablation as ab


class ReviewAblationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("socket.socket.connect", side_effect=AssertionError("Unexpected network")):
            cls.current = ab.verify()
            cls.previous = ab.previous()
        cls.calls = ab.log(ab.SAVE)

    def test_shared_requests_and_separate_catalogs(self):
        policy = ab.trial.verify()["candidate"]["instructions"]
        rows = self.current["turns"]
        self.assertEqual(len(rows["P1"]), 12)
        seen = []
        for a, b in zip(rows["P1"], rows["P2"], strict=True):
            self.assertEqual(a["calls"], b["calls"][:1])
            self.assertEqual(a["before"], b["before"])
            self.assertEqual(a["after"], b["after"])
            self.assertEqual(a["response"], b["response"])
            self.assertIsNot(a["after"], b["after"])
            for index, number in enumerate(b["calls"]):
                call = self.calls[number-1]
                seen.append(number)
                system, user = call["messages"]
                expected = policy + (ab.p.bank.REVIEW if index else "")
                self.assertTrue(system["content"].startswith(expected + "\nDevuelve"))
                request = json.loads(user["content"])
                self.assertEqual(request["history"], [{"role": "user", "content": a["user"]}])
                self.assertEqual(request["memoria_yaml"], a["yaml_input"])
                self.assertEqual(request["ticket"], a["before"]["ticket"])
                self.assertNotIn("expected", request)
                if index:
                    self.assertEqual(request["proposal"], a["proposal"])
                else:
                    self.assertNotIn("proposal", request)
        self.assertEqual(seen, list(range(1, 15)))
        self.assertEqual(len(self.calls), 14)
        self.assertAlmostEqual(self.current["cost_usd"], sum(c["estimated_cost_usd"] for c in self.calls))

    def test_incremental_resources_and_quality(self):
        for report, direct_tokens, review_tokens in [(self.previous, 6575, 1244), (self.current, 6503, 1285)]:
            a, b = (report["scores"][key] for key in ("P1", "P2"))
            self.assertEqual((report["shared_first_calls"], report["gains"], report["losses"]), (12, 0, 0))
            self.assertEqual((a["calls"], b["calls"]), (12, 14))
            self.assertEqual((a["tokens"], b["tokens"] - a["tokens"]), (direct_tokens, review_tokens))
            for score in (a, b):
                self.assertEqual((score["hits"], score["violations"]), (12, 0))
                self.assertEqual(score["input_tokens"] + score["output_tokens"], score["tokens"])
            reviews = report["reviews"]
            self.assertEqual([(r["segment"], r["turn"]) for r in reviews], [("correction", 2), ("duplicate", 3)])
            self.assertEqual([r["first"]["action"] for r in reviews], ["escalate", "update"])
            self.assertTrue(all(r["first"] == r["reviewed"] for r in reviews))
            self.assertEqual(sum(r["tokens"] for r in reviews), review_tokens)
            self.assertAlmostEqual(sum(r["seconds"] for r in reviews), b["call_seconds"] - a["call_seconds"])

    def test_changed_input_cannot_reuse_another_tickets_decision(self):
        client = ab.Paired(ab.p.Replay(ab.trial.NAME, self.calls), ab.protocol()["instructions"])
        scene = ab.trial.validation()[0]
        client.scene(scene, "P2")
        scene["turns"][0]["user"] = "Otra solicitud."
        with self.assertRaisesRegex(ValueError, "Unexpected system or user input"):
            client.scene(scene, "P1")

    def test_notebook_and_guide_report_both_flows(self):
        guide = (ROOT/"docs/soporte-ti.md").read_text()
        cells = json.loads((CASE/"notebooks/pattern-inventory.ipynb").read_text())["cells"]
        result = next(c for c in cells if c["id"] == "pair-aggregate")
        table = "".join("".join(o.get("data", {}).get("text/html", [])) for o in result["outputs"])
        for score in self.current["scores"].values():
            self.assertIn(f'| {score["tokens"]:,} |'.replace(",", "."), guide)
            self.assertIn(f'>{score["tokens"]}</td>', table)
        for row in self.current["turns"]["P2"]:
            if row["correction"]:
                self.assertIn(row["user"], guide)
