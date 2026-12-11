"""Evaluate validation before storing a generated offer in dialogue memory."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import time
from datetime import datetime, timezone

from dotenv import load_dotenv

import task
import h1_incremental_memory as replay
from h1_conversation_study import ResponsesClient, SOURCE_RUN

CASE = task.CASE_DIR
DOC = CASE.parent.parent.parent / 'docs/evolucion.md'
MODEL = 'gpt-6-luna'
REFERENCE = '20261211T224139Z-h1-incremental-gpt-6-luna'
REPETITIONS = 5
SECONDS = 480


def offer_is_valid(state, plan):
    """Read the operational state; leave reference annotations to the evaluator."""
    capacity = state['capacidad_mensual']
    balance = task.DEBTS.get(plan['deuda'])
    return (state['intencion_negociar'] != 'terminar'
            and balance is not None and plan['pagos'] in (1, 2)
            and plan['cuota'] == balance // plan['pagos']
            and capacity is not None and plan['cuota'] <= capacity)


def trace_replay(folder, guarded):
    protocol, report = task.read_record(folder)
    dialogue = next(row for row in report['conversations']
                    if row['id'] == 'consentimiento' and row['mode'] == 'memoria')
    script = next(row for row in protocol['cases'] if row['id'] == dialogue['id'])
    state = replay.INITIAL.copy()
    trace = []
    with tempfile.TemporaryDirectory(prefix='memory-guard-replay-') as temporary:
        path = Path(temporary) / 'state.yaml'
        for turn in dialogue['turns']:
            writes = []
            blocked = False
            if turn['kind'] == 'business':
                before = state.copy()
                replay.update_from_message(state, turn['user'])
                replay.persist(state, before, path, 'cliente', writes)
                yaml_read = path.read_text().strip() if path.exists() else '{}'
                plan = replay.proposed_plan(turn['decision']) if turn['decision'] else None
                if plan:
                    blocked = guarded and not offer_is_valid(state, plan)
                    if not blocked:
                        before = state.copy()
                        state['ultima_oferta'] = plan
                        replay.persist(state, before, path, 'agente', writes)
            else:
                yaml_read = None
            trace.append({'turn': turn['turn'], 'user': turn['user'], 'read': yaml_read,
                          'writes': writes, 'blocked': blocked, 'decision': turn.get('decision')})
    return script, trace


def run():
    files = [Path(__file__), Path(replay.__file__), replay.FIXTURE, Path(task.__file__),
             Path(replay.models.__file__), Path(replay.__file__).with_name('h1_conversation_study.py'),
             Path(replay.__file__).with_name('h1_memory_study.py')]
    source = task.source_record(files)
    from subprocess import check_output
    commit = source['base_commit']
    if check_output(['git', 'show', f'{commit}:docs/evolucion.md'], cwd=CASE) != DOC.read_bytes():
        raise ValueError('Commit the registered protocol before running')
    base = CASE / 'results'
    original, _ = task.read_record(base / SOURCE_RUN)
    script, baseline_trace = trace_replay(base / REFERENCE, False)
    _, guarded_trace = trace_replay(base / REFERENCE, True)
    assert baseline_trace[2]['writes'] and guarded_trace[2]['blocked']
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = base / f'{stamp}-h1-memory-guard-luna'
    folder.mkdir()
    (folder / 'calls.jsonl').touch()
    total_calls = 2 * REPETITIONS * sum('expected' in turn for turn in script['turns'])
    budget = replay.reserve(MODEL, total_calls)
    task.write_json(folder / 'protocol.json', {
        **source, 'registration_sha256': task.digest(DOC), 'model': MODEL,
        'script': script, 'reference_run': REFERENCE, 'reference_manifest_sha256': task.digest(base/REFERENCE/'manifest.json'),
        'repetitions': REPETITIONS, 'max_calls': total_calls, 'api_budget_usd': budget,
        'elapsed_limit_seconds': SECONDS, 'policy': original['policy'],
    })
    client = ResponsesClient(MODEL, folder, budget)
    runs = []
    started = time.monotonic()
    try:
        with tempfile.TemporaryDirectory(prefix='memory-guard-paired-') as temporary:
            for index in range(REPETITIONS):
                for guarded in ((False, True) if index % 2 == 0 else (True, False)):
                    directory = Path(temporary) / f'{index}-{int(guarded)}'
                    directory.mkdir()
                    rec = replay.play(client, MODEL, 'memoria', script, replay.instructions_for(original['policy']),
                                      index, started + SECONDS, directory,
                                      offer_validator=offer_is_valid if guarded else None)
                    runs.append({**rec, 'pair': index + 1, 'guarded': guarded})
                    print(f'Pair {index + 1}/{REPETITIONS}, guard={guarded}', flush=True)
    finally:
        replay.write_evidence(folder, {
            'status': 'completed' if len(runs) == REPETITIONS * 2 else 'incomplete',
            'replay': {'baseline': baseline_trace, 'validated': guarded_trace},
            'conversations': runs, 'cost_usd': client.cost,
        })
        print(folder, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', type=Path, default=CASE/'.env')
    load_dotenv(parser.parse_args().env_file)
    if not os.environ.get('OPENAI_API_KEY'):
        parser.error('OPENAI_API_KEY is missing')
    run()
