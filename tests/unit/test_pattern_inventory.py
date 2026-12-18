"""Offline tests for two domains and the fixed pattern inventory."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / "research/cases/case-0004-technical-support"
sys.path.insert(0, str(CASE/"utils"))
import inventory as bank
from domains import Support, Debt, decision, support_action


class Stub:
    def __init__(self, *answers):
        self.answers = iter(answers)
        self.calls = 0
        self.log = []

    def ask(self, role, system, payload, schema):
        self.log.append((role, json.loads(json.dumps(payload))))
        self.calls += 1
        return next(self.answers), None


class InventoryTest(unittest.TestCase):
    def test_review_uses_proposal_only_on_correction(self):
        script = bank.scripts("debt")[2]
        first = decision("offer", "C", 2, 300)
        corrected = decision("offer", "A", 2, 100)
        recorder = Stub(first, first, corrected, corrected)
        result = bank.dialogue("debt", script, ("P2", "yaml"), "", recorder)
        self.assertTrue(all(row["hit"] for row in result))
        self.assertEqual([row["calls"] for row in result], [[1], [2, 3], [4]])
        self.assertEqual(recorder.log[2][1]["proposal"], first)
        self.assertIn("140", recorder.log[1][1]["memoria_yaml"])
        self.assertNotIn("expected", json.dumps(recorder.log))

    def test_same_ticket_escalated_once(self):
        recorder = Stub({"route": "ask_scope"}, {"route": "individual"},
                        support_action("register", "email", "individual", "normal", "email"),
                        {"route": "site"}, support_action("escalate", "email", "site",
                                                         "critical", "major_incidents", "T-017"))
        result = bank.dialogue("support", bank.scripts("support")[2], ("P3", "history"), "", recorder)
        self.assertTrue(all(row["hit"] for row in result))
        self.assertEqual(recorder.calls, 5)
        self.assertEqual(len(recorder.log[-1][1]["history"]), 5)
        self.assertEqual(result[1]["after"]["id"], result[2]["after"]["id"])
        self.assertEqual(result[-1]["after"]["priority"], "critical")
        self.assertNotIn("memoria_yaml", recorder.log[-1][1])

    def test_guard_keeps_ticket_and_marks_omission(self):
        script = bank.scripts("support")[3]
        support = Support(script["ticket"])
        duplicate = support_action("register", "vpn", "individual", "normal", "vpn")
        self.assertEqual(support.dispatch(duplicate)[2], "duplicate")
        self.assertEqual(support.ticket, script["ticket"])
        self.assertEqual(support.score(script["turns"][0], support.ask("ask_scope"), None),
                         (False, ["missed_escalation"]))

    def test_debt_guard(self):
        debt = Debt()
        debt.observe("Puedo pagar hasta 155 al mes.")
        offer = decision("offer", "C", 2, 300)
        self.assertEqual(debt.dispatch(offer)[0], decision("offer", "B", 2, 150))
        self.assertEqual(debt.dispatch(decision("accept", "B", 2, 150))[2], "unconfirmed_plan")

    def test_control_and_grid(self):
        self.assertEqual(len(set(bank.BANK)), 6)
        for domain in bank.DOMAINS:
            recorder = Stub()
            rows = [r for s in bank.scripts(domain)
                    for r in bank.dialogue(domain, s, bank.CONTROL, "", recorder)]
            self.assertEqual(len(rows), 12)
            self.assertEqual(recorder.calls, 0)
            self.assertTrue(all(not r["calls"] for r in rows))
            self.assertEqual(bank.summarize(rows, [])[0]["input_tokens"], 0)


    def test_recorded_inventory(self):
        from verify_inventory import verify
        from charts import render

        records = dict(verify(p) for p in (CASE/"results").glob("*/"))
        self.assertEqual(set(records), set(bank.DOMAINS))
        self.assertEqual(render(records), (CASE/"accuracy.svg").read_text())
        for record in records.values():
            self.assertEqual(len(record["summary"]), 7)
            self.assertTrue(all(r["turns"] == 12 for r in record["summary"]))


if __name__ == "__main__":
    unittest.main()
