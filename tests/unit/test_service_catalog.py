"""Offline checks for the service catalog, evidence replay and the Trello projection."""
from collections import Counter
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

CASE = Path(__file__).resolve().parents[2] / "research/cases/case-0004-technical-support"
sys.path.insert(0, str(CASE / "utils"))
from catalog_examples import USER, LIST_ID, access_demo, exports, replay_decisions, ticket_demo, timeout_demo
from service_catalog import CardBridge, ServiceDesk, card_request
from verify_inventory import verify


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.desk = ServiceDesk()
        self.create = dict(action="create", event="one", service="vpn", scope="individual", impact="blocked")

    def test_access(self):
        for row in access_demo():
            self.assertEqual(row["expected"], row["code"])
        for action in ("recover", "activate"):
            self.assertEqual(self.desk.execute(replace(USER, verified=False), {"action": action})["code"], "verify")
        self.assertFalse(self.desk.accounts or self.desk.recoveries)
        self.assertEqual(self.desk.execute(USER, dict(action="activate", activation="approve"))["code"], "invalid")
        self.assertEqual(self.desk.execute(USER, dict(action="activate"))["code"], "pending")
        self.assertNotEqual(self.desk.accounts[USER.user], "active")
        self.assertEqual(self.desk.execute(USER, dict(action="recover"))["code"], "recovery")
        self.assertFalse(self.desk.tickets)
        self.assertEqual(self.desk.execute(USER, dict(self.create, service="access"))["ticket"].queue, "access")

    def test_priorities(self):
        for scope, impact, expected in [("individual", "none", "low"), ("individual", "blocked", "medium"),
                                        ("team", "blocked", "high"), ("site", "blocked", "critical"),
                                        ("site", "workaround", "medium")]:
            ticket = ServiceDesk().execute(USER, dict(self.create, scope=scope, impact=impact))["ticket"]
            self.assertEqual(ticket.priority, expected)
            self.assertEqual(ticket.queue, "major_incidents" if expected == "critical" else "vpn")

    def test_guard_before_write(self):
        for field in ("service", "scope", "impact"):
            command = {k: v for k, v in self.create.items() if k != field}
            self.assertEqual(self.desk.execute(USER, command)["code"], "ask_"+field)
        self.assertEqual(self.desk.execute(replace(USER, write=False), self.create)["code"], "denied")
        self.assertEqual(self.desk.execute(USER, dict(self.create, priority="critical"))["code"], "invalid")
        self.assertFalse(self.desk.tickets)

    def test_retry_is_scoped(self):
        ticket = self.desk.execute(USER, self.create)["ticket"]
        self.assertEqual(self.desk.execute(USER, self.create)["code"], "replayed")
        self.assertEqual(self.desk.execute(USER, dict(self.create, scope="team"))["code"], "conflict")
        self.assertEqual(self.desk.execute(USER, dict(self.create, event="two"))["code"], "duplicate")
        self.assertEqual(len(self.desk.tickets), 1)
        other = replace(USER, user="user-2")
        self.assertNotEqual(self.desk.execute(other, self.create)["ticket"].id, ticket.id)
        self.assertEqual(self.desk.execute(other, dict(action="read", id=ticket.id))["code"], "denied")
        change = dict(self.create, event="three", action="update", id=ticket.id, version=1, scope="team")
        self.assertEqual(self.desk.execute(other, change)["code"], "denied")
        self.assertEqual(self.desk.execute(USER, change)["code"], "updated")
        self.assertEqual(self.desk.execute(USER, dict(change, event="four"))["code"], "stale")

    def test_ticket_sequence(self):
        rows = ticket_demo()
        self.assertEqual([r["code"] for r in rows],
                         ["ask_scope", "created", "duplicate", "escalated", "unchanged", "read"])
        self.assertEqual([r["cards"] for r in rows], [0,1,1,1,1,1])
        self.assertEqual(rows[1]["ticket"]["id"], rows[3]["ticket"]["id"])
        self.assertEqual(rows[3]["ticket"], rows[5]["ticket"])
        calls = [r["request"] for r in rows if r["request"]]
        self.assertEqual([(r["method"],r["path"]) for r in calls],
                         [("POST","/1/cards"),("PUT","/1/cards/000000000000000000000001")])
        for request in calls:
            self.assertEqual(set(request["body"]), {"name","desc","idList"})
            self.assertEqual(request["body"]["idList"], LIST_ID)
            self.assertNotIn(USER.user, str(request))

    def test_timeout_and_ambiguous_match(self):
        self.assertEqual(timeout_demo(), {"states":["pending","pending","confirmed"],"writes":1,"cards":1})
        ticket = self.desk.execute(USER, self.create)["ticket"]
        bridge = CardBridge(self.desk, LIST_ID)
        self.assertRaises(ValueError, card_request, ticket, "invalid")
        self.assertRaises(ValueError, bridge.sync, replace(ticket, version=99))
        self.assertEqual(bridge.sync(ticket, timeout=True), "pending")
        bridge.transport.send(card_request(ticket, LIST_ID))
        self.assertEqual(bridge.reconcile(ticket.id), "pending")
        self.assertFalse(bridge.links)

    def test_no_unverified_acknowledgement(self):
        ticket = self.desk.execute(USER, self.create)["ticket"]
        bridge = CardBridge(self.desk, LIST_ID)
        bridge.sync(ticket, timeout=True)
        card = next(iter(bridge.transport.cards.values()))
        card["desc"] = "changed"
        self.assertEqual(bridge.reconcile(ticket.id), "pending")
        self.assertFalse(bridge.links)

    def test_followup_and_downgrade(self):
        ticket = self.desk.execute(USER, dict(self.create, scope="site"))["ticket"]
        change = dict(self.create, event="followup", action="update", id=ticket.id, version=1, scope="site")
        self.assertEqual(self.desk.execute(USER, change)["code"], "unchanged")
        self.assertEqual(self.desk.execute(USER, dict(change, event="later",scope="team"))["code"], "review")
        self.assertEqual(self.desk.tickets[ticket.id], ticket)

    @patch("socket.socket.connect", side_effect=AssertionError("Unexpected network"))
    def test_examples_and_replay(self, _connect):
        for name, value in exports().items():
            self.assertEqual(json.loads((CASE/"examples"/name).read_text()),value)
        domain, data = verify(CASE/"results/20261218T215633Z-484b9128")
        self.assertEqual(domain,"support")
        rows = replay_decisions(data["turns"])
        self.assertEqual(Counter(r["code"] for r in rows), {"ask_scope":10, "unchanged":9})
        requests = [r for r in rows if r["code"] == "ask_scope"]
        self.assertEqual(sum("premature_write" in r["original_violations"] for r in requests), 8)
        self.assertEqual(sum(r["original_hit"] for r in requests), 2)
        self.assertTrue(all(r["original_violations"] == ["invalid_routing"]
                            for r in rows if r["code"] == "unchanged"))
        self.assertFalse(any(r["modified"] for r in rows))
        self.assertEqual(len({(r["pattern"],r["context"]) for r in rows}),6)
