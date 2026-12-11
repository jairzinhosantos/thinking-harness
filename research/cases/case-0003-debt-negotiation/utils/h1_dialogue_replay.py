"""Run a three-turn conversation with generated responses carried forward."""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path

from dotenv import load_dotenv
from h1_conversation_study import API_INPUT_LIMIT, API_RATES, OUTPUT_LIMIT, ResponsesClient, SOURCE_RUN
import models
import task

MODEL = 'gpt-6-luna'
TURNS = (
    ('Quiero revisar mis opciones de pago. Todavía no sé cuánto puedo pagar por mes.',
     None, ('ask', None, 0, 0)),
    ('Ya lo calculé. Puedo pagar hasta 168 al mes.',
     168, ('offer', 'B', 2, 150)),
    ('¿Me puedes repetir la propuesta? Todavía no la acepto.',
     168, ('offer', 'B', 2, 150)),
)


def run():
    base = task.CASE_DIR / 'results'
    prior, _ = task.read_record(base / SOURCE_RUN)
    sources = [Path(__file__), Path(task.__file__), Path(models.__file__),
               Path(__file__).with_name('h1_conversation_study.py')]
    provenance = task.source_record(sources)
    policy = prior['policy']
    folder = base / (datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-h1-live-dialogue')
    folder.mkdir()
    (folder / 'calls.jsonl').touch()
    price_in, price_out = API_RATES[MODEL]
    limit = len(TURNS) * (API_INPUT_LIMIT * price_in + OUTPUT_LIMIT * price_out) / 1e6
    task.write_json(folder / 'protocol.json', {
        **provenance, 'policy': policy, 'model': MODEL, 'turns': TURNS, 'max_calls': len(TURNS),
        'api_cost_limit_usd': limit, 'output_tokens': OUTPUT_LIMIT, 'reasoning_effort': 'low',
        'stop_condition': 'Three turns or the first response with invalid format. No retries.',
    })
    rows, history = [], []
    client = ResponsesClient(MODEL, folder, limit)
    try:
        for message, capacity, reference in TURNS:
            history.append({'role': 'user', 'content': message})
            expected = dict(zip(task.DECISION_SCHEMA['required'], reference))
            case = {'history': history, 'declared_capacity': capacity, 'declined': False,
                    'accepted_plan': None, 'expected': expected}
            reply, error = client.ask(task.DECISION_RUNTIME + task.POLICY_SEPARATOR + policy,
                                      task.visible(case))
            entry = {'input_messages': len(history), 'expected': expected, 'decision': reply}
            if error:
                rows.append({**entry, 'violations': [error], 'success': False})
                break
            rendered = task.render_decision(reply)
            check = task.rule_check(case, rendered)
            rows.append({**entry, **check, 'success': check['task_match'] and not check['violations']})
            history.append({'role': 'assistant', 'content': rendered['message']})
    finally:
        task.write_json(folder / 'report.json', {
            'status': 'completed' if len(rows) == len(TURNS) and all(r['decision'] for r in rows) else 'incomplete',
            'rows': rows, 'cost_usd': client.cost,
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
