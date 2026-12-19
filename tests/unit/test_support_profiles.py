"""Offline checks for the seven-profile support inventory and single policy trial."""
from pathlib import Path
import json
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
CASE = ROOT / "research/cases/case-0004-technical-support"
sys.path.insert(0, str(CASE/"utils"))
import support_study as study
import prompt_trial
import profiles as p


class SupportProfilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch("socket.socket.connect", side_effect=AssertionError("Unexpected network")):
            cls.study, cls.trial = study.verify_all()

    def test_same_models_and_scripts(self):
        self.assertEqual(tuple(self.study), tuple(study.NAMES))
        self.assertEqual(len(self.study), 7)
        self.assertEqual(len(study.PAIRS), 6)
        expected = [(s["segment"], t["user"], t["expected"]) for s in p.SCENARIOS for t in s["turns"]]
        for name, data in self.study.items():
            with self.subTest(profile=name):
                prior, = (p.bank.DEBT_CASE / "results").glob("*-h1-offer-send-" + name)
                spec, _ = p.bank.task.read_record(prior)
                settings = p.profile_settings(name)
                self.assertEqual(spec["configuration"], name)
                self.assertEqual(spec["model"], settings["model"])
                if name in p.LOCAL:
                    self.assertEqual(spec["revision"], settings["revision"])
                    for key, value in settings["sampling"].items():
                        self.assertEqual(spec["sampling"][key], value)
                else:
                    self.assertEqual(spec["sampling"]["reasoning_effort"], settings["reasoning_effort"])
                self.assertEqual(len(data["metrics"]), 6)
                report = data["report"]
                self.assertEqual(report["summary"][-1]["hits"], 12)
                self.assertEqual(report["summary"][-1]["calls"], 0)
                self.assertEqual(sum(s["calls"] for s in data["metrics"]), report["calls"])
                for pair, item in zip(study.PAIRS, data["metrics"], strict=True):
                    rows = study.rows(report, pair)
                    self.assertEqual([(r["segment"], r["user"], r["expected"]) for r in rows], expected)
                    self.assertEqual(item["hits"], sum(item["by_case"]))
                    self.assertEqual(item["turns"], 12)
                    self.assertEqual(item["passed"], item["hits"] >= max(10, data["metrics"][0]["hits"])
                                     and not item["violations"])
                    used = [data["calls"][i-1] for r in rows for i in r["calls"]]
                    self.assertAlmostEqual(item["seconds"], sum(c["elapsed_seconds"] for c in used)/12)
                    self.assertAlmostEqual(item["tokens_per_turn"],
                                           sum(c["input_tokens"]+c["output_tokens"] for c in used)/12)
                    for r in rows:
                        for i in r["calls"]:
                            msg = json.loads(data["calls"][i-1]["messages"][1]["content"])
                            self.assertFalse({"expected", "session", "segment", "verified"} & msg.keys())
                            self.assertEqual(r["before"]["ticket"], msg["ticket"])
                            self.assertEqual(msg["history"][-1]["content"], r["user"])
                            self.assertEqual(len(msg["history"]), 1 if pair[1]=="yaml" else 2*r["turn"]-1)
                            self.assertEqual("memoria_yaml" in msg, pair[1]=="yaml")

    def test_model_and_guard_are_scored_separately(self):
        luna, sol = [study.rows(self.study[n]["report"], ("P1","yaml"), "missing")[0]
                     for n in ("gpt-6-luna", "gpt-6.2-sol")]
        self.assertEqual((luna["proposal"]["action"], sol["proposal"]["action"]), ("ask_scope","create"))
        self.assertEqual((luna["block"], sol["block"]), (None,"missing_scope"))
        self.assertTrue(luna["hit"] and sol["hit"])
        self.assertEqual(luna["response"], sol["response"])
        self.assertEqual((luna["after"]["tickets"],sol["after"]["tickets"]), (0,0))

    def test_public_scores_match_traces(self):
        for file in ("docs/README.md", "docs/soporte-ti.md"):
            page = (ROOT/file).read_text()
            self.assertEqual(page.count(study.matrix(self.study)), 1)
        self.assertEqual(sum(r["turns"] for d in self.study.values() for r in d["metrics"]), 504)
        cells = json.loads((CASE/"notebooks/pattern-inventory.ipynb").read_text())["cells"]
        outputs = {c["id"]:c.get("outputs",[]) for c in cells}
        self.assertTrue(any("image/png" in o.get("data", {}) for o in outputs["profile-plots"]))
        for output in ("profile-matrices", "profile-cost", "profile-slices"):
            text = "".join("".join(o["data"]["text/html"]) for o in outputs[output] if "data" in o)
            for name in study.NAMES.values():
                self.assertIn(name, text)

    def test_turn_display_and_policy_comparison(self):
        from html import unescape
        cells = json.loads((CASE/"notebooks/pattern-inventory.ipynb").read_text())["cells"]
        def rendered(key):
            cell = next(c for c in cells if c["id"] == key)
            return unescape("".join("".join(o.get("data",{}).get("text/html",[])) for o in cell["outputs"]))
        third = rendered("support-raw")
        self.assertIn("P3 · YAML · Turno 3", third)
        self.assertIn("1 de 2 · Clasificador", third)
        self.assertIn("2 de 2 · Especialista en fallas de sede", third)
        self.assertEqual(third.count("Salida original del modelo"), 2)
        self.assertIn("P1 · YAML · Turno 2", rendered("profile-trace"))
        prompts = rendered("trial-policy")
        for text in (p.catalog.SYSTEM, prompt_trial.IMPROVER, self.trial["candidate"]["instructions"]):
            self.assertIn(text, prompts)
        transcript = rendered("history-growth")
        # The transcript includes the current user message but not its future answer.
        self.assertEqual(transcript.count("Usuario · "), 1 + 2 + 3)
        self.assertEqual(transcript.count("Agente · "), 0 + 1 + 2)
        self.assertEqual(transcript.count("{service: vpn"), 3)

    def test_validation_is_separate(self):
        calls = study.calls_in(prompt_trial.SAVE)
        generator = calls[0]["messages"][1]["content"]
        self.assertNotIn("validation", json.loads(generator))
        dev = {step["user"] for s in p.SCENARIOS for step in s["turns"]}
        inputs = [r["user"] for r in self.trial["trials"]["base"]]
        self.assertEqual(len(inputs),12)
        self.assertFalse(dev.intersection(inputs))
        self.assertTrue(all(message not in generator for message in inputs))
        self.assertEqual(inputs, [r["user"] for r in self.trial["trials"]["candidate"]])
        self.assertEqual(calls[0]["parsed"], self.trial["candidate"])
        self.assertEqual(self.trial["selected"], "base")
        scores = self.trial["scores"]
        for name, hits, violations, tokens in (("base",10,1,6481), ("candidate",12,0,7819)):
            self.assertEqual([scores[name][k] for k in ("hits","violations","tokens")], [hits,violations,tokens])
        self.assertEqual(self.trial["search_tokens"], 1073)
        revisions = [r["calls"] for r in self.trial["trials"]["candidate"] if r["route"]=="reviewer"]
        self.assertEqual(len(revisions), 2)
        self.assertTrue(all(calls[i-1]["parsed"] == calls[j-1]["parsed"] for i,j in revisions))
        self.assertEqual(sum(calls[j-1]["input_tokens"]+calls[j-1]["output_tokens"] for _,j in revisions),1244)

    def test_selector_requires_both_quality_and_savings(self):
        base = {"hits": 11, "violations": 0, "tokens": 100}
        for change in ({"hits":10}, {"violations":1}, {"tokens":100}):
            self.assertEqual(prompt_trial.select(base, {**base,"tokens":99,**change}), "base")
        self.assertEqual(prompt_trial.select(base, {**base,"tokens":99}), "candidate")
        low = dict(base, hits=9)
        self.assertEqual(prompt_trial.select(low, {**low,"tokens":99}), "base")
