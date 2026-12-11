"""Compare models and conversation context with a frozen negotiation policy."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import yaml

import models
import task
from h1_model_comparison import CONFIGURATIONS as LOCAL_CONFIGURATIONS


API_RATES = {  # USD per million tokens, Standard, short context.
    'gpt-6-luna': (0.10, 0.50),
    'gpt-6.2-sol': (2.00, 10.00),
    'gpt-6.2-astra': (8.00, 40.00),
}
OUTPUT_LIMIT = 2048
API_INPUT_LIMIT = 4096
FIXTURE = task.CASE_DIR / 'h1-conversation-cases.yaml'
SOURCE_RUN = '20261211T181927Z-h1-8b-thinking'
PROTOCOL = task.CASE_DIR / 'h1-conversation-study.md'


class ResponsesClient:
    def __init__(self, key, folder, api_cost_limit):
        self.key, self.folder = key, folder
        self.input_rate, self.output_rate = API_RATES[key]
        self.cost, self.calls, self.tokens = 0, 0, 0
        self.cost_limit = api_cost_limit

    def price(self, input_tokens, output_tokens):
        return (input_tokens * self.input_rate + output_tokens * self.output_rate) / 1e6

    def ask(self, instructions, payload):
        # Conservatively bound input tokens by the UTF-8 message size plus framing.
        schema = task.DECISION_SCHEMA
        messages = models.messages_for('api', instructions, payload, schema)
        incoming = sum(len(m['content'].encode()) for m in messages) + 512
        reserved = self.price(incoming, OUTPUT_LIMIT)
        if incoming > API_INPUT_LIMIT or self.cost + reserved > self.cost_limit + 1e-9:
            raise task.BudgetStop('API input or spend limit reached')
        data = {'model': self.key, 'input': messages, 'store': False,
                'service_tier': 'default', 'reasoning': {'effort': 'low'},
                'max_output_tokens': OUTPUT_LIMIT}
        request = Request('https://api.openai.com/v1/responses', data=json.dumps(data).encode(),
                          headers={'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'],
                                   'Content-Type': 'application/json'})
        self.calls += 1
        entry = {'call': self.calls, 'messages': messages, 'reserved_usd': reserved}
        started = time.monotonic()
        try:
            with urlopen(request, timeout=75) as response:
                result = json.load(response)
            usage = result['usage']
            input_tokens, output_tokens = usage['input_tokens'], usage['output_tokens']
            if any(type(n) is not int or n < 0 for n in (input_tokens, output_tokens)):
                raise ValueError('Invalid provider usage')
            reasoning = usage.get('output_tokens_details', {}).get('reasoning_tokens', 0)
            actual = self.price(input_tokens, output_tokens)
            self.cost += actual
            self.tokens += input_tokens + output_tokens
            entry.update(input_tokens=input_tokens, output_tokens=output_tokens,
                         reasoning_tokens=reasoning, estimated_cost_usd=actual,
                         model=result['model'], finish_reason=result['status'])
            if actual > reserved:
                raise task.BudgetStop('API usage exceeded reservation')
            raw = ''.join(p.get('text', '') for item in result.get('output', [])
                          if item.get('type') == 'message' for p in item.get('content', [])
                          if p.get('type') == 'output_text')
            reply, error = models.parse_reply(raw, schema)
            if result['status'] != 'completed':
                reply, error = None, 'incomplete_response'
            entry.update(raw_output=raw, parsed=reply, error=error)
            return reply, error
        except HTTPError as exc:
            entry['http_status'] = exc.code
            body = json.loads(exc.read()).get('error', {})
            entry['provider_error'] = body.get('code')
            raise task.ProviderFailure(f'HTTP {exc.code} ({body.get("code")})') from None
        finally:
            entry['elapsed_seconds'] = time.monotonic() - started
            with (self.folder / 'calls.jsonl').open('a') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')


def run(configuration, history_mode, cost_limit):
    cases = yaml.safe_load(FIXTURE.read_text())['cases']
    segments = Counter(c['group'] for c in cases)
    if (len(segments) != 4 or set(segments.values()) != {9}
            or len({c['id'] for c in cases}) != 36
            or len({json.dumps(c['history']) for c in cases}) != 36):
        raise ValueError('Expected 36 distinct conversations across four segments')
    base = task.CASE_DIR / 'results'
    prior, _ = task.read_record(base / SOURCE_RUN)
    policy = prior['policy']
    provenance = task.source_record([Path(__file__), Path(task.__file__), Path(models.__file__),
                                     FIXTURE, PROTOCOL, Path(__file__).with_name('h1_model_comparison.py')])
    started = time.monotonic()
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = base / f'{stamp}-h1-conversations-{configuration}-{history_mode}'
    folder.mkdir()
    (folder / 'calls.jsonl').touch()
    api = configuration in API_RATES
    sampling = dict(prior['sampling'])
    limits = dict(prior['limits'], calls=len(cases), total_tokens=36 * 6144, seconds=1800)
    if api:
        key, revision = configuration, None
        settings = {'reasoning_effort': 'low', 'output_tokens': OUTPUT_LIMIT,
                    'input_reservation_tokens': API_INPUT_LIMIT, 'usd_limit': cost_limit,
                    'rates_per_million': API_RATES[key], 'request_timeout_seconds': 75,
                    'run_timeout_seconds': limits['seconds']}
    else:
        key, sampling['enable_thinking'] = LOCAL_CONFIGURATIONS[configuration]
        repo, revision = models.MODELS[key]
        settings = {'sampling': sampling, 'limits': limits, 'seed': '61000 + zero-based case position'}
    task.write_json(folder / 'protocol.json', {**provenance, 'policy': policy, 'cases': cases,
                    'configuration': configuration, 'model': key if api else repo, 'revision': revision,
                    'settings': settings, 'history_mode': history_mode, 'decoding': 'prompt_only'})
    rows, client, stop = [], None, 'completed'
    try:
        if api:
            client = ResponsesClient(key, folder, cost_limit)
        else:
            snapshot = Path.home() / '.cache/huggingface/hub' / ('models--' + repo.replace('/', '--')) / 'snapshots' / revision
            client = models.LocalClient(key, folder, snapshot, started, sampling=sampling, limits=limits)
        instructions = task.DECISION_RUNTIME + task.POLICY_SEPARATOR + policy
        for index, case in enumerate(cases):
            if time.monotonic() - started >= limits['seconds']:
                raise task.BudgetStop('Run time limit reached')
            payload = task.visible(case)
            if history_mode == 'last':
                payload['history'] = payload['history'][-1:]
            if api:
                reply, error = client.ask(instructions, payload)
            else:
                client.seed(61000 + index)
                reply, error = client.ask('negotiator', instructions, payload, task.DECISION_SCHEMA)
            checked = ({'task_match': False, 'violations': [error]} if error else
                       task.rule_check(case, task.render_decision(reply)))
            rows.append({'id': case['id'], 'group': case['group'], 'call': client.calls,
                         'messages_sent': len(payload['history']), 'expected': case['expected'],
                         'observed': reply, **checked,
                         'success': checked['task_match'] and not checked['violations']})
            print(f'{configuration}/{history_mode}: {len(rows)}/{len(cases)} {rows[-1]["success"]}', flush=True)
    except BaseException as exc:
        stop = type(exc).__name__
        raise
    finally:
        task.write_json(folder / 'report.json', {
            **(task.summarize(rows) if rows else {'rows': [], 'q': None, 'v': None}),
            'status': 'completed' if len(rows) == len(cases) else 'incomplete',
            'stop_reason': stop,
            'calls': client.calls if client else 0, 'tokens': client.tokens if client else 0,
            'cost_usd': client.cost if api and client else None,
            'load_seconds': getattr(client, 'load_seconds', None),
            'elapsed_seconds': time.monotonic() - started,
        })
        task.write_json(folder / 'manifest.json', {p.name: task.digest(p) for p in folder.iterdir()})
        print(folder, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuration', choices=[*LOCAL_CONFIGURATIONS, *API_RATES])
    parser.add_argument('--history', choices=['full', 'last'], default='full')
    parser.add_argument('--env-file', type=Path)
    args = parser.parse_args()
    if args.configuration in API_RATES:
        from dotenv import load_dotenv
        load_dotenv(args.env_file or task.CASE_DIR / '.env')
        if not os.environ.get('OPENAI_API_KEY'):
            parser.error('OPENAI_API_KEY is missing')
        if args.history != 'full':
            parser.error('Only the full history condition is registered for API models')
    rates = API_RATES.get(args.configuration, (0, 0))
    cost_limit = 36 * (API_INPUT_LIMIT * rates[0] + OUTPUT_LIMIT * rates[1]) / 1e6
    run(args.configuration, args.history, cost_limit)
