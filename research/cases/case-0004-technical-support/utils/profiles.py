"""Replay or run the fixed support grid with the seven negotiation profiles."""
import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import subprocess
import time

from dotenv import load_dotenv

import catalog_run as catalog
from catalog_run import bank, CASE, require
from h1_conversation_study import API_RATES, ResponsesClient, OUTPUT_LIMIT
from h1_memory_study import LOCAL, MODELS

RESULTS = CASE / "catalog/profile-results"
RATES = {k: tuple(rates) for k, rates in API_RATES.items()}
CAPS = dict(zip(("gpt-6-luna", "gpt-6.2-sol", "gpt-6.2-astra"), (.12, 1.25, 4.75)))
LIMITS = dict(bank.LIMITS, context_tokens=6144, output_tokens=OUTPUT_LIMIT,
              total_tokens=360000, seconds=10800, mlx_memory_bytes=28 * 1024**3)
SCENARIOS = catalog.config()["scenarios"]
DESIGN = {"patterns": bank.BANK, "control": bank.CONTROL, "calls": 120,
          "turns_per_configuration": 12, "seed": "82000 + 100 * scenario_index + 10 * turn + call_index"}


def sources():
    paths = [Path(__file__).resolve(), Path(__file__).with_name("profiles.md")]
    return {**catalog.sources(), **{str(p.relative_to(bank.ROOT)): bank.task.digest(p) for p in paths}}


def profile_settings(name):
    if name in LOCAL:
        key, thinking = LOCAL[name]
        model, revision = bank.models.MODELS[key]
        sampling = dict(temperature=.6, top_p=.95, top_k=20, enable_thinking=thinking, seed=11)
        return dict(provider="mlx", model=model, revision=revision, sampling=sampling)
    return dict(provider="openai", model=name, reasoning_effort="low", cap_usd=CAPS[name],
                rates_per_million=list(RATES[name]))


def grid(client):
    for i, scene in enumerate(SCENARIOS):
        offset = (i * 5) % len(bank.BANK)
        for pair in [*bank.BANK[offset:], *bank.BANK[:offset], bank.CONTROL]:
            client.scenario = i
            client.turn = 0
            yield from catalog.dialogue(scene, pair, client)


class Transport:
    """One stream of requests per profile. Seeds depend on the turn, not the flow."""
    def __init__(self, name, directory, started):
        self.name, self.started, self.directory = name, started, directory
        self.api = name in CAPS
        if self.api:
            self.client = ResponsesClient(name, directory, CAPS[name])
        else:
            key, _ = LOCAL[name]
            model, revision = bank.models.MODELS[key]
            path = Path.home()/".cache/huggingface/hub"/("models--"+model.replace("/", "--"))/"snapshots"/revision
            require(any(path.glob("*.safetensors")), "Missing cached weights")
            self.client = bank.models.LocalClient(key, directory, path, started,
                                                  sampling=profile_settings(name)["sampling"], limits=LIMITS)

    @property
    def calls(self):
        return self.client.calls

    def ask(self, role, instructions, payload, schema):
        require(self.calls < LIMITS["calls"] and time.monotonic()-self.started < LIMITS["seconds"]
                and self.client.tokens + 6144 <= LIMITS["total_tokens"], "Budget reached")
        if self.api:
            return self.client.ask(instructions, payload, schema=schema)
        first = role in ("solver", "router")
        self.turn += int(first)
        self.client.seed(82000 + 100*self.scenario + 10*self.turn + int(not first))
        return self.client.ask(role, instructions, payload, schema)


class Replay:
    def __init__(self, name, calls):
        self.name, self.data, self.calls = name, calls, 0

    def ask(self, role, instructions, payload, schema):
        local = self.name in LOCAL
        entry = self.data[self.calls]
        self.calls += 1
        key = LOCAL[self.name][0] if local else "api"
        require(entry["messages"] == bank.models.messages_for(key, instructions, payload, schema),
                "Unexpected system or user input")
        require(entry["call"] == self.calls and 0 < entry["input_tokens"] <= 4096
                and 0 <= entry["output_tokens"] <= OUTPUT_LIMIT, "Invalid call counters")
        answer = entry["raw_output"]
        if local:
            require(entry["role"] == role, "Wrong role")
            if LOCAL[self.name][1]:
                answer = answer.partition("</think>")[2].strip()
            done, error = "stop", "output_limit"
        else:
            require(entry["model"].startswith(self.name), "Unexpected model")
            a, b = RATES[self.name]
            expected = (entry["input_tokens"]*a + entry["output_tokens"]*b)/1e6
            require(abs(entry["estimated_cost_usd"]-expected) < 1e-9, "Unexpected cost")
            done, error = "completed", "incomplete_response"
        reply = bank.models.parse_reply(answer, schema) if entry["finish_reason"] == done else (None, error)
        require(reply == (entry["parsed"], entry["error"]), "Wrong parsed output")
        return reply


def verify(folder):
    folder = Path(folder)
    protocol, report = bank.task.read_record(folder)
    name = protocol["profile"]
    require(name in MODELS and folder.name == name and protocol["settings"] == profile_settings(name),
            "Wrong profile")
    require(protocol["source_hashes"] == sources() and protocol["limits"] == LIMITS
            and protocol["design"] == json.loads(json.dumps(DESIGN)), "Changed protocol")
    calls = [json.loads(x) for x in (folder/"calls.jsonl").read_text().splitlines()]
    player = Replay(name, calls)
    rows = list(grid(player))
    require(len(rows) == len(report["turns"]) == 84 and report["status"] == "completed", "Missing turns")
    require(player.calls == len(calls) == report["calls"] <= LIMITS["calls"], "Call count")
    for logged, row in zip(report["turns"], rows):
        row["elapsed_seconds"] = logged["elapsed_seconds"]
        require(row == logged, "Replay mismatch")
        require(row["elapsed_seconds"] >= sum(calls[n-1]["elapsed_seconds"] for n in row["calls"]), "Timing")
    require(report["summary"] == bank.summarize(rows, calls), "Summary mismatch")
    require(report["tokens"] == sum(x["input_tokens"]+x["output_tokens"] for x in calls)
            <= LIMITS["total_tokens"] and report["seconds"] <= LIMITS["seconds"], "Resource limit")
    if name in CAPS:
        require(sum(x["estimated_cost_usd"] for x in calls) == report["cost_usd"] <= CAPS[name], "API cost")
    return report


def run(name):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=bank.ROOT, text=True).strip()
    paths = sources()
    require(not git("status", "--porcelain", "--", *paths), "Commit the profile protocol before inference")
    os.environ["HF_HUB_OFFLINE"] = "1"
    if name in CAPS:
        require(bool(os.environ.get("OPENAI_API_KEY")), "Missing API key")
    folder = CASE/"runs"/"profiles"/name
    folder.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    protocol = dict(profile=name, settings=profile_settings(name), design=DESIGN, limits=LIMITS,
                    started=datetime.now(timezone.utc).isoformat(), base_commit=git("rev-parse", "HEAD"),
                    source_hashes=paths, packages={k: version(k) for k in ("jsonschema", "PyYAML")})
    client = Transport(name, folder, started)
    if not client.api:
        protocol.update(hardware=client.client.mx.metal.device_info()["device_name"],
                        load_seconds=client.client.load_seconds)
        protocol["packages"].update({k: version(k) for k in ("mlx", "mlx-lm", "transformers")})
    bank.task.write_json(folder/"protocol.json", protocol)
    (folder/"calls.jsonl").touch()
    rows, status = [], "incomplete"
    try:
        for row in grid(client):
            rows.append(row)
            if len(rows) % 21 == 0:
                print(name, len(rows)//21, "of 4", client.calls, "calls", client.client.tokens, "tokens", flush=True)
        status = "completed"
    finally:
        calls = [json.loads(x) for x in (folder/"calls.jsonl").read_text().splitlines()]
        report = dict(status=status, calls=len(calls), tokens=client.client.tokens, seconds=time.monotonic()-started,
                      turns=rows, summary=bank.summarize(rows, calls), cost_usd=getattr(client.client,"cost",None))
        bank.task.write_json(folder/"report.json", report)
        bank.task.write_json(folder/"manifest.json", {p.name:bank.task.digest(p) for p in folder.iterdir()})
    verify(folder)
    print(name, status, report["cost_usd"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", choices=MODELS, nargs="+")
    parser.add_argument("--env-file", type=Path)
    args = parser.parse_args()
    if args.run:
        if args.env_file:
            load_dotenv(args.env_file)
        for name in args.run:
            run(name)
    else:
        for name in MODELS:
            print(name, verify(RESULTS/name)["status"])
