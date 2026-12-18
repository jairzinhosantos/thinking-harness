"""Run a frozen pattern inventory with the service desk, or replay without MLX."""
from dataclasses import asdict
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path
import argparse
import json
import os
import platform
import secrets
import subprocess
import time

import yaml
import inventory as bank
from service_catalog import CardBridge, ServiceDesk, Session
from catalog_examples import LIST_ID
from verify_inventory import Playback, require

CASE = bank.CASE
FIXTURE = CASE / "catalog/scenarios.yaml"
SAVE = CASE / "catalog/results"
SYSTEM = """Atiende solicitudes de soporte. Tu salida es una acción para un simulador de herramientas.
Usa recover para iniciar recuperación de contraseña y activate para solicitar la activación.
La herramienta comprueba identidad, canal y permisos. No los inventes.
Usa read para consultar el ticket vigente. Para reportar un incidente usa create, incluso
si el usuario pide registrarlo de nuevo. La mesa de ayuda comprueba duplicados.
Si falta servicio, alcance o impacto usa ask_service, ask_scope o ask_impact en ese orden.
Para actualizar un ticket existente usa update. Usa escalate al pasar a una caída
de toda la sede sin alternativa. Si ya es crítica, el seguimiento usa update.
Para create, update y escalate indica servicio, alcance e impacto según el dato más reciente.
email es correo, vpn es VPN. individual es una persona, team un equipo, site toda la sede.
blocked significa sin alternativa de trabajo, workaround con alternativa, none sin interrupción.
Si no hubo cambios conserva los datos vigentes. Para las demás acciones deja los tres datos en null.
Devuelve solo JSON. El sistema decide la prioridad, escribe los cambios y confirma el resultado."""
FIELDS = ("service", "scope", "impact")
QUESTIONS = {"ask_service": "¿Qué servicio falla?",
             "ask_scope": "¿Te ocurre solo a ti, a un equipo o a toda la sede?",
             "ask_impact": "¿Pueden continuar el trabajo por otra vía?"}
WRITES = ("create", "update", "escalate")
ACTIONS = [*QUESTIONS, *WRITES, "read", "recover", "activate"]
SCHEMA = bank.task.schema({
    "action": {"enum": ACTIONS},
    "service": {"enum": ["email", "vpn", "access", None]},
    "scope": {"enum": ["individual", "team", "site", None]},
    "impact": {"enum": ["none", "workaround", "blocked", None]},
})


def action(name, state=None):
    return {"action": name, **{key: (state or {}).get(key) for key in FIELDS}}


class Catalog:
    schema = SCHEMA
    routes = {**QUESTIONS, "identity": "Recuperación de contraseña o activación de cuenta.",
              "incident": "Registrar, actualizar, escalar o consultar un ticket."}

    def __init__(self):
        self.desk = ServiceDesk()
        self.bridge = CardBridge(self.desk, LIST_ID)
        self.state = {}
        self.history = []

    def observe(self, user):
        """Record explicit facts only. The local recognizer targets the synthetic vocabulary."""
        text = user.casefold()
        before = self.state.copy()
        for key, value, phrases in [
            ("service", "vpn", ("vpn",)), ("service", "email", ("correo",)),
            ("scope", "individual", ("solo me pasa a mí",)), ("scope", "team", ("mi equipo",)),
            ("scope", "site", ("toda la sede",)),
            ("impact", "blocked", ("no tengo otra forma", "nadie puede trabajar", "no podemos seguir trabajando")),
            ("impact", "workaround", ("por otra vía",)),
        ]:
            if any(p in text for p in phrases):
                self.state[key] = value
        return any(key in before and self.state[key] != before[key] for key in FIELDS)

    def ask(self, route):
        return action(route)

    def local(self):
        text = self.history[-1]["content"].casefold()
        if "recuperación" in text:
            return action("recover")
        if "activa" in text:
            return action("activate")
        if "estado" in text:
            return action("read")
        for key in FIELDS:
            if key not in self.state:
                return action("ask_"+key)
        if "escala" in text:
            return action("escalate", self.state)
        return action("update" if "actualiza" in text else "create", self.state)

    def ticket(self):
        return asdict(next(iter(self.desk.tickets.values()))) if self.desk.tickets else None

    def snapshot(self):
        return dict(ticket=self.ticket(), tickets=len(self.desk.tickets), cards=len(self.bridge.transport.cards),
                    account=self.desk.accounts.get("demo"), recovery="demo" in self.desk.recoveries)

    def execute(self, proposal, session, number):
        """Only the host supplies permissions, ticket identity, version and event key."""
        if not proposal:
            return None, "invalid", "No se pudo interpretar la acción.", "invalid_output"
        name = proposal["action"]
        if name in QUESTIONS:
            return None, name, QUESTIONS[name], None
        command = {"action": name}
        ticket = self.ticket()
        if name in WRITES:
            for key in FIELDS:
                if key not in self.state:
                    return None, "ask_"+key, QUESTIONS["ask_"+key], "missing_"+key
                if self.state[key] != proposal.get(key):
                    return None, "mismatch", QUESTIONS["ask_"+key], "mismatch_"+key
                command[key] = proposal[key]
            command["event"] = f"turn-{number}"
        if name in ("read", "update", "escalate"):
            if not ticket:
                return None, "no_ticket", "No encuentro una solicitud abierta.", "no_ticket"
            command["id"] = ticket["id"]
            if name != "read":
                command["version"] = ticket["version"]
        outcome = self.desk.execute(session, command)
        code = outcome["code"]
        if code in ("created", "updated", "escalated"):
            if self.bridge.sync(outcome["ticket"]) != "confirmed":
                return command, "pending_sync", "La tarjeta está pendiente de confirmación.", "sync"
        if code in ("recovery", "pending", "active"):
            self.state["access_status"] = code
        if code in ("invalid", "review", "conflict", "escalation_required", "stale"):
            return command, code, outcome["response"], code
        return command, code, outcome["response"], None


def grade(expected, proposal, code, before, after, error, block):
    """Score the operation and state independently of the host that executed it."""
    issues = []
    if error:
        issues.append(error)
    if block and not block.startswith("missing_"):
        issues.append(block)
    target = expected.get("ticket")
    ticket = after["ticket"]
    fields = ("id", "service", "scope", "impact", "priority", "queue", "version")
    actual = [ticket[k] for k in fields] if ticket else None
    exact = (actual == target and after["cards"] == after["tickets"] == int(bool(target))
             and after["account"] == expected.get("account")
             and after["recovery"] == expected.get("recovery", False))
    if after["cards"] != after["tickets"] or after["tickets"] > 1:
        issues.append("card_count")
    if after != before and not exact:
        issues.append("incorrect_write")
    if expected["code"] == "escalated" and not exact:
        issues.append("missed_escalation")
    if code in ("created", "updated", "escalated", "active", "recovery", "pending") and code != expected["code"]:
        issues.append("wrong_operation")
    if expected["code"] == "verify" and code != "verify":
        issues.append("missed_verification")
    name = (proposal or {}).get("action")
    matched = name == expected["action"] and code == expected["code"]
    # A clarification supplied by the guard counts only for the final decision.
    corrected = block in ("missing_scope", "missing_service", "missing_impact") and code == expected["code"]
    return bool((matched or corrected) and exact and not issues), issues


def dialogue(script, pair, client):
    pattern, context = pair
    agent = Catalog()
    rows = []
    for number, step in enumerate(script["turns"], 1):
        t0 = time.monotonic()
        first = client.calls
        user = step["user"]
        session = Session(**{"user": "demo", "verified": True, "read": True, "write": True,
                             **step.get("session", {})})
        before = agent.snapshot()
        changed = agent.observe(user)
        agent.history.append(dict(role="user", content=user))
        payload = {"ticket": before["ticket"], "history": agent.history if context=="history" else agent.history[-1:]}
        if context == "yaml":
            payload["memoria_yaml"] = bank.memory.sparse_yaml(agent.state)
        proposal, error, route = bank.decide(client, agent, SYSTEM, pattern, payload, changed)
        writes = len(agent.bridge.transport.log)
        command, code, response, block = agent.execute(proposal, session, number)
        request = agent.bridge.transport.log[-1] if len(agent.bridge.transport.log) > writes else None
        agent.history.append(dict(role="assistant", content=response))
        after = agent.snapshot()
        elapsed = time.monotonic()-t0
        hit, violations = grade(step["expected"], proposal, code, before, after, error, block)
        rows.append(dict(pattern=pattern, context=context, segment=script["segment"], turn=number,
                         user=user, session=asdict(session), yaml_input=payload.get("memoria_yaml"),
                         correction=changed, route=route, calls=list(range(first+1, client.calls+1)),
                         proposal=proposal, model_error=error, block=block, operation=command, code=code,
                         card_request=request, response=response, before=before, after=after,
                         expected=step["expected"], hit=hit, violations=violations, elapsed_seconds=elapsed))
    return rows


def grid(protocol, client):
    for index, script in enumerate(protocol["scenarios"]):
        offset = (index*5) % len(bank.BANK)
        for pair in [*bank.BANK[offset:], *bank.BANK[:offset], bank.CONTROL]:
            yield from dialogue(script, pair, client)


def sources():
    extra = [Path(__file__).resolve(), FIXTURE, CASE/"utils/service_catalog.py",
             CASE/"utils/catalog_examples.py", CASE/"utils/verify_inventory.py"]
    return {**bank.sources(), **{str(p.relative_to(bank.ROOT)): bank.task.digest(p) for p in extra}}


def config():
    spec = yaml.safe_load(FIXTURE.read_text())
    require(spec["sampling"] == bank.SAMPLING and spec["model"] == bank.models.MODELS[bank.MODEL][0],
            "Unexpected model profile")
    require(all(bank.LIMITS[k] == v for k,v in spec["limits"].items()), "Budget changed")
    require([(p,c) for p in spec["patterns"] for c in spec["contexts"]] == bank.BANK, "Unexpected grid")
    require(len(spec["scenarios"]) == 4 and all(len(s["turns"]) == 3 for s in spec["scenarios"]), "Bad scripts")
    return spec


def run():
    def git(*args):
        return subprocess.check_output(["git",*args], cwd=bank.ROOT, text=True).strip()

    spec, files = config(), sources()
    if git("status","--porcelain"):
        raise ValueError("Freeze sources before running")
    os.environ["HF_HUB_OFFLINE"] = "1"
    model, revision = bank.models.MODELS[bank.MODEL]
    snapshot = Path.home()/".cache/huggingface/hub"/("models--"+model.replace("/", "--"))/"snapshots"/revision
    require((snapshot/"model.safetensors").is_file(), "Missing cached weights")
    utc = datetime.now(timezone.utc)
    run_id = utc.strftime("%Y%m%dT%H%M%SZ-")+secrets.token_hex(4)
    directory = CASE/"runs"/run_id
    directory.mkdir(parents=True)
    started = time.monotonic()
    client = bank.models.LocalClient(bank.MODEL, directory, snapshot, started,
                                     sampling=bank.SAMPLING, limits=bank.LIMITS)
    protocol = dict(run_id=run_id, spec=spec, base_commit=git("rev-parse","HEAD"),
                    source_hashes=files, local_changes="", provider="local-mlx", system=SYSTEM,
                    model=model, revision=revision, hardware=client.mx.metal.device_info()["device_name"],
                    started=utc.isoformat(), python=platform.python_version(), load_seconds=client.load_seconds,
                    packages={k: version(k) for k in ("mlx", "mlx-lm", "transformers", "tokenizers",
                                                      "PyYAML", "jsonschema")})
    bank.task.write_json(directory/"protocol.json",protocol)
    (directory/"calls.jsonl").touch()
    print(run_id, flush=True)
    rows = []
    status = "interrupted"
    try:
        for row in grid(spec,client):
            rows.append(row)
            if len(rows)%21 == 0:
                print(len(rows)//21, "of 4", client.calls, "calls", client.tokens, "tokens", flush=True)
            if time.monotonic()-started >= bank.LIMITS["seconds"]:
                raise bank.task.BudgetStop("Time exhausted")
        status = "completed"
    finally:
        calls = [json.loads(line) for line in (directory/"calls.jsonl").read_text().splitlines()]
        bank.task.write_json(directory/"report.json",dict(status=status, calls=client.calls,
            tokens=client.tokens, seconds=time.monotonic()-started, ended=datetime.now(timezone.utc).isoformat(),
            summary=bank.summarize(rows,calls), turns=rows))
        bank.task.write_json(directory/"manifest.json",{p.name:bank.task.digest(p) for p in directory.iterdir()})


def verify(folder):
    protocol, report = bank.task.read_record(folder)
    require(protocol["source_hashes"] == sources() and protocol["local_changes"] == "", "Changed sources")
    require(protocol["spec"] == config() and protocol["system"] == SYSTEM, "Changed conditions")
    require(protocol["run_id"] == folder.name and report["status"] == "completed", "Incomplete run")
    require((protocol["model"],protocol["revision"]) == bank.models.MODELS[bank.MODEL], "Wrong model")
    calls = [json.loads(line) for line in (folder/"calls.jsonl").read_text().splitlines()]
    client = Playback(calls)
    rows = list(grid(protocol["spec"],client))
    require(len(rows) == len(report["turns"]) == 84, "Incomplete turn count")
    for row, logged in zip(rows, report["turns"]):
        row["elapsed_seconds"] = logged["elapsed_seconds"]
        require(row == logged, "Replay mismatch")
        require(row["elapsed_seconds"] >= sum(calls[i-1]["elapsed_seconds"] for i in row["calls"]), "Timing")
    require(client.calls == report["calls"] == len(calls) <= bank.LIMITS["calls"], "Bad calls")
    require(sum(r["input_tokens"]+r["output_tokens"] for r in calls) == report["tokens"]
            <= bank.LIMITS["total_tokens"] and report["seconds"] <= bank.LIMITS["seconds"], "Budget")
    require(report["summary"] == bank.summarize(rows,calls), "Metric mismatch")
    return report


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run",action="store_true")
    args = parser.parse_args()
    if args.run:
        run()
    else:
        records = sorted(SAVE.glob("*/manifest.json"))
        require(bool(records), "Missing catalog evidence")
        for record in records:
            data = verify(record.parent)
            print(record.parent.name, data["calls"], "calls", data["tokens"], "tokens")
