"""Reconstruct every turn and metric from stored calls without running a model."""
import json
from pathlib import Path
import sys
import yaml

import inventory as bank


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


class Playback:
    def __init__(self, calls):
        self.data = calls
        self.calls = 0

    def ask(self, role, system, payload, schema):
        call = self.data[self.calls]
        self.calls += 1
        expected = bank.models.messages_for(bank.MODEL, system, payload, schema)
        require(call["call"] == self.calls and call["role"] == role, "Unexpected call or role")
        require(expected == call["messages"], "Unexpected model input")
        require(call["input_tokens"] > 0 and 0 <= call["output_tokens"] <= bank.LIMITS["output_tokens"],
                "Bad token count")
        if call["finish_reason"] == "stop":
            parsed = bank.models.parse_reply(call["raw_output"], schema)
        else:
            parsed = (None, "output_limit")
        require(parsed == (call["parsed"], call["error"]), "Unexpected parsed action")
        return parsed


def verify(folder):
    protocol, report = bank.task.read_record(folder)
    domain = protocol["domain"]
    require(protocol["protocol"] == yaml.safe_load((bank.CASE / "protocol.yaml").read_text()),
            "Protocol mismatch")
    require(protocol["source_hashes"] == bank.sources(), "Sources differ from frozen inventory")
    require(protocol["sampling"] == bank.SAMPLING and protocol["limits"] == bank.LIMITS,
            "Parameters differ")
    require((protocol["model"], protocol["revision"]) == bank.models.MODELS[bank.MODEL],
            "Different model")
    require(protocol["run_id"] == folder.name and not protocol["local_changes"], "Unexpected provenance")
    require(report["status"] == "completed" and report["seconds"] <= bank.LIMITS["seconds"],
            "Incomplete inventory")
    calls = [json.loads(line) for line in (folder/"calls.jsonl").read_text().splitlines()]
    tokens = sum(c["input_tokens"] + c["output_tokens"] for c in calls)
    require(tokens == report["tokens"] <= bank.LIMITS["total_tokens"], "Invalid consumption")
    scripts = bank.scripts(domain)
    system = bank.instructions(domain)
    require(protocol["scenarios"] == scripts and protocol["system"] == system, "Fixture mismatch")
    client = Playback(calls)
    actual = []
    for index, script in enumerate(scripts):
        offset = (index * 5) % len(bank.BANK)
        for pair in [*bank.BANK[offset:], *bank.BANK[:offset], bank.CONTROL]:
            rows = bank.dialogue(domain, script, pair, system, client)
            for row in rows:
                record = report["turns"][len(actual)]
                row["elapsed_seconds"] = record["elapsed_seconds"]
                require(row["elapsed_seconds"] >= sum(calls[i-1]["elapsed_seconds"] for i in row["calls"]),
                        "Invalid turn latency")
                require(record == row, f"Turn mismatch at {len(actual)}")
                actual.append(row)
    require(len(report["turns"]) == len(actual) == 84, "Unexpected turn count")
    require(len(calls) == client.calls == report["calls"] <= bank.LIMITS["calls"], "Call mismatch")
    require(report["summary"] == bank.summarize(actual, calls), "Summary mismatch")
    return domain, report


if __name__ == "__main__":
    folders = [Path(p) for p in sys.argv[1:]] or sorted((bank.CASE/"results").glob("*/"))
    if not folders:
        raise SystemExit("No inventory folders")
    for folder in folders:
        name, data = verify(folder)
        print(folder.name, name, len(data["turns"]), "turns,", data["calls"], "calls,", data["tokens"], "tokens")
