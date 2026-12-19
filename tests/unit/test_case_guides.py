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
        self.assertIn("pattern-comparison.svg", index)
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
                flow = next(c for c in cells[:first] if "diagram" in c["metadata"])
                data = flow["metadata"]["diagram"]
                diagram = path.parents[1] / data["source"]
                self.assertIn("sequenceDiagram", diagram.read_text())
                self.assertEqual(hashlib.sha256(diagram.read_bytes()).hexdigest(), data["source_sha256"])
                png = base64.b64decode(flow["attachments"]["workflow.png"]["image/png"])
                self.assertEqual(hashlib.sha256(png).hexdigest(), data["preview_sha256"])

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
