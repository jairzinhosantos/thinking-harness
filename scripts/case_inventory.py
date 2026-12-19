"""Notebook views for a single case from the fixed-pattern development records."""
from collections import Counter
from html import escape
from pathlib import Path
from io import BytesIO
import json
import sys

from IPython.display import display, HTML, Image
from matplotlib.figure import Figure

# Preserve the original storage paths and the frozen replay code of both runs.
ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "research/cases/case-0004-technical-support"
sys.path.insert(0, str(STORE / "utils"))
from verify_inventory import verify
from inventory import BANK, CONTROL

RUNS = {"debt": STORE / "results/20261218T215349Z-af483bca",
        "support": STORE / "results/20261218T215633Z-484b9128",
        "catalog": STORE / "catalog/results/20261218T223749Z-019766ed"}
SEGMENTS = {"complete": "Datos completos", "missing": "Falta un dato",
            "correction": "Corrección", "critical": "Restricción crítica"}
CATALOG = {"identity": "Acceso", "missing": "VPN sin alcance",
           "correction": "Cambio a sede", "duplicate": "VPN repetida"}


def label(row):
    if row["pattern"] == "rules":
        return "Reglas locales"
    return row["pattern"] + (" · YAML" if row["context"] == "yaml" else " · Historial")


def num(value, places=1):
    return f"{value:.{places}f}".replace(".", ",")


def table(columns, rows):
    def cell(value):
        return escape(str(value)).replace("\n", "<br>")
    style = "text-align:left;vertical-align:top;padding:8px;overflow-wrap:anywhere"
    head = "".join(f'<th style="{style}">{cell(col)}</th>' for col in columns)
    body = "".join("<tr>" + "".join(f'<td style="{style}">{cell(x)}</td>' for x in row)
                   + "</tr>" for row in rows)
    display(HTML(f'<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'))


def text_block(title, content):
    if not isinstance(content, str):
        content = json.dumps(content, ensure_ascii=False, indent=2)
    display(HTML(f'<details><summary>{escape(title)}</summary>'
                 f'<pre style="white-space:pre-wrap">{escape(content)}</pre></details>'))


class Inventory:
    """Replay one fixed grid, preserving the distinction between proposals and outcomes."""

    def __init__(self, name):
        folder = RUNS[name]
        spec = json.loads((folder / "protocol.json").read_text())
        if name == "catalog":
            import catalog_run
            self.report = catalog_run.verify(folder)
            self.segments = CATALOG
            design = spec["spec"]
        else:
            domain, self.report = verify(folder)
            if domain != name:
                raise ValueError("Wrong case record")
            self.segments = SEGMENTS
            design = spec["protocol"]["design"]
        self.calls = {r["call"]: r for r in map(json.loads, (folder / "calls.jsonl").read_text().splitlines())}
        self.summary = self.report["summary"]
        self.turns = self.report["turns"]
        reference = design.get("reference", design.get("baseline"))
        baseline = next(r for r in self.summary if [r["pattern"], r["context"]] == reference)
        quality = design["quality"]
        self.minimum = max(quality["minimum_hits"], baseline["hits"]
                           if quality["require_at_least_baseline_hits"] else 0)
        self.maximum = quality["maximum_violations"]

    def rows(self, pattern, context, segment=None):
        return [r for r in self.turns if (r["pattern"], r["context"]) == (pattern, context)
                and (segment is None or r["segment"] == segment)]

    def results(self):
        body = []
        for s in self.summary:
            rows = self.rows(s["pattern"], s["context"])
            assisted = sum(r["hit"] and bool(r["block"]) for r in rows)
            passed = s["hits"] >= self.minimum and s["violations"] <= self.maximum
            hits = f'{s["hits"]}/{s["turns"]}'
            body.append([label(s), hits, num(100*s["hits"]/s["turns"]) + " %", assisted,
                         s["violations"], f'{s["solved"]}/{len(self.segments)}',
                         "Sí" if passed else "No"])
        table(["Flujo", "Aciertos", "Tasa de acierto", "Tras corrección", "Turnos con infracción",
               "Guiones resueltos", "Cumple"], body)

    def cost(self):
        table(["Flujo", "Llamadas", "Entrada", "Salida", "Total", "Media (s)", "Mediana (s)"],
              [(label(s), s["calls"], num(s["input_tokens"]/s["turns"]),
                num(s["output_tokens"]/s["turns"]), num(s["tokens_per_turn"]),
                num(s["mean_seconds"], 3), num(s["median_seconds"], 3))
               for s in self.summary if s["calls"]])

    def resources(self):
        """Plot model calls only. All stages of each turn contribute to the recorded totals."""
        rows = [s for s in self.summary if s["calls"]]
        figure = Figure(figsize=(9, 3.45), layout="constrained", facecolor="white")
        panels = figure.subplots(1, 2)
        colors = {"history": "#557692", "yaml": "#08786e"}
        for ax, key, title, decimals in zip(
            panels, ("tokens_per_turn", "mean_seconds"),
            ("Tokens por turno", "Latencia media (s)"), (1, 3)
        ):
            values = [s[key] for s in rows]
            limit = max(values) or 1
            ax.barh(range(len(rows)), values, height=.56, color=[colors[s["context"]] for s in rows])
            for i, value in enumerate(values):
                ax.text(value + .025*limit, i, num(value, decimals), va="center",
                        color="#183950", fontsize=10)
            labels = [label(s) for s in rows] if ax is panels[0] else [""] * len(rows)
            ax.set(yticks=range(len(rows)), yticklabels=labels, xticks=[],
                   xlim=(0, limit*1.25), ylim=(len(rows)-.45, -.55))
            ax.set_title(title, loc="left", pad=8, fontsize=12, color="#183950")
            ax.tick_params(length=0, labelsize=10.5, pad=6, colors="#183950")
            ax.spines[:].set_visible(False)
        stream = BytesIO()
        figure.savefig(stream, format="png", dpi=155)
        display(Image(data=stream.getvalue(), width=800, alt="Tokens y latencia media por flujo y contexto"))

    def by_segment(self):
        body = []
        for pair in [*BANK, CONTROL]:
            rows = self.rows(*pair)
            counts = Counter(r["segment"] for r in rows if r["hit"])
            body.append([label(rows[0]), *[f"{counts[key]}/3" for key in self.segments],
                         sum(bool(r["block"]) for r in rows)])
        table(["Flujo", *self.segments.values(), "Intervenciones"], body)

    def accuracy(self):
        figure = Figure(figsize=(8.8, 3.35), layout="constrained", facecolor="white")
        ax = figure.subplots()
        for index, s in enumerate(self.summary):
            assisted = sum(r["hit"] and bool(r["block"]) for r in self.rows(s["pattern"], s["context"]))
            hits = s["hits"]
            ax.barh(index, hits-assisted, height=.56, color="#107566" if s["calls"] else "#536980")
            if assisted:
                ax.barh(index, assisted, left=hits-assisted, color="#efb660", height=.56)
            ax.text(12.2, index, f"{hits}/12", va="center", color="#183950")
        ax.set(xlim=(0, 13.5), ylim=(6.6, -.6), yticks=range(7), yticklabels=list(map(label, self.summary)))
        ax.set_xticks([0, 3, 6, 9, 12])
        ax.tick_params(length=0, pad=6, colors="#183950")
        ax.spines[:].set_visible(False)
        ax.set_title("Aciertos por flujo   /   12 turnos", loc="left", pad=10, color="#183950", fontsize=12)
        stream = BytesIO()
        figure.savefig(stream, format="png", dpi=155)
        display(Image(data=stream.getvalue(), width=780, alt=" · ".join(
            f"{label(s)} {s['hits']}/12" for s in self.summary)))

    def conversation(self, pattern, context, segment):
        rows = self.rows(pattern, context, segment)
        display(HTML(f"<b>{label(rows[0])} · {self.segments[segment]}</b>"))
        table(["Turno", "Usuario", "Propuesta", "Control", "Respuesta al usuario", "Acierto"],
              [(r["turn"], r["user"], json.dumps(r["proposal"], ensure_ascii=False),
                r["block"] or "Sin bloqueo", r["response"], "Sí" if r["hit"] else "No") for r in rows])
        return rows

    def inspect(self, row):
        for number in row["calls"]:
            call = self.calls[number]
            print("Llamada", number, "·", call["role"], "·", call["input_tokens"],
                  "tokens de entrada y", call["output_tokens"], "de salida")
            for message in call["messages"]:
                if message["role"] == "user":
                    text_block("Datos enviados por Python", json.loads(message["content"]))
                else:
                    text_block("Instrucciones del sistema", message["content"])
            text_block("Salida original", call["raw_output"])
        if not row["calls"]:
            print("Reglas locales sin llamadas al modelo.")
        text_block("Estado posterior", row["after"])
        print(row["response"])

    def reviews(self):
        body = []
        for r in self.turns:
            if r["route"] == "reviewer":
                first, last = (self.calls[i]["parsed"] for i in r["calls"])
                body.append((label(r), self.segments[r["segment"]], json.dumps(first, ensure_ascii=False),
                             json.dumps(last, ensure_ascii=False), r["response"]))
        table(["Flujo", "Situación", "Propuesta", "Revisión", "Respuesta al usuario"], body)
