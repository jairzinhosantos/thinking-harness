"""Reader navigation, diagrams and offline replay of the standalone case guides."""
import base64
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
CASES = ROOT / "research/cases"
DEBT = CASES / "case-0003-debt-negotiation/notebooks/study-overview.ipynb"
SUPPORT = CASES / "case-0004-technical-support/notebooks/pattern-inventory.ipynb"


class CaseGuidesTests(unittest.TestCase):
    def test_index_and_case_notebooks(self):
        index = (ROOT / "docs/README.md").read_text()
        self.assertIn("academic/README.md#matriz-de-consistencia", index)
        self.assertNotIn("pattern-comparison.svg", index)
        for path, guide, title, other in (
            (DEBT, "evolucion.md", "Cobranzas", "soporte técnico"),
            (SUPPORT, "soporte-ti.md", "Soporte técnico", "cobranzas"),
        ):
            with self.subTest(case=title):
                self.assertIn(path.relative_to(ROOT).as_posix(), index)
                page = (ROOT / "docs" / guide).read_text()
                self.assertIn(path.name, page)
                self.assertNotIn("pattern-comparison.svg", page)
                cells = json.loads(path.read_text())["cells"]
                first = next(i for i, c in enumerate(cells) if c["cell_type"] == "code")
                intro = "\n".join("".join(c["source"]) for c in cells[:first])
                self.assertTrue(intro.startswith("# Caso de uso · " + title))
                for part in ("Objetivo", "Variable", "attachment:workflow.png", guide):
                    self.assertIn(part, intro)
                for cell in cells:
                    if cell["cell_type"] != "markdown":
                        continue
                    source = "".join(cell["source"])
                    self.assertNotIn(other, source.lower())
                    self.assertNotIn("pattern-comparison.svg", source)
                    for link in re.findall(r'\]\(([^)]+)\)', source):
                        if not link.startswith(("attachment:", "https:", "#")):
                            self.assertTrue((path.parent / link.split("#")[0]).exists(), link)
                flows = [c for c in cells if "diagram" in c["metadata"]]
                self.assertIn(flows[0], cells[:first])
                for flow in flows:
                    data = flow["metadata"]["diagram"]
                    diagram = path.parents[1] / data["source"]
                    self.assertIn("sequenceDiagram", diagram.read_text())
                    self.assertEqual(hashlib.sha256(diagram.read_bytes()).hexdigest(), data["source_sha256"])
                    png = base64.b64decode(flow["attachments"]["workflow.png"]["image/png"])
                    self.assertEqual(hashlib.sha256(png).hexdigest(), data["preview_sha256"])
                if path == SUPPORT:
                    self.assertIn("catalog-journey", [c["id"] for c in flows])
                    self.assertIn("service-catalog", [c["id"] for c in flows])
                plot = next(c for c in cells if ".resources()" in "".join(c["source"]))
                self.assertTrue(any("image/png" in o.get("data", {}) for o in plot["outputs"]))
                self.assertIn("Resultado", "".join(cells[-1]["source"]))

    def test_comparison_matrix_matches_all_three_records(self):
        docs = (ROOT / "docs/README.md").read_text()
        self.assertRegex(docs, r"\| \[Variables\]\(academic/README.md#símbolos-y-calidad\) \|")
        data = docs.split("| Flujo | Contexto | Cobranzas | Soporte inicial | Soporte con catálogo |")[1]
        rows = [[x.strip() for x in line.strip("|").split("|")]
                for line in data.strip().split("\n\n")[0].splitlines()[1:]]
        self.assertEqual(len(rows), 7)
        for column, path in enumerate(("results/20261218T215349Z-af483bca",
                                       "results/20261218T215633Z-484b9128",
                                       "catalog/results/20261218T223749Z-019766ed"), 2):
            saved = json.loads((SUPPORT.parents[1] / path / "report.json").read_text())
            reference = next(s["hits"] for s in saved["summary"]
                             if (s["pattern"], s["context"]) == ("P1", "history"))
            for row, summary in zip(rows, saved["summary"], strict=True):
                self.assertEqual(row[0].split()[0], "Reglas" if summary["pattern"] == "rules" else summary["pattern"])
                self.assertEqual(row[1], {"local": "Sin modelo", "yaml": "YAML",
                                          "history": "Historial"}[summary["context"]])
                count = f'{summary["hits"]}/{summary["turns"]}'
                passed = summary["hits"] >= max(reference, 10) and summary["violations"] == 0
                self.assertEqual(row[column], f"**{count}**" if passed else count)

    def test_support_sections_and_vpn_walkthrough_match(self):
        guide = (ROOT / "docs/soporte-ti.md").read_text()
        cells = json.loads(SUPPORT.read_text())["cells"]
        notebook = "\n".join("".join(c["source"]) for c in cells if c["cell_type"] == "markdown")
        headings = r"^## (\d+)\. (.+)$"
        sections = re.findall(headings, guide, re.MULTILINE)
        self.assertEqual([int(n) for n, _ in sections], list(range(1, 13)))
        self.assertEqual(sections, re.findall(headings, notebook, re.MULTILINE))

        report = SUPPORT.parents[1] / "catalog/profile-results/gpt-6-luna/report.json"
        turns = [r for r in json.loads(report.read_text())["turns"]
                 if (r["pattern"], r["context"], r["segment"]) == ("P1", "yaml", "missing")]
        self.assertEqual(len(turns), 3)
        for row in turns:
            line = f'| {row["turn"]} | {row["user"]} | `{row["proposal"]["action"]}` | {row["response"]} |'
            self.assertIn(line, guide)

    def test_support_replay_without_external_services(self):
        cells = json.loads(SUPPORT.read_text())["cells"]
        scope = {}
        with (contextlib.chdir(SUPPORT.parent), contextlib.redirect_stdout(io.StringIO()),
              patch.object(sys, "path", list(sys.path)), patch("IPython.display.display"),
              patch("socket.socket.connect", side_effect=AssertionError("Unexpected network"))):
            for cell in cells:
                if cell["cell_type"] == "code":
                    self.assertIsInstance(cell["execution_count"], int)
                    self.assertFalse(any(o["output_type"] == "error" for o in cell["outputs"]))
                    exec(compile("".join(cell["source"]), SUPPORT.name, "exec"), scope)
        for name in ("initial", "catalog"):
            run = scope[name]
            self.assertEqual(len(run.summary), 7)
            self.assertEqual(len(run.turns), 84)
            self.assertEqual(sum(r["calls"] for r in run.summary), len(run.calls))
        self.assertEqual(len(scope["catalog"].calls), 100)
        self.assertEqual(len(scope["initial"].calls), 92)
        rows = scope["catalog"].rows("P3", "yaml")
        self.assertEqual(scope["proposal_check"](rows)[1:], ["11/12", 1, "12/12"])
        self.assertEqual(scope["precision_counts"](rows, "create"), (4, 5))
        self.assertEqual(scope["precision_cell"](scope["precision_counts"](rows, "ask_scope")), "—")
        for pair in scope["BANK"]:
            proposals = scope["catalog"].rows(*pair)
            counted = sum(scope["precision_counts"](proposals, action)[1] for action in scope["actions"])
            self.assertEqual(counted, len(proposals))
