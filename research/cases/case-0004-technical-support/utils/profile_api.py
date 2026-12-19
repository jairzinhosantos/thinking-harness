"""Summarize a complete Responses log using the same frozen grid, without another API call."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time

from dotenv import load_dotenv
import profiles as p

ROOT = p.bank.ROOT
task = p.bank.task
FILE = Path(__file__).resolve()


class Replay(p.Replay):
    """Recover the node of each API request from its verified messages and route."""
    def ask(self, role, instructions, payload, schema):
        result = super().ask(role, instructions, payload, schema)
        self.data[self.calls-1]["role"] = role
        return result


def reconstruct(folder):
    protocol = json.loads((folder/"protocol.json").read_text())
    name = protocol["profile"]
    p.require(folder.name == name and name in p.CAPS, "Wrong API profile")
    p.require(protocol["settings"] == p.profile_settings(name) and protocol["limits"] == p.LIMITS
              and protocol["source_hashes"] == p.sources()
              and protocol["design"] == json.loads(json.dumps(p.DESIGN)), "Protocol mismatch")
    calls = [json.loads(x) for x in (folder/"calls.jsonl").read_text().splitlines()]
    client = Replay(name, calls)
    turns = list(p.grid(client))
    p.require(len(turns) == 84 and client.calls == len(calls) <= p.LIMITS["calls"], "Incomplete grid")
    for turn in turns:
        turn["elapsed_seconds"] = sum(calls[n-1]["elapsed_seconds"] for n in turn["calls"])
    seconds = sum(r["elapsed_seconds"] for r in turns)
    cost = sum(c["estimated_cost_usd"] for c in calls)
    tokens = sum(c["input_tokens"] + c["output_tokens"] for c in calls)
    p.require(cost <= p.CAPS[name] and tokens <= p.LIMITS["total_tokens"]
              and seconds <= p.LIMITS["seconds"], "Budget mismatch")
    return dict(status="completed", timing="sum_of_call_seconds", calls=len(calls), tokens=tokens,
                seconds=seconds, cost_usd=cost, summary=p.bank.summarize(turns, calls), turns=turns,
                reconstruction_sha256=task.digest(FILE))


def verify(folder):
    protocol, report = task.read_record(folder)
    p.require(report == reconstruct(folder), "Inconsistent API report")
    return report


def run(name):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()
    p.require(os.environ.get("OPENAI_API_KEY"), "Missing API key")
    p.require(not git("status","--porcelain","--",*p.sources(),str(FILE.relative_to(ROOT))), "Commit sources")
    folder = p.CASE/"runs/profiles"/name
    folder.mkdir(parents=True, exist_ok=False)
    protocol = dict(profile=name, settings=p.profile_settings(name), design=p.DESIGN, limits=p.LIMITS,
                    started=datetime.now(timezone.utc).isoformat(), base_commit=git("rev-parse","HEAD"),
                    source_hashes=p.sources(), reconstruction_sha256=task.digest(FILE))
    task.write_json(folder/"protocol.json",protocol)
    client = p.Transport(name, folder, time.monotonic())
    for i, _ in enumerate(p.grid(client), 1):
        if i % 21 == 0:
            print(name, i//21, "of 4", client.calls, "calls", client.client.tokens, "tokens", flush=True)


def finish(name):
    folder = p.CASE/"runs/profiles"/name
    p.require(not (folder/"report.json").exists(), "Already summarized")
    report = reconstruct(folder)
    task.write_json(folder/"report.json", report)
    task.write_json(folder/"manifest.json", {f.name:task.digest(f) for f in folder.iterdir()})
    print(name, verify(folder)["cost_usd"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", choices=list(p.CAPS), nargs="+")
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    if args.env_file:
        load_dotenv(args.env_file)
    for name in args.names:
        if args.run:
            run(name)
        finish(name)
