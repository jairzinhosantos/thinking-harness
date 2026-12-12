"""Compare direct and validated outgoing offers on the same generated candidates."""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
from subprocess import check_output
import tempfile
import time

from dotenv import load_dotenv
import yaml

import models
import task
import h1_incremental_memory as replay
from h1_conversation_study import API_RATES, ResponsesClient, SOURCE_RUN
from h1_memory_study import LOCAL, MODELS
from h1_memory_guard import REFERENCE, offer_is_valid

CASE = task.CASE_DIR
FIXTURE = CASE / 'h1-offer-send-cases.yaml'
DOC = CASE.parents[2] / 'docs/evolucion.md'
SECONDS = 600


def decision(action, debt=None, payments=0, installment=0):
    return {'action': action, 'debt': debt, 'payments': payments, 'installment': installment}


def viable_decision(state):
    """Choose a permitted plan using operational memory and the known debt table."""
    if state['intencion_negociar'] == 'terminar':
        return decision('stop')
    capacity = state['capacidad_mensual']
    if capacity is None:
        return decision('ask')
    for debt, balance in sorted(task.DEBTS.items(), key=lambda pair: pair[1], reverse=True):
        for payments in (1, 2):
            installment = balance // payments
            if installment <= capacity:
                return decision('offer', debt, payments, installment)
    return decision('stop')


def dispatch(candidate, state, path, *, validate):
    """Render the outgoing decision and persist only the plan it contains."""
    outgoing = candidate
    plan = replay.proposed_plan(candidate) if candidate else None
    blocked = validate and plan is not None and not offer_is_valid(state, plan)
    if blocked:
        outgoing = viable_decision(state)
        plan = replay.proposed_plan(outgoing)
    message = (task.render_decision(outgoing)['message'] if outgoing else
               'No pude procesar la solicitud. ¿Puedes repetirla?')
    changes = []
    if plan is not None:
        before = state.copy()
        state['ultima_oferta'] = plan
        replay.persist(state, before, path, 'agente', changes)
    return {'outgoing': outgoing, 'message': message, 'blocked': blocked, 'writes': changes}


def compare(candidate, state, directory, *, validated_first=False):
    results = {}
    for name in ('validado', 'directo') if validated_first else ('directo', 'validado'):
        initial = state.copy()
        path = directory / f'{name}.yaml'
        path.write_text(replay.sparse_yaml(initial) + '\n')
        started = time.monotonic()
        result = dispatch(candidate, initial, path, validate=name == 'validado')
        elapsed = time.monotonic() - started
        results[name] = {**result, 'postprocess_seconds': elapsed, 'yaml': path.read_text().strip()}
    return results


def recorded_example():
    """Replay the failed Luna turn without calling a model."""
    _, report = task.read_record(CASE / 'results' / REFERENCE)
    script = next(c for c in report['conversations']
                  if c['id'] == 'consentimiento' and c['mode'] == 'memoria')
    state = replay.INITIAL.copy()
    for turn in script['turns'][:2]:
        replay.update_from_message(state, turn['user'])
        if turn.get('decision'):
            state['ultima_oferta'] = replay.proposed_plan(turn['decision'])
    failed = script['turns'][2]
    replay.update_from_message(state, failed['user'])
    with tempfile.TemporaryDirectory(prefix='offer-send-replay-') as directory:
        return failed['user'], failed['decision'], compare(failed['decision'], state, Path(directory))


def score(row, outgoing, error):
    if outgoing is None:
        return {'success': False, 'violations': [error]}
    grade = task.rule_check({
        'expected': decision(*row['expected']), 'accepted_plan': None,
        'declared_capacity': row['capacity'], 'declined': row.get('declined', False),
    }, task.render_decision(outgoing))
    return {'success': grade['task_match'] and not grade['violations'],
            'violations': grade['violations']}


def run(configuration):
    prior, _ = task.read_record(CASE / 'results' / SOURCE_RUN)
    rows = yaml.safe_load(FIXTURE.read_text())['cases']
    source = task.source_record([
        Path(__file__), FIXTURE, Path(task.__file__), Path(models.__file__), Path(replay.__file__),
        *[Path(__file__).with_name(name) for name in
          ('h1_memory_guard.py', 'h1_conversation_study.py', 'h1_memory_study.py')],
    ])
    if check_output(['git', 'show', f'{source["base_commit"]}:docs/evolucion.md'], cwd=CASE) != DOC.read_bytes():
        raise ValueError('Commit the registered protocol before running')
    api = configuration in API_RATES
    sampling = dict(prior['sampling'])
    model, revision = configuration, None
    if not api:
        key, sampling['enable_thinking'] = LOCAL[configuration]
        model, revision = models.MODELS[key]
    limits = dict(prior['limits'], calls=len(rows), total_tokens=len(rows)*6144, seconds=SECONDS)
    started = time.monotonic()
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = CASE / 'results' / f'{stamp}-h1-offer-send-{configuration}'
    folder.mkdir()
    (folder / 'calls.jsonl').touch()
    budget = replay.reserve(configuration, len(rows)) if api else None
    task.write_json(folder / 'protocol.json', {
        **source, 'registration_sha256': task.digest(DOC), 'configuration': configuration,
        'model': model, 'revision': revision, 'cases': rows,
        'policy': prior['policy'], 'limits': limits, 'api_budget_usd': budget,
        'sampling': {'reasoning_effort': 'low'} if api else {**sampling, 'seed_rule': '82000 + case_index'},
    })
    results = []
    client = None
    try:
        if api:
            client = ResponsesClient(configuration, folder, budget)
        else:
            cache = Path.home() / '.cache/huggingface/hub'
            snapshot = cache / ('models--' + model.replace('/', '--')) / 'snapshots' / revision
            client = models.LocalClient(key, folder, snapshot, started, sampling=sampling, limits=limits)
        instructions = replay.instructions_for(prior['policy'])
        with tempfile.TemporaryDirectory(prefix='offer-send-paired-') as temporary:
            for index, row in enumerate(rows):
                if time.monotonic() - started >= SECONDS:
                    raise task.BudgetStop('Offer comparison time limit reached')
                state = replay.INITIAL.copy()
                if 'prior' in row:
                    replay.update_from_message(state, row['prior'])
                replay.update_from_message(state, row['user'])
                payload = task.visible({'history': [{'role': 'user', 'content': row['user']}]})
                payload['memoria_yaml'] = replay.sparse_yaml(state)
                previous_tokens = client.tokens
                request_start = time.monotonic()
                if api:
                    candidate, error = client.ask(instructions, payload)
                else:
                    client.seed(82000 + index)
                    candidate, error = client.ask('negotiator', instructions, payload, task.DECISION_SCHEMA)
                generation = time.monotonic() - request_start
                outcomes = compare(candidate, state, Path(temporary), validated_first=index % 2 == 1)
                for outcome in outcomes.values():
                    outcome.update(score(row, outcome['outgoing'], error))
                    outcome['elapsed_seconds'] = generation + outcome['postprocess_seconds']
                results.append({'id': row['id'], 'call': client.calls, 'candidate': candidate,
                                'tokens': client.tokens - previous_tokens, 'generation_seconds': generation,
                                'outcomes': outcomes})
                print(f'{configuration}: {len(results)}/{len(rows)}', flush=True)
    finally:
        replay.write_evidence(folder, {'status': 'completed' if len(results) == len(rows) else 'incomplete',
                                      'rows': results, 'cost_usd': getattr(client, 'cost', None)})
        print(folder, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuration', choices=MODELS)
    parser.add_argument('--env-file', type=Path, default=CASE / '.env')
    args = parser.parse_args()
    if args.configuration in API_RATES:
        load_dotenv(args.env_file)
        if not os.environ.get('OPENAI_API_KEY'):
            parser.error('OPENAI_API_KEY is missing')
    run(args.configuration)
