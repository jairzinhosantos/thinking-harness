"""Measure P2's conditional review with Luna's frozen support prompt and YAML.

Default: verify the new run and replay the paired control from prompt-trial.
Only --run sends synthetic turns to the API. No search or external ticket writes.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import time

from dotenv import load_dotenv
import prompt_trial as trial

p, task, require = trial.p, trial.task, trial.require
SAVE = p.CASE / "catalog/review-ablation"
LIMITS = dict(calls=15, seconds=240, cost_usd=.03, output=p.OUTPUT_LIMIT, repeats=1)


def protocol():
    candidate = trial.verify()["candidate"]
    require((candidate["pattern"], candidate["context"]) == ("P2", "yaml"), "Unexpected policy")
    extra = (Path(__file__).resolve(), Path(trial.__file__), trial.SAVE/"manifest.json")
    return dict(profile=trial.NAME, instructions=candidate["instructions"], context="yaml",
                review=p.bank.REVIEW, validation=trial.validation(), limits=LIMITS,
                design="share_solver_within_turn_only_if_exact_request_matches",
                effort="low", rates_per_million=list(p.RATES[trial.NAME]),
                hashes={**p.sources(), **{str(f.relative_to(p.bank.ROOT)): task.digest(f) for f in extra}})


def log(folder):
    return [json.loads(line) for line in (folder/"calls.jsonl").read_text().splitlines()]


class Paired:
    """One first response per identical request and turn, two independent catalogs."""

    def __init__(self, transport, policy):
        self.client = trial.Client(transport)
        self.client.instructions = policy
        self.shared = {}
        self.indices = []

    @property
    def calls(self):
        return len(self.indices)

    def ask(self, role, instructions, payload, schema):
        require(role in ("solver", "reviewer"), "Unexpected step")
        if role == "solver":
            self.turn += 1
            key = (self.turn, instructions, json.dumps(payload, ensure_ascii=False), json.dumps(schema))
            if self.pattern == "P1" and key in self.shared:
                index, reply = self.shared[key]
                self.indices.append(index)
                return reply
        require(self.client.calls < LIMITS["calls"] and
                time.monotonic() - self.client.started < LIMITS["seconds"], "Stop limit reached")
        reply = self.client.ask(role, instructions, payload, schema)
        self.indices.append(self.client.calls)
        if role == "solver":
            self.shared[key] = (self.client.calls, reply)
        return reply

    def scene(self, script, pattern):
        self.pattern, self.turn = pattern, 0
        rows = trial.catalog.dialogue(script, (pattern, "yaml"), self)
        for row in rows:
            row["calls"] = [self.indices[i-1] for i in row["calls"]]
            del row["elapsed_seconds"]
        return rows


def compare(spec, transport):
    client = Paired(transport, spec["instructions"])
    rows = {"P1": [], "P2": []}
    for script in spec["validation"]:
        client.shared.clear()
        for pattern in ("P2", "P1"):
            rows[pattern].extend(client.scene(script, pattern))
    return rows


def analyze(rows, calls):
    scores = {}
    for pattern, turns in rows.items():
        used = [calls[i-1] for r in turns for i in r["calls"]]
        scores[pattern] = dict(**trial.summary(turns, calls),
                               input_tokens=sum(c["input_tokens"] for c in used),
                               output_tokens=sum(c["output_tokens"] for c in used))
    pairs = list(zip(rows["P1"], rows["P2"], strict=True))
    require(len(pairs) == 12, "Incomplete comparison")
    reviews = []
    for direct, reviewed in pairs:
        require(all(direct[k] == reviewed[k] for k in ("segment", "turn", "user", "expected", "yaml_input")),
                "Different turn or memory")
        require(len(direct["calls"]) == 1 and len(reviewed["calls"]) == 1 + int(reviewed["correction"]),
                "Unexpected review schedule")
        if reviewed["correction"]:
            require(direct["calls"][0] == reviewed["calls"][0], "Unmatched review opportunity")
            review = calls[reviewed["calls"][1]-1]
            reviews.append(dict(segment=direct["segment"], turn=direct["turn"],
                                first=direct["proposal"], reviewed=reviewed["proposal"],
                                before_hit=direct["hit"], after_hit=reviewed["hit"],
                                tokens=review["input_tokens"] + review["output_tokens"],
                                seconds=review["elapsed_seconds"]))
    return dict(scores=scores, reviews=reviews,
                shared_first_calls=sum(a["calls"][0] == b["calls"][0] for a, b in pairs),
                gains=sum(not a["hit"] and b["hit"] for a, b in pairs),
                losses=sum(a["hit"] and not b["hit"] for a, b in pairs),
                turns=rows)


def previous():
    """Replay only the original candidate's requests, using local 1-based indices."""
    original = trial.verify()
    numbers = [n for r in original["trials"]["candidate"] for n in r["calls"]]
    saved = log(trial.SAVE)
    calls = [dict(saved[n-1], call=i) for i, n in enumerate(numbers, 1)]
    rows = compare(protocol(), p.Replay(trial.NAME, calls))
    report = analyze(rows, calls)
    score = report["scores"]["P2"]
    require(all(score[k] == v for k, v in original["scores"]["candidate"].items()), "Original score changed")
    return dict(**report, source_calls=numbers)


def reconstruct(spec, folder):
    calls = log(folder)
    require(0 < len(calls) <= LIMITS["calls"] and all(c["elapsed_seconds"] >= 0 for c in calls),
            "Invalid call log")
    transport = p.Replay(trial.NAME, calls)
    rows = compare(spec, transport)
    cost = sum(c["estimated_cost_usd"] for c in calls)
    seconds = sum(c["elapsed_seconds"] for c in calls)
    require(transport.calls == len(calls) and cost <= LIMITS["cost_usd"] and seconds <= LIMITS["seconds"],
            "Inconsistent request count or budget")
    return dict(**analyze(rows, calls), api_calls=len(calls), cost_usd=cost, api_seconds=seconds)


def verify(folder=SAVE):
    meta, report = task.read_record(folder)
    spec = protocol()
    require(meta["design"] == spec and report == reconstruct(spec, folder), "Changed protocol or report")
    return report


def run():
    spec = protocol()
    require(os.environ.get("OPENAI_API_KEY"), "Missing API key")

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=p.bank.ROOT, text=True).strip()

    require(not git("status", "--porcelain", "--", *spec["hashes"]), "Commit sources before inference")
    folder = p.CASE/"runs/review-ablation"
    folder.mkdir(parents=True, exist_ok=False)
    task.write_json(folder/"protocol.json", dict(design=spec, base_commit=git("rev-parse", "HEAD"),
                                               started=datetime.now(timezone.utc).isoformat()))
    compare(spec, p.ResponsesClient(trial.NAME, folder, LIMITS["cost_usd"]))
    task.write_json(folder/"report.json", reconstruct(spec, folder))
    task.write_json(folder/"manifest.json", {f.name: task.digest(f) for f in folder.iterdir()})
    return verify(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--run", action="store_true")
    mode.add_argument("--previous", action="store_true")
    parser.add_argument("--env-file", type=Path)
    args = parser.parse_args()
    if args.run and args.env_file:
        load_dotenv(args.env_file)
    result = run() if args.run else previous() if args.previous else verify()
    print(json.dumps({k:v for k,v in result.items() if k != "turns"}, ensure_ascii=False, indent=2))
