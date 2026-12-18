"""The live catalog benchmark must replay without model or Trello access."""
from pathlib import Path
import sys
import unittest
import tempfile
from unittest.mock import patch
import json

CASE = Path(__file__).resolve().parents[2] / "research/cases/case-0004-technical-support"
sys.path.insert(0, str(CASE/"utils"))
import catalog_run as catalog
import catalog_figures as figures


class CatalogRunTests(unittest.TestCase):
    def test_published_figures(self):
        run = figures.read("catalog/results/20261218T223749Z-019766ed")
        with tempfile.TemporaryDirectory() as tmp, patch.object(figures, "DEST", Path(tmp)):
            figures.comparison([("Cobranzas", figures.read("results/20261218T215349Z-af483bca")),
                                ("Soporte inicial", figures.read("results/20261218T215633Z-484b9128")),
                                ("Soporte con catálogo", run)])
            figures.journey(run)
            figures.resources(run)
            for filename in ("catalog-journey.svg", "catalog-resources.svg", "pattern-comparison.svg"):
                self.assertEqual((Path(tmp)/filename).read_bytes(), (CASE/"diagrams"/filename).read_bytes())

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
