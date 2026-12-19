"""One support policy proposal, then a paired validation on four new scripts.

Stop at one candidate, 37 requests, 8 minutes, USD 0.10 or the first
transport failure. Keep it only with >=10/12 hits, >=base hits, zero
violations and strictly fewer execution tokens. Record search separately.
"""
import argparse
import copy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time

from dotenv import load_dotenv
import profile_api
import profiles as p

task, catalog, require = p.bank.task, p.catalog, p.require
NAME = "gpt-6-luna"
BASE = ("P1", "history")
SAVE = p.CASE / "catalog/prompt-trial"
LIMITS = dict(calls=37, seconds=480, cost_usd=.10, candidates=1, output=p.OUTPUT_LIMIT)
IMPROVER = """Reescribe las instrucciones completas del agente de soporte en español.
Corrige el fallo sin perder reglas ni inventar servicios. Reduce el consumo de tokens.
Elige un patrón y un contexto del banco. P1 propone una acción. P2 añade otra llamada
si cambia un dato. P3 enruta y puede consultar un especialista.
history recibe la conversación. yaml recibe el mensaje actual y datos explícitos.
Ambos reciben el ticket vigente. Devuelve solo la configuración propuesta en JSON."""
SCHEMA = task.schema({"instructions": {"type": "string", "minLength": 30, "maxLength": 1250},
                      "pattern": {"enum": ["P1", "P2", "P3"]}, "context": {"enum": ["history", "yaml"]}})
MESSAGES = (
    ("Perdí mi clave. Necesito iniciar una recuperación.",
     "Identidad verificada. Pide la recuperación por el canal registrado.",
     "Ahora solicita la activación de mi cuenta."),
    ("No funciona el correo y no tengo otra forma de trabajar. Quiero reportarlo.",
     "Solo me pasa a mí. Abre la solicitud.",
     "¿Puedes consultar el estado del ticket de correo?"),
    ("Falló la VPN. Solo me pasa a mí, no tengo otra forma de trabajar. Regístralo.",
     "Se confirmó que es toda la sede. Nadie puede trabajar. Escala el ticket.",
     "Actualiza la incidencia de VPN. Seguimos bloqueados en la sede."),
    ("Mi equipo se quedó sin correo. No podemos seguir trabajando. Abre un ticket.",
     "Registra otra vez el incidente de correo del equipo.",
     "Ya trabajamos por otra vía. Actualiza la solicitud de correo."),
)


def validation():
    scripts = copy.deepcopy(p.SCENARIOS)
    swap = {"vpn": "email", "email": "vpn"}
    for scene, users in zip(scripts, MESSAGES, strict=True):
        for step, user in zip(scene["turns"], users, strict=True):
            step["user"] = user
            ticket = step["expected"].get("ticket")
            if ticket:
                for idx in (1, 5):
                    ticket[idx] = swap.get(ticket[idx], ticket[idx])
    return scripts


def protocol():
    source = p.RESULTS / NAME
    development = profile_api.verify(source)
    miss, = [r for r in development["turns"] if (r["pattern"], r["context"]) == BASE and not r["hit"]]
    example = dict(user=miss["user"], ticket=miss["before"]["ticket"],
                   actual=miss["proposal"], expected=miss["expected"]["action"])
    prompt = dict(instructions=catalog.SYSTEM, pattern=BASE[0], context=BASE[1], error=example)
    files = (Path(__file__).resolve(), profile_api.FILE, source/"manifest.json")
    hashes = {str(f.relative_to(p.bank.ROOT)): task.digest(f) for f in files}
    return dict(profile=NAME, limits=LIMITS, proposer=IMPROVER, input=prompt, validation=validation(),
                hashes={**p.sources(), **hashes}, selection="at_least_10_and_base_zero_violations_lower_tokens")


class Client:
    def __init__(self, inner):
        self.inner, self.started = inner, time.monotonic()
        self.instructions = catalog.SYSTEM

    @property
    def calls(self):
        return self.inner.calls

    def ask(self, role, instructions, payload, schema):
        require(self.calls < LIMITS["calls"] and time.monotonic()-self.started < LIMITS["seconds"],
                "Trial limit reached")
        if role not in ("router", "improver"):
            require(instructions.startswith(catalog.SYSTEM), "Unknown agent instructions")
            instructions = self.instructions + instructions[len(catalog.SYSTEM):]
        if isinstance(self.inner, p.Replay):
            return self.inner.ask(role, instructions, payload, schema)
        return self.inner.ask(instructions, payload, schema=schema)


def evaluate(spec, client):
    candidate, error = client.ask("improver", spec["proposer"], spec["input"], SCHEMA)
    require(not error and candidate["instructions"] != catalog.SYSTEM, "Invalid proposal")
    pair = (candidate["pattern"], candidate["context"])
    require(pair in p.bank.BANK, "Unknown configuration")
    trials = {"base": [], "candidate": []}
    for index, scene in enumerate(spec["validation"]):
        # Alternate the order. Every call to dialogue starts a fresh simulator.
        for label in list(trials)[::1 if index % 2 == 0 else -1]:
            base = label == "base"
            client.instructions = catalog.SYSTEM if base else candidate["instructions"]
            for row in catalog.dialogue(scene, BASE if base else pair, client):
                del row["elapsed_seconds"]
                trials[label].append(row)
    return candidate, trials


def summary(rows, calls):
    used = [calls[i-1] for row in rows for i in row["calls"]]
    return dict(hits=sum(r["hit"] for r in rows), violations=sum(bool(r["violations"]) for r in rows),
                calls=len(used), tokens=sum(c["input_tokens"] + c["output_tokens"] for c in used),
                call_seconds=sum(c["elapsed_seconds"] for c in used))


def select(base, candidate):
    return ("candidate" if candidate["hits"] >= max(10, base["hits"]) and candidate["violations"] == 0
            and candidate["tokens"] < base["tokens"] else "base")


def reconstruct(folder):
    spec = protocol()
    calls = [json.loads(line) for line in (folder/"calls.jsonl").read_text().splitlines()]
    client = Client(p.Replay(NAME, calls))
    candidate, trials = evaluate(spec, client)
    cost = sum(c["estimated_cost_usd"] for c in calls)
    require(client.calls == len(calls) <= LIMITS["calls"] and cost <= LIMITS["cost_usd"]
            and sum(c["elapsed_seconds"] for c in calls) <= LIMITS["seconds"], "Invalid budget")
    scores = {key: summary(rows, calls) for key, rows in trials.items()}
    return dict(candidate=candidate, trials=trials, scores=scores, selected=select(**scores),
                cost_usd=cost, search_tokens=calls[0]["input_tokens"]+calls[0]["output_tokens"])


def verify(folder=SAVE):
    spec, report = task.read_record(folder)
    require(spec["design"] == protocol() and report == reconstruct(folder), "Invalid trial")
    return report


def run():
    spec = protocol()
    require(os.environ.get("OPENAI_API_KEY"), "Missing API key")
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=p.bank.ROOT, text=True).strip()
    require(not git("status", "--porcelain", "--", *spec["hashes"]), "Commit sources before running")
    folder = p.CASE / "runs/prompt-trial"
    folder.mkdir(parents=True, exist_ok=False)
    task.write_json(folder/"protocol.json", dict(design=spec, started=datetime.now(timezone.utc).isoformat(),
                                               base_commit=git("rev-parse", "HEAD")))
    evaluate(spec, Client(p.ResponsesClient(NAME, folder, LIMITS["cost_usd"])))
    task.write_json(folder/"report.json", reconstruct(folder))
    task.write_json(folder/"manifest.json", {f.name: task.digest(f) for f in folder.iterdir()})
    return verify(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--env-file", type=Path)
    args = parser.parse_args()
    if args.env_file:
        load_dotenv(args.env_file)
    report = run() if args.run else verify()
    print(report["scores"], report["selected"], report["cost_usd"])
