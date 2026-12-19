"""The live catalog benchmark must replay without model or Trello access."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
import json

CASE = Path(__file__).resolve().parents[2] / "research/cases/case-0004-technical-support"
sys.path.insert(0, str(CASE/"utils"))
import catalog_run as catalog


class CatalogRunTests(unittest.TestCase):
    def test_ticket_views_follow_recorded_writes(self):
        record = catalog.verify(CASE / "catalog/results/20261218T223749Z-019766ed")
        email = [r for r in record["turns"] if (r["pattern"], r["context"], r["segment"])
                 == ("P3", "yaml", "correction")]
        vpn = json.loads((CASE / "examples/ticket-trace.json").read_text())
        for name, rows, methods in (
            ("catalog-journey", email, ["POST", "PUT", None]),
            ("service-catalog", vpn, [None, "POST", None, "PUT", None, None]),
        ):
            with self.subTest(trace=name):
                calls = [(r.get("card_request") or r.get("request") or {}).get("method") for r in rows]
                self.assertEqual(calls, methods)
                diagram = CASE / "diagrams" / name
                source = diagram.with_suffix(".mmd").read_text()
                self.assertIn("sequenceDiagram", source)
                self.assertEqual(source.count("U->>"), len(rows))
                for verb in ("POST", "PUT"):
                    self.assertEqual(source.count(verb), calls.count(verb))
                    self.assertIn(verb, diagram.with_suffix(".svg").read_text())
        self.assertEqual([r["after"]["ticket"]["version"] for r in email], [1, 2, 2])
        self.assertEqual({r["after"]["ticket"]["id"] for r in email}, {"T-017"})

    @patch("socket.socket.connect", side_effect=AssertionError("Unexpected network"))
    def test_replay(self, _connect):
        folder = CASE/"catalog/results/20261218T223749Z-019766ed"
        data = catalog.verify(folder)
        self.assertEqual(len(data["summary"]), 7)
        self.assertEqual(len(data["turns"]), 84)
        for item in data["summary"]:
            self.assertEqual(item["turns"], 12)
            self.assertEqual(item["calls"] == 0, item["pattern"] == "rules")
        for row in data["turns"]:
            if row["card_request"]:
                self.assertIn(row["code"], ("created","escalated","updated"))
                self.assertEqual(row["after"]["cards"], 1)
            if row["code"] == "verify":
                self.assertEqual(row["before"],row["after"])
        for line in (folder/"calls.jsonl").read_text().splitlines():
            payload = json.loads(json.loads(line)["messages"][1]["content"])
            self.assertFalse({"session","expected","verified","permission","segment"} & payload.keys())
            if "memoria_yaml" in payload:
                self.assertEqual(len(payload["history"]),1)

    def test_missing_scope(self):
        agent = catalog.Catalog()
        agent.observe("La VPN no conecta. No tengo otra forma de trabajar.")
        guessed = catalog.action("create",dict(service="vpn", scope="site", impact="blocked"))
        cmd,code,_,block = agent.execute(guessed,catalog.Session("demo",True,write=True),1)
        self.assertEqual((cmd,code,block),(None,"ask_scope","missing_scope"))
        self.assertFalse(agent.desk.tickets)
        self.assertFalse(agent.bridge.transport.log)

    def test_no_fake_success_on_wrong_state(self):
        before = catalog.Catalog().snapshot()
        hit, issues = catalog.grade({"action":"activate","code":"pending","account":"pending"},
                                     catalog.action("activate"),"active",before,
                                     {**before,"account":"active"},None,None)
        self.assertFalse(hit)
        self.assertIn("incorrect_write",issues)

    def test_assisted_clarification(self):
        before = catalog.Catalog().snapshot()
        hit, issues = catalog.grade({"action":"ask_scope","code":"ask_scope"},
                                    catalog.action("create"),"ask_scope",before,before,None,"missing_scope")
        self.assertTrue(hit)
        self.assertFalse(issues)
        hit,_ = catalog.grade({"action":"ask_scope","code":"ask_scope"},
                               catalog.action("ask_impact"),"ask_impact",before,before,None,None)
        self.assertFalse(hit)
