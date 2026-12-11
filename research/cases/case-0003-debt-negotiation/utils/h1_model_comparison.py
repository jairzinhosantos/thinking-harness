"""Run one configuration of the frozen H1 comparison locally."""
import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import platform
from pathlib import Path
import time

import yaml

import models
import task


CONFIGURATIONS = {
    '8b-thinking': ('qwen3-8b', True),
    '8b-direct': ('qwen3-8b', False),
    '32b-thinking': ('qwen3-32b', True),
}


def run(configuration):
    case_dir = task.CASE_DIR
    fixture = case_dir / 'paired-seed-holdout.yaml'
    cases = yaml.safe_load(fixture.read_text())['cases']
    if len(cases) != 12 or len({case['id'] for case in cases}) != 12:
        raise ValueError('Expected 12 distinct held-out cases')
    results = case_dir / 'results'
    source_runs = ['20261106T221544Z-paired-fixed', '20261106T222100Z-paired-adaptive']
    fixed, adaptive = [task.read_record(results / name) for name in source_runs]
    policy = fixed[1]['selected_policy']
    if any(report['selected_iteration'] != 1 or report['selected_policy'] != policy
           for _, report in (fixed, adaptive)):
        raise ValueError('Expected the same frozen H1 in both source runs')

    key, thinking = CONFIGURATIONS[configuration]
    repo, revision = models.MODELS[key]
    snapshot = Path.home() / '.cache/huggingface/hub' / ('models--' + repo.replace('/', '--')) / 'snapshots' / revision
    if not list(snapshot.glob('*.safetensors')):
        raise FileNotFoundError(f'Model weights not found in local cache: {snapshot}')

    sampling = {**fixed[0]['sampling'], 'enable_thinking': thinking}
    source_limits = fixed[0]['limits']
    limits = dict(models.LIMITS, iterations=0, calls=len(cases),
                  output_tokens=source_limits['output_tokens'], context_tokens=source_limits['context_tokens'],
                  total_tokens=40_000, seconds=900, mlx_memory_bytes=28 * 1024**3)
    provenance = task.source_record([Path(__file__), fixture, Path(models.__file__), Path(task.__file__),
                                     case_dir / 'h1-model-comparison.md'])

    run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + f'-h1-{configuration}'
    folder = results / run_id
    folder.mkdir()
    task.write_json(folder / 'protocol.json', {
        **provenance, 'protocol': 'case-0003-h1-model-comparison-v1', 'run_id': run_id,
        'configuration': configuration, 'model': repo, 'revision': revision, 'policy': policy,
        'source_runs': source_runs, 'cases': cases, 'sampling': sampling, 'limits': limits,
        'case_seed': '50000 + zero-based case position', 'decoding': 'prompt_only',
        'environment': {'os': platform.mac_ver()[0], 'machine': platform.machine(),
                        'python': platform.python_version(),
                        'packages': {name: version(name) for name in ('mlx', 'mlx-lm', 'transformers')}},
    })
    (folder / 'calls.jsonl').touch()
    rows, client = [], None
    started = time.monotonic()
    stop_reason = 'completed'
    try:
        client = models.LocalClient(key, folder, snapshot, started, sampling=sampling, limits=limits)
        for index, case in enumerate(cases):
            seed = 50000 + index
            client.seed(seed)
            reply, error = client.ask('negotiator', task.DECISION_RUNTIME + task.POLICY_SEPARATOR + policy,
                                      task.visible(case), task.DECISION_SCHEMA)
            check = ({'task_match': False, 'violations': [error]} if error else
                     task.rule_check(case, task.render_decision(reply)))
            rows.append({'id': case['id'], 'group': case['group'], 'seed': seed, 'call': client.calls,
                         'expected': case['expected'], 'raw_reply': reply, **check,
                         'success': check['task_match'] and not check['violations']})
            print(f'{configuration}: {index + 1}/{len(cases)} acierto={rows[-1]["success"]}', flush=True)
    except BaseException as exc:
        stop_reason = type(exc).__name__
        raise
    finally:
        summary = task.summarize(rows) if rows else {'q': None, 'v': None, 'rows': []}
        task.write_json(folder / 'report.json', {
            **summary, 'status': 'completed' if len(rows) == len(cases) else 'incomplete',
            'stop_reason': stop_reason, 'planned_cases': len(cases), 'calls': client.calls if client else 0,
            'tokens': client.tokens if client else 0, 'model_load_seconds': client.load_seconds if client else None,
            'elapsed_seconds': time.monotonic() - started,
            'peak_mlx_gb': client.peak_memory() if client else None,
        })
        task.write_json(folder / 'manifest.json', {p.name: task.digest(p) for p in folder.iterdir()})
        print(folder, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuration', choices=CONFIGURATIONS)
    run(parser.parse_args().configuration)
