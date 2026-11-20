#!/usr/bin/env python3
"""V2 Nvidia arg2 judgment runner (2026-10-26, follows v2-nvidia-runner.py).

Why this exists: the v2 link phase judged ONLY each relation's FIRST
argument (arg1). The final v5 build therefore formed 0 nvidia_linked
edges: all 181 same_as relations had their partner (arg2) unresolved,
and arg2 was never even asked. This runner closes that gap by judging
arg2 for exactly the 181 relations whose arg1 verdict is same_as_entity.

Mirror of the proven v3 pattern: doc-grouped batches of max 8, CLI
--timeout 90, subprocess timeout 180, python3 -u, resume from saved,
failed batches retried once at half size. Same validation: a same_as
target must resolve to a doc entity (exact or lowercased) or the
judgment is dropped, never applied. Model proposes; build-v5.py decides.

Inputs: v2-judgments.json (arg1), v2-unresolved.json (args/doc).
Outputs: v2-arg2-judgments.json, v2-nvidia-arg2-calls.jsonl.
"""
import json, os, re, sqlite3, subprocess, sys, time
from collections import defaultdict
from datetime import datetime, timezone

BASE = os.path.expanduser('~/workspace/full-take')
MODEL = 'openai/gpt-oss-20b'
CLI = os.path.expanduser('~/workspace/skills/nvidia-nim/bin/nvidia-nim')
OUT = f'{BASE}/v2-arg2-judgments.json'
LOG = f'{BASE}/v2-nvidia-arg2-calls.jsonl'

c = sqlite3.connect(f'{BASE}/db/graph-v4.db')
ent_by_doc = {}
for nid, kind, durl, payload in c.execute(
        'select id,kind,doc_url,payload from nodes where kind="entity"'):
    p = json.loads(payload)
    if p.get('name'):
        ent_by_doc.setdefault(durl, {})[p['name']] = nid
        ent_by_doc.setdefault(durl, {}).setdefault(p['name'].lower(), nid)
c.close()

unres = {u['rel_id']: u for u in json.load(open(f'{BASE}/v2-unresolved.json'))}
arg1 = json.load(open(f'{BASE}/v2-judgments.json'))['link_judgments']
targets = {}
for j in arg1:
    if j.get('verdict') == 'same_as_entity' and j.get('target_entity_id'):
        targets[j['rel_id']] = j

state = {'nvidia_calls': [], 'arg2_judgments': []}
if os.path.exists(OUT):
    try:
        state = json.load(open(OUT))
    except Exception:
        pass
done_rels = {j['rel_id'] for j in state['arg2_judgments']}
print(f'resuming: {len(done_rels)} arg2 judgments already saved, '
      f'{len(targets)} relations in scope', flush=True)

def save():
    with open(OUT, 'w') as f:
        json.dump(state, f, indent=1)

def log_call(batch, status, latency_ms, decisions, error=None):
    rec = {'ts': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'model': MODEL, 'batch': batch, 'status': status,
           'latency_ms': latency_ms, 'decisions': decisions}
    if error:
        rec['error'] = error
    with open(LOG, 'a') as f:
        f.write(json.dumps(rec) + '\n')
    state['nvidia_calls'].append(rec)

def extract_json(text):
    if not text:
        return None
    text = text.strip()
    text = re.sub(r'^```(?:json)?\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    try:
        return json.loads(text)
    except Exception:
        pass
    start, end = text.find('{'), text.rfind('}')
    if start >= 0 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except Exception:
            return None
    return None

def call_model(prompt, batch_name):
    t0 = time.time()
    try:
        r = subprocess.run(
            [CLI, 'chat', '--model', MODEL, prompt, '--max-tokens', '4096',
             '--temperature', '0', '--timeout', '90',
             '--purpose', 'full-take-v2-arg2-judgment', '--raw'],
            capture_output=True, text=True, timeout=180)
        latency = int((time.time() - t0) * 1000)
        if r.returncode != 0:
            log_call(batch_name, 'error', latency, 0,
                     error=(r.stderr or r.stdout)[-300:])
            return None, latency
        try:
            resp = json.loads(r.stdout)
            msg = resp['choices'][0]['message']
            text = msg.get('content') or msg.get('reasoning_content') or ''
        except Exception as e:
            log_call(batch_name, 'error', latency, 0, error=f'parse: {e}')
            return None, latency
        obj = extract_json(text)
        if obj is None:
            log_call(batch_name, 'error', latency, 0,
                     error='no JSON in model output')
            return None, latency
        return obj, latency
    except subprocess.TimeoutExpired:
        latency = int((time.time() - t0) * 1000)
        log_call(batch_name, 'error', latency, 0, error='runner timeout 180s')
        return None, latency

ARG2_INSTR = (
    'You are a strict entity-linking judge. The document entity list is '
    'given once; each relation below belongs to that document. For each '
    'relation, decide whether its SECOND argument refers to one of the '
    'listed entities of the SAME document. Output ONLY a JSON object, no '
    'prose, no markdown fences, of the form '
    '{"decisions":[{"rel_id":"...","verdict":"same_as_entity|not_an_entity|'
    'concept_not_in_doc|cross_doc_only","target":"<exact entity name from '
    'the list, or null>"}]}. Rules: same_as_entity ONLY when the argument '
    'is the same thing as a listed entity (spelling/case/plural variants '
    'count, different concepts do not). not_an_entity when the argument '
    'is a phrase, action, or generic concept, not a thing. '
    'concept_not_in_doc when it names a real concept absent from this '
    "document's entity list. cross_doc_only when it matches an entity "
    'from another document but none in this one. Do not invent entities.'
)

def run_batch(items, doc_url, batch_name):
    ents = sorted(ent_by_doc.get(doc_url, {}).keys())
    lines = [json.dumps({
        'rel_id': u['rel_id'], 'arg1': u['args'][0], 'arg2': u['args'][1],
        'predicate': u['predicate']}) for u in items]
    prompt = ARG2_INSTR + '\nDOC_ENTITIES:\n' + json.dumps(ents) \
        + '\nRELATIONS:\n' + '\n'.join(lines)
    obj, latency = call_model(prompt, batch_name)
    if obj is None:
        print(f'{batch_name}: FAILED latency={latency}ms', flush=True)
        return False
    good = 0
    for d in obj.get('decisions', []):
        rel = next((u for u in items if u['rel_id'] == d.get('rel_id')), None)
        if not rel or d.get('verdict') not in (
                'same_as_entity', 'not_an_entity', 'concept_not_in_doc',
                'cross_doc_only'):
            continue
        j = {'rel_id': d['rel_id'], 'verdict': d['verdict']}
        if d['verdict'] == 'same_as_entity' and d.get('target'):
            eid = ent_by_doc.get(doc_url, {}).get(d['target']) \
                or ent_by_doc.get(doc_url, {}).get(str(d['target']).lower())
            if not eid:
                continue
            j['target_entity_id'] = eid
            j['target_name'] = d['target']
        state['arg2_judgments'].append(j)
        done_rels.add(d['rel_id'])
        good += 1
    log_call(batch_name, 'ok', latency, good)
    save()
    print(f'{batch_name}: ok decisions={good} latency={latency}ms '
          f'total_saved={len(state["arg2_judgments"])}', flush=True)
    return good > 0

todo = [unres[r] for r in targets if r not in done_rels and r in unres]
by_doc = defaultdict(list)
for u in todo:
    by_doc[u['doc_url']].append(u)
failed = []
n = 0
for di, (durl, items) in enumerate(sorted(by_doc.items())):
    for ci in range(0, len(items), 8):
        chunk = items[ci:ci + 8]
        name = f'arg2-d{di}c{ci // 8}'
        n += 1
        if not run_batch(chunk, durl, name):
            failed.append((chunk, durl, name))
print(f'first pass: {n} batches, {len(failed)} failed', flush=True)
for chunk, durl, name in failed:
    half = len(chunk) // 2 or 1
    for j in range(0, len(chunk), half):
        run_batch(chunk[j:j + half], durl, f'{name}r{j}')
save()
print(json.dumps({'arg2_judgments': len(state['arg2_judgments']),
                  'arg2_of': len(targets),
                  'nvidia_calls': len(state['nvidia_calls'])}, indent=1), flush=True)
