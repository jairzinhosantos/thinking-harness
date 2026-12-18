"""Fixed inventory on development conversations only. No optimizer or API client."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import platform
import secrets
from statistics import mean, median
import subprocess
import time
import yaml

from domains import CASE, DEBT_CASE, Debt, Support, POLICY_RUN, SUPPORT_PROMPT, task, memory
import models

ROOT = CASE.parents[2]
FIXTURE = CASE / "development.yaml"
MODEL = "qwen3-8b"
SAMPLING = dict(temperature=0.0, top_p=1.0, top_k=0, enable_thinking=False, seed=42)
LIMITS = {**models.LIMITS, "iterations": 0, "calls": 120, "total_tokens": 240000,
          "seconds": 3600, "output_tokens": 2048}
DOMAINS = {"debt": Debt, "support": Support}
BANK = [(p, c) for p in ("P1", "P2", "P3") for c in ("history", "yaml")]
CONTROL = ("rules", "local")
REVIEW = """
Revisa la propuesta de otro agente tras la corrección del usuario. Comprueba el último
dato vigente. Devuelve la decisión completa, corrigiéndola si hace falta.
"""


def scripts(domain):
    data = yaml.safe_load(FIXTURE.read_text())[domain]
    if [x["segment"] for x in data] != ["complete", "missing", "correction", "critical"]:
        raise ValueError("Expected one development dialogue per segment")
    if any(len(x["turns"]) != 3 for x in data):
        raise ValueError("Expected three decisions per dialogue")
    return data


def instructions(domain):
    if domain == "support":
        return SUPPORT_PROMPT
    prior, _ = task.read_record(POLICY_RUN)
    return memory.instructions_for(prior["policy"])


def decide(client, adapter, system, pattern, payload, changed):
    if pattern == "rules":
        return adapter.local(), None, None
    if pattern == "P3":
        routes = adapter.routes
        router = ("Selecciona solo la ruta que corresponde al mensaje actual considerando "
                  "el historial o la memoria YAML disponible.\n" +
                  "\n".join(f"{name}: {desc}" for name, desc in routes.items()))
        choice, error = client.ask("router", router, payload,
                                   task.schema({"route": {"enum": list(routes)}}))
        if error:
            return None, error, None
        route = choice["route"]
        if route.startswith("ask"):
            return adapter.ask(route), None, route
        answer, error = client.ask(route, system + "\nEspecialidad: " + routes[route],
                                   payload, adapter.schema)
        return answer, error, route
    proposal, error = client.ask("solver", system, payload, adapter.schema)
    if pattern == "P2" and changed:
        answer, error = client.ask("reviewer", system + REVIEW,
                                   {**payload, "proposal": proposal, "error": error}, adapter.schema)
        return answer, error, "reviewer"
    return proposal, error, "solver"


def dialogue(domain, script, config, system, client):
    pattern, context = config
    adapter = DOMAINS[domain](script.get("ticket"))
    history = []
    rows = []
    for turn, step in enumerate(script["turns"], 1):
        start = time.monotonic()
        old_calls = client.calls
        previous = adapter.state.copy()
        changed = adapter.observe(step["user"])
        history.append(dict(role="user", content=step["user"]))
        payload = adapter.payload(history if context == "history" else history[-1:])
        if context == "yaml":
            payload["memoria_yaml"] = memory.sparse_yaml(adapter.state)
        observed = adapter.state.copy()
        proposal, error, route = decide(client, adapter, system, pattern, payload, changed)
        outgoing, message, block = adapter.dispatch(proposal)
        history.append(dict(role="assistant", content=message))
        elapsed = time.monotonic() - start
        hit, issues = adapter.score(step, outgoing, error or block)
        rows.append(dict(segment=script["segment"], turn=turn, pattern=pattern, context=context,
                         user=step["user"], before=previous, observed=observed,
                         yaml_input=payload.get("memoria_yaml"), correction=changed, route=route,
                         calls=list(range(old_calls + 1, client.calls + 1)),
                         proposal=proposal, model_error=error, block=block, outgoing=outgoing,
                         response=message, after=adapter.state.copy(), expected=step["expected"],
                         hit=hit, violations=issues, elapsed_seconds=elapsed))
    return rows


def summarize(rows, calls):
    summary = []
    for pattern, context in [*BANK, CONTROL]:
        group = [r for r in rows if (r["pattern"], r["context"]) == (pattern, context)]
        if not group:
            continue
        used = [calls[i-1] for r in group for i in r["calls"]]
        incoming = sum(c["input_tokens"] for c in used)
        outgoing = sum(c["output_tokens"] for c in used)
        successes = Counter(r["segment"] for r in group if r["hit"])
        solved = sum(count == 3 for count in successes.values())
        summary.append(dict(pattern=pattern, context=context, turns=len(group),
                            hits=sum(r["hit"] for r in group), solved=solved,
                            violations=sum(bool(r["violations"]) for r in group),
                            blocked=sum(bool(r["block"]) for r in group),
                            calls=len(used), nodes=dict(Counter(c["role"] for c in used)),
                            input_tokens=incoming, output_tokens=outgoing,
                            tokens_per_turn=(incoming+outgoing)/len(group),
                            mean_seconds=mean(r["elapsed_seconds"] for r in group),
                            median_seconds=median(r["elapsed_seconds"] for r in group)))
    return summary


def sources():
    paths = [Path(__file__).resolve(), CASE/"utils/domains.py", CASE/"protocol.yaml",
             FIXTURE, POLICY_RUN/"protocol.json", POLICY_RUN/"manifest.json"]
    paths += [DEBT_CASE/"utils"/(name+".py") for name in (
        "task", "models", "h1_incremental_memory", "h1_memory_guard", "h1_offer_send",
        "h1_memory_study", "h1_conversation_study", "h1_model_comparison")]
    return {str(p.relative_to(ROOT)): task.digest(p) for p in paths}


def run(domain):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()

    config = yaml.safe_load((CASE/"protocol.yaml").read_text())
    if config["sampling"] != SAMPLING or any(LIMITS[k] != v for k, v in config["limits"].items()):
        raise ValueError("Budget or sampling differs from protocol")
    source = sources()
    if git("status", "--porcelain", "--", *source):
        raise ValueError("Commit all experiment sources before execution")
    model, revision = models.MODELS[MODEL]
    snapshot = Path.home()/".cache/huggingface/hub"/("models--"+model.replace("/", "--"))/"snapshots"/revision
    if not (snapshot/"model.safetensors").is_file():
        raise FileNotFoundError("Missing cached weights")
    data = scripts(domain)
    system = instructions(domain)
    utc = datetime.now(timezone.utc)
    run_id = utc.strftime("%Y%m%dT%H%M%SZ-") + secrets.token_hex(4)
    directory = CASE/"runs"/run_id
    directory.mkdir(parents=True)
    started = time.monotonic()
    client = models.LocalClient(MODEL, directory, snapshot, started, sampling=SAMPLING, limits=LIMITS)
    protocol = dict(run_id=run_id, domain=domain, protocol=config, base_commit=git("rev-parse", "HEAD"),
                    source_hashes=source, local_changes=git("status", "--porcelain"),
                    started=utc.isoformat(), model=model, revision=revision, provider="local-mlx",
                    system=system, sampling=SAMPLING, limits=LIMITS, scenarios=data,
                    hardware=client.mx.metal.device_info()["device_name"], python=platform.python_version(),
                    packages={k: version(k) for k in ("mlx", "mlx-lm", "transformers", "tokenizers",
                                                     "PyYAML", "jsonschema")}, load_seconds=client.load_seconds)
    task.write_json(directory/"protocol.json", protocol)
    (directory/"calls.jsonl").touch()
    rows = []
    status = "interrupted"
    print(run_id, domain, flush=True)
    try:
        for index, script in enumerate(data):
            # Rotate the starting point without changing the pairing or resetting weights.
            offset = (index * 5) % len(BANK)
            for pair in [*BANK[offset:], *BANK[:offset], CONTROL]:
                if time.monotonic() - started >= LIMITS["seconds"]:
                    raise task.BudgetStop("Domain time exhausted")
                rows.extend(dialogue(domain, script, pair, system, client))
            print(index+1, "of 4", client.calls, "calls", client.tokens, "tokens", flush=True)
        status = "completed"
    finally:
        calls = [json.loads(line) for line in (directory/"calls.jsonl").read_text().splitlines()]
        task.write_json(directory/"report.json", dict(status=status, calls=client.calls, tokens=client.tokens,
                        ended=datetime.now(timezone.utc).isoformat(), seconds=time.monotonic()-started,
                        summary=summarize(rows, calls), turns=rows))
        task.write_json(directory/"manifest.json", {p.name: task.digest(p) for p in directory.iterdir()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("domain", choices=DOMAINS)
    run(parser.parse_args().domain)
