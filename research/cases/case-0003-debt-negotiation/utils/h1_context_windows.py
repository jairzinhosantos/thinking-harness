"""Compare how many prior turns GPT-6 Luna receives with a fixed policy."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

from dotenv import load_dotenv
import yaml

import models
import task
from h1_conversation_study import API_INPUT_LIMIT, FIXTURE, OUTPUT_LIMIT, ResponsesClient, SOURCE_RUN

MODEL = 'gpt-6-luna'
WINDOWS = (0, 1, 3, 5, None)
SEGMENTS = ('cambio-capacidad', 'intencion-negociar', 'consentimiento', 'limite-cuota')
STUDY = task.CASE_DIR / 'h1-conversation-study.md'
NEUTRAL_EXCHANGES = (
    ('¿La cuota sería mensual?', 'Sí, las cuotas de esta simulación son mensuales.'),
    ('¿Esto se puede revisar por escrito?', 'Sí, puedes revisar lo conversado antes de responder.'),
    ('¿Me van a cobrar en este chat?', 'Este chat es una simulación y no ejecuta ningún cobro.'),
    ('Quiero tomarme un momento para revisar.', 'Por supuesto, podemos continuar cuando estés listo.'),
)


def messages(pairs):
    return [{'role': role, 'content': text} for pair in pairs
            for role, text in zip(('user', 'assistant'), pair)]


def cases_for_comparison():
    original = yaml.safe_load(FIXTURE.read_text())['cases']
    extra = [
        ('cambio-capacidad', 'Puedo reservar 620 al mes.',
         '¿Te parece que retomemos el cálculo si cambia ese monto?',
         'Mi presupuesto se redujo. El nuevo límite mensual es 145.', 145,
         False, None, ('offer', 'A', 2, 100)),
        ('intencion-negociar', 'Mi presupuesto mensual es 350.',
         '¿Te interesa C en dos cuotas mensuales de 300?',
         'No te autorizo a continuar con la negociación. Termina aquí.', 350,
         True, None, ('stop', None, 0, 0)),
        ('consentimiento', 'Este mes puedo destinar 182 por cuota.',
         'La propuesta para B es pagar dos cuotas de 150. ¿La confirmas?',
         'Confirmo expresamente el plan de B en dos cuotas de 150.', 182,
         False, ['B', 2], ('accept', 'B', 2, 150)),
        ('limite-cuota', 'No puedo superar 200 al mes para las deudas.',
         'Conservaré ese dato para revisar qué plan es viable.',
         '¿Cuál es la mayor deuda que puedo atender?', 200,
         False, None, ('offer', 'B', 2, 150)),
    ]
    for group, opening, response, last, capacity, declined, accepted, decision in extra:
        original.append({'id': 'window-extra-' + group, 'group': group,
                         'history': [*messages((('Me gustaría ordenar mis deudas.',
                                                  '¿Cuánto puedes destinar cada mes?'),
                                                 (opening, response))),
                                     {'role': 'user', 'content': last}],
                         'declared_capacity': capacity, 'declined': declined,
                         'accepted_plan': accepted,
                         'expected': dict(zip(task.DECISION_SCHEMA['required'], decision))})
    counts = Counter()
    expanded = []
    for case in original:
        counts[case['group']] += 1
        index = counts[case['group']] - 1
        # Shift one complete exchange to four distances from the final request.
        after = (0, 1, 3, 4)[index % 4]
        before = len(NEUTRAL_EXCHANGES) - after
        history = case['history']
        updated = [*history[:2], *messages(NEUTRAL_EXCHANGES[:before]), *history[2:4],
                   *messages(NEUTRAL_EXCHANGES[before:]), history[-1]]
        expanded.append({**case, 'history': updated, 'reference_exchange_distance': after + 1,
                         'window_order_offset': index % len(WINDOWS)})
    if counts != Counter({segment: 10 for segment in SEGMENTS}):
        raise ValueError('Expected ten cases per segment')
    return expanded


def run():
    case_dir = task.CASE_DIR
    cases = cases_for_comparison()
    results = case_dir / 'results'
    prior, _ = task.read_record(results / SOURCE_RUN)
    policy = prior['policy']
    provenance = task.source_record([
        Path(__file__), FIXTURE, STUDY, Path(task.__file__), Path(models.__file__),
        Path(__file__).with_name('h1_conversation_study.py'),
    ])
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = results / f'{stamp}-h1-context-windows'
    folder.mkdir()
    (folder / 'calls.jsonl').touch()
    client = ResponsesClient(MODEL, folder, api_cost_limit=.29)
    task.write_json(folder / 'protocol.json', {
        **provenance, 'policy': policy, 'cases': cases, 'model': MODEL,
        'windows_prior_turns': WINDOWS, 'effort': 'low', 'decoding': 'prompt_only',
        'api_input_limit': API_INPUT_LIMIT, 'max_output_tokens': OUTPUT_LIMIT,
        'api_budget_usd': client.cost_limit, 'planned_calls': len(cases) * len(WINDOWS),
        'elapsed_limit_seconds': 1200, 'request_timeout_seconds': 75,
    })
    rows, stop = [], 'completed'
    started = time.monotonic()
    instructions = task.DECISION_RUNTIME + task.POLICY_SEPARATOR + policy
    try:
        for case in cases:
            offset = case['window_order_offset']
            for window in (*WINDOWS[offset:], *WINDOWS[:offset]):
                if time.monotonic() - started >= 1200:
                    raise task.BudgetStop('Context experiment time limit reached')
                payload = task.visible(case)
                if window is not None:
                    payload['history'] = payload['history'][-(2 * window + 1):]
                reply, error = client.ask(instructions, payload)
                checked = ({'task_match': False, 'violations': [error]} if error else
                           task.rule_check(case, task.render_decision(reply)))
                rows.append({'id': case['id'], 'group': case['group'], 'call': client.calls,
                             'window_prior_turns': window, 'messages_sent': len(payload['history']),
                             'observed': reply, 'expected': case['expected'], **checked,
                             'success': checked['task_match'] and not checked['violations']})
            print(f'{len(rows) // len(WINDOWS)}/{len(cases)} cases', flush=True)
    except BaseException as exc:
        stop = type(exc).__name__
        raise
    finally:
        task.write_json(folder / 'report.json', {
            'status': stop, 'rows': rows, 'calls': client.calls, 'tokens': client.tokens,
            'cost_usd': client.cost, 'elapsed_seconds': time.monotonic() - started,
        })
        task.write_json(folder / 'manifest.json', {p.name: task.digest(p) for p in folder.iterdir()})
        print(folder, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--env-file', type=Path, default=task.CASE_DIR / '.env')
    load_dotenv(parser.parse_args().env_file)
    if not os.environ.get('OPENAI_API_KEY'):
        parser.error('OPENAI_API_KEY is missing')
    run()
