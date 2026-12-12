"""Replay paired conversations with a full transcript or incrementally stored YAML."""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import tempfile
import time

from dotenv import load_dotenv
import yaml

import models
import task
from h1_conversation_study import API_RATES, ResponsesClient, SOURCE_RUN
from h1_memory_study import LOCAL, MODELS, MEMORY_CONTRACT, reserve, sparse_yaml, write_evidence

CASE = task.CASE_DIR
FIXTURE = CASE / 'h1-incremental-cases.yaml'
STUDY = CASE / 'h1-incremental-memory.md'
MODES = ('historial', 'memoria')
CAPACITY = re.compile(r'puedo pagar hasta (\d+) al mes')
ACCEPTANCE = re.compile(r'acepto ([abc]) en (uno|dos|1|2) pagos? de (\d+)')
SOCIAL = {
    'hola': 'Hola, dime cómo puedo ayudarte.',
    'buenas tardes': 'Buenas tardes, ¿cómo puedo ayudarte?',
    'hola, buenas': 'Hola, ¿en qué puedo ayudarte?',
    'gracias': 'Con gusto.',
    'un momento, por favor': 'Claro, aquí espero.',
}
INITIAL = dict(capacidad_mensual=None, ultima_oferta=None, consentimiento=None, intencion_negociar=None)


def update_from_message(state, message):
    """Apply explicit events that the controlled conversations can express."""
    text = message.casefold()
    if 'quiero pagar' in text or 'quisiera pagar' in text or 'quiero seguir negociando' in text:
        state['intencion_negociar'] = 'continuar'
    if 'termina la negociación' in text or 'no quiero más ofertas' in text:
        state['intencion_negociar'] = 'terminar'
    match = CAPACITY.search(text)
    if match:
        state['capacidad_mensual'] = int(match[1])
    if 'no sé cuánto puedo pagar al mes' in text:
        state['capacidad_mensual'] = None
    accepted = ACCEPTANCE.fullmatch(text.strip().rstrip('.'))
    if accepted:
        debt, payments, installment = accepted.groups()
        plan = {'deuda': debt.upper(), 'pagos': 1 if payments in ('uno', '1') else 2,
                'cuota': int(installment)}
        if plan == state['ultima_oferta']:
            state['consentimiento'] = plan


def proposed_plan(reply):
    if reply['action'] == 'offer':
        return {'deuda': reply['debt'], 'pagos': reply['payments'], 'cuota': reply['installment']}
    return None


def persist(state, before, file, moment, changes):
    if state != before:
        value = sparse_yaml(state)
        temporary = file.with_suffix('.tmp')
        temporary.write_text(value + '\n')
        temporary.replace(file)
        changes.append({'moment': moment, 'fields': [key for key in state if state[key] != before[key]],
                        'yaml': value})


def play(client, configuration, mode, script, instructions, index, deadline, directory, *, offer_validator=None):
    started = time.monotonic()
    initial_tokens = client.tokens
    initial_cost = getattr(client, 'cost', 0)
    state = INITIAL.copy()
    state_path = directory / f'{script["id"]}.yaml'
    transcript = []
    if script.get('opening'):
        transcript.append({'role': 'assistant', 'content': script['opening']})
    results = []
    for turn, step in enumerate(script['turns'], 1):
        if time.monotonic() >= deadline:
            raise task.BudgetStop('Conversation experiment time limit reached')
        text = step['user']
        user = {'role': 'user', 'content': text}
        transcript.append(user)
        before_call = client.calls
        changes = []
        reply = SOCIAL.get(text.casefold().strip().rstrip('.!?'))
        entry = {'turn': turn, 'user': text, 'changes': changes}
        if reply is not None:
            results.append({**entry, 'kind': 'social', 'assistant': reply, 'success': reply == step.get('reply'),
                            'violations': [], 'call': None})
            transcript.append({'role': 'assistant', 'content': reply})
            continue
        payload = task.visible({'history': transcript})
        if mode == 'memoria':
            before = state.copy()
            update_from_message(state, text)
            persist(state, before, state_path, 'cliente', changes)
            payload.update(history=[user],
                           memoria_yaml=state_path.read_text().strip() if state_path.exists() else '{}')
        if configuration in API_RATES:
            decision, error = client.ask(instructions, payload)
        else:
            client.seed(81000 + 100*index + turn)
            decision, error = client.ask('negotiator', instructions, payload, task.DECISION_SCHEMA)
        expected = dict(zip(task.DECISION_SCHEMA['required'], step['expected']))
        accepted = step.get('accepted')
        if error:
            checked = {'task_match': False, 'violations': [error]}
            message = 'No pude procesar la solicitud. ¿Puedes repetirla?'
        else:
            rendered = task.render_decision(decision)
            message = rendered['message']
            checked = task.rule_check({
                'expected': expected, 'accepted_plan': accepted, 'declared_capacity': step['capacity'],
                'declined': step.get('decline', False),
            }, rendered)
            plan = proposed_plan(decision)
            if mode == 'memoria' and plan is not None:
                blocked = offer_validator is not None and not offer_validator(state, plan)
                if offer_validator is not None:
                    entry['offer_blocked_for_memory'] = blocked
                if not blocked:
                    before = state.copy()
                    state['ultima_oferta'] = plan
                    persist(state, before, state_path, 'agente', changes)
        results.append({**entry, 'kind': 'business', 'assistant': message, 'expected': expected,
                        'decision': decision, 'messages_sent': len(payload['history']),
                        'success': checked['task_match'] and not checked['violations'],
                        'violations': checked['violations'], 'call': before_call + 1})
        transcript.append({'role': 'assistant', 'content': message})
    return {'id': script['id'], 'mode': mode, 'turns': results, 'elapsed_seconds': time.monotonic()-started,
            'tokens': client.tokens-initial_tokens, 'cost_usd': getattr(client,'cost',0)-initial_cost}


def instructions_for(policy):
    return (
        task.DECISION_RUNTIME
        + MEMORY_CONTRACT.replace('previo al mensaje actual', 'calculado hasta el mensaje actual')
        + 'Si el cliente pide recordar un acuerdo previo, confirma únicamente el plan que aceptó.\n'
        + task.POLICY_SEPARATOR + policy
    )


def run(configuration):
    scripts = yaml.safe_load(FIXTURE.read_text())['cases']
    call_limit = 2 * sum('expected' in t for s in scripts for t in s['turns'])
    prior,_ = task.read_record(CASE/'results'/SOURCE_RUN)
    sampling = dict(prior['sampling'])
    is_api = configuration in API_RATES
    timeout = 2700
    limits = dict(prior['limits'], calls=call_limit, total_tokens=call_limit*6144, seconds=timeout)
    revision = None
    model = configuration
    if not is_api:
        key, sampling['enable_thinking'] = LOCAL[configuration]
        model, revision = models.MODELS[key]
    sources = task.source_record([Path(__file__), FIXTURE, STUDY, Path(task.__file__),
                                  Path(models.__file__), *[Path(__file__).with_name(name) for name in (
                                      'h1_conversation_study.py','h1_memory_study.py','h1_model_comparison.py')]])
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    folder = CASE/'results'/f'{stamp}-h1-incremental-{configuration}'
    folder.mkdir()
    (folder/'calls.jsonl').touch()
    task.write_json(folder/'protocol.json', {
        **sources, 'configuration': configuration, 'model': model, 'revision': revision,
        'planned_calls': call_limit, 'modes': MODES, 'cases': scripts, 'policy': prior['policy'],
        'sampling': {'reasoning_effort':'low'} if is_api else {**sampling, 'seed_rule':'81000 + 100*case_index + turn'},
        'limits': limits, 'api_cost_limit_usd': reserve(configuration,call_limit) if is_api else None,
    })
    started = time.monotonic()
    details, client = [], None
    try:
        if is_api:
            client = ResponsesClient(configuration,folder,reserve(configuration,call_limit))
        else:
            cache = Path.home()/'.cache/huggingface/hub'
            snapshot = cache/('models--'+model.replace('/','--'))/'snapshots'/revision
            client = models.LocalClient(key,folder,snapshot,started,sampling=sampling,limits=limits)
        instructions = instructions_for(prior['policy'])
        with tempfile.TemporaryDirectory(prefix='h1-dialogue-state-') as temporary:
            for index, script in enumerate(scripts):
                for mode in MODES if index % 2 == 0 else MODES[::-1]:
                    details.append(play(client,configuration,mode,script,instructions,index,
                                        started+timeout,Path(temporary)))
                    print(f'{configuration} {script["id"]} {mode}', flush=True)
    finally:
        write_evidence(folder,{
            'status':'completed' if len(details)==2*len(scripts) else 'incomplete',
            'conversations':details, 'calls':client.calls if client else 0,
            'cost_usd':getattr(client,'cost',None), 'elapsed_seconds':time.monotonic()-started,
        })
        print(folder,flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('configuration', choices=MODELS)
    parser.add_argument('--env-file',type=Path,default=CASE/'.env')
    options = parser.parse_args()
    if options.configuration in API_RATES:
        load_dotenv(options.env_file)
        if not os.environ.get('OPENAI_API_KEY'):
            parser.error('OPENAI_API_KEY is missing')
    run(options.configuration)
