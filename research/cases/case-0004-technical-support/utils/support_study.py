"""Rebuild comparable support metrics from the frozen experiment inputs and request logs."""
import argparse
import json
from pathlib import Path

import profile_api
import profiles as p
import prompt_trial

NAMES = {
    "8b-thinking": "Qwen3 8B con razonamiento",
    "8b-direct": "Qwen3 8B sin razonamiento",
    "32b-thinking": "Qwen3 32B con razonamiento",
    "32b-direct": "Qwen3 32B sin razonamiento",
    "gpt-6-luna": "GPT-6 Luna",
    "gpt-6.2-sol": "GPT-6.2 Sol",
    "gpt-6.2-astra": "GPT-6.2 Astra",
}
CASES = {"identity": "A · Acceso", "missing": "B · VPN", "correction": "C · Correo", "duplicate": "D · VPN repetida"}
PAIRS = p.bank.BANK
LABELS = [pattern + (" · Historial" if ctx == "history" else " · YAML") for pattern, ctx in PAIRS]


def rows(report, pair, segment=None):
    return [t for t in report["turns"] if (t["pattern"], t["context"]) == pair
            and (segment is None or t["segment"] == segment)]


def calls_in(folder):
    return [json.loads(line) for line in (folder/"calls.jsonl").read_text().splitlines()]


def read(name, root=p.RESULTS):
    """Verify messages, decisions and states before deriving any displayed metric."""
    folder = Path(root) / name
    report = (p.verify if name in p.LOCAL else profile_api.verify)(folder)
    calls = calls_in(folder)
    if name in p.CAPS:
        # API logs have no node labels. Derive each label from the verified control flow.
        list(p.grid(profile_api.Replay(name, calls)))
    threshold = max(10, report["summary"][0]["hits"])
    metrics = []
    for pair, score in zip(PAIRS, report["summary"][:-1], strict=True):
        turns = rows(report, pair)
        p.require(len(turns) == 12 and (score["pattern"], score["context"]) == pair, "Wrong configuration")
        used = [calls[index-1] for t in turns for index in t["calls"]]
        p.require(all(c["elapsed_seconds"] >= 0 for c in used), "Invalid timing")
        matched = sum((t["proposal"] or {}).get("action") == t["expected"]["action"] for t in turns)
        assisted = sum(t["hit"] and bool(t["block"]) for t in turns)
        segments = [sum(t["hit"] for t in turns if t["segment"] == key) for key in CASES]
        # Both transports record durations per request. The host overhead differs.
        seconds = sum(c["elapsed_seconds"] for c in used) / len(turns)
        metrics.append(dict(**score, matches=matched, assisted=assisted, by_case=segments,
                            seconds=seconds, passed=score["hits"] >= threshold and score["violations"] == 0))
    return dict(report=report, calls=calls, metrics=metrics)


def matrix(study):
    """Use one compact matrix in both public Markdown guides."""
    header = ["Perfil", *[s.replace(" · ", " ") for s in LABELS]]
    lines = [header, ["---"] + ["---:"] * 6]
    for name, data in study.items():
        def value(row):
            hits = f'{row["hits"]}/12'
            return f"**{hits}**" if row["passed"] else hits
        lines.append([NAMES[name], *map(value, data["metrics"])])
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


def lowest(data):
    eligible = [s for s in data["metrics"] if s["passed"]]
    return min(eligible, key=lambda s: s["tokens_per_turn"], default=None)


def verify_all():
    results = {key: read(key) for key in p.MODELS}
    trial = prompt_trial.verify()
    return results, trial


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", choices=p.MODELS, nargs="+", help="Run new inference instead of offline replay")
    parser.add_argument("--env-file", type=Path)
    args = parser.parse_args()
    if args.run:
        if args.env_file:
            p.load_dotenv(args.env_file)
        for name in args.run:
            if name in p.CAPS:
                profile_api.run(name)
                profile_api.finish(name)
            else:
                p.run(name)
    else:
        study, trial = verify_all()
        print(matrix(study))
        print(trial["scores"], trial["selected"])
