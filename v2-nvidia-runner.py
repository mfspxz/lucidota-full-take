#!/usr/bin/env python3
"""V2 Nvidia judgment runner v2 (repaired 2026-10-26 after v1 failure mode).

V1 failure, diagnosed from evidence (not guessed): 15 of 16 full-size
link batches (20 relations, full doc entity list repeated per relation)
hit the CLI's 60 s timeout — SSL read timeouts ~61 s apart in
v2-nvidia-judgment-calls.jsonl. Only 39/319 judgments landed before the
runner died mid-retry (last CLI success 11:39:26Z never reached the
judgment log; stdout was block-buffered so the death left no trace).
Fixes in v2, each addressing a measured cause:
  1. Batches grouped BY DOCUMENT, max 8 relations: the doc entity list
     is sent once per batch instead of once per relation. Prompt size
     drops several-fold for entity-rich docs.
  2. CLI --timeout 90 (was 60), subprocess timeout 180 (was 120).
  3. Real latency propagated into the judgment-call log (v1 logged 0
     for successes — a receipt defect).
  4. Unique batch names (doc index + chunk index); v1 retry names
     collided across chunks.
  5. Progress printed per batch with flush, and launched with python3 -u
     so a kill leaves a diagnosable trail.
  6. Resume: judgments already saved in v2-judgments.json are never
     re-requested (39 saved by v1).
Route: Nvidia NIM openai/gpt-oss-20b only (HTTP 200 2026-10-26).
Model proposes; this runner + build-v5.py decide (target must be a doc
entity, else the judgment is dropped, never applied).
"""
import json, os, re, sqlite3, subprocess, sys, time
from collections import defaultdict
from datetime import datetime, timezone

BASE = os.path.expanduser('~/workspace/full-take')
MODEL = 'openai/gpt-oss-20b'
CLI = os.path.expanduser('~/workspace/skills/nvidia-nim/bin/nvidia-nim')
OUT = f'{BASE}/v2-judgments.json'
LOG = f'{BASE}/v2-nvidia-judgment-calls.jsonl'

c = sqlite3.connect(f'{BASE}/db/graph-v4.db')
ent_by_doc = {}
for nid, kind, durl, payload in c.execute(
        'select id,kind,doc_url,payload from nodes where kind="entity"'):
    p = json.loads(payload)
    if p.get('name'):
        ent_by_doc.setdefault(durl, {})[p['name']] = nid
        ent_by_doc.setdefault(durl, {}).setdefault(p['name'].lower(), nid)
c.close()

unres = json.load(open(f'{BASE}/v2-unresolved.json'))
vocab = json.load(open(f'{BASE}/v2-vocab.json'))

state = {'nvidia_calls': [], 'link_judgments': [], 'vocab_judgments': {}}
if os.path.exists(OUT):
    try:
        state = json.load(open(OUT))
    except Exception:
        pass
done_rels = {j['rel_id'] for j in state['link_judgments']}
print(f'resuming: {len(done_rels)} link judgments already saved', flush=True)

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
             '--purpose', 'full-take-v2-judgment', '--raw'],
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

LINK_INSTR = (
    'You are a strict entity-linking judge. The document entity list is '
    'given once; each relation below belongs to that document. For each '
    'relation, decide whether its first argument refers to one of the '
    'listed entities of the SAME document. Output ONLY a JSON object, no '
    'prose, no markdown fences, of the form '
    '{"decisions":[{"rel_id":"...","verdict":"same_as_entity|not_an_entity|'
    'concept_not_in_doc|cross_doc_only","target":"<exact entity name from '
    'the list, or null>"}]}. Rules: same_as_entity ONLY when the argument '
    'is the same thing as a listed entity (spelling/case/plural variants '
    'count, different concepts do not). not_an_entity when the argument '
    'is a phrase, action, or generic concept, not a thing. '
    'concept_not_in_doc when it names a real concept absent from this '
    'document\'s entity list. cross_doc_only when it matches an entity '
    'from another document but none in this one. Do not invent entities.'
)

def run_link_batch(items, doc_url, batch_name):
    ents = sorted(ent_by_doc.get(doc_url, {}).keys())
    lines = [json.dumps({
        'rel_id': u['rel_id'], 'arg1': u['args'][0], 'arg2': u['args'][1],
        'predicate': u['predicate']}) for u in items]
    prompt = LINK_INSTR + '\nDOC_ENTITIES:\n' + json.dumps(ents) \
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
        state['link_judgments'].append(j)
        done_rels.add(d['rel_id'])
        good += 1
    log_call(batch_name, 'ok', latency, good)
    save()
    print(f'{batch_name}: ok decisions={good} latency={latency}ms '
          f'total_saved={len(state["link_judgments"])}', flush=True)
    return good > 0

# ---- link batches, grouped by document, max 8 relations ----
todo = [u for u in unres if u['rel_id'] not in done_rels]
by_doc = defaultdict(list)
for u in todo:
    by_doc[u['doc_url']].append(u)
failed = []
n = 0
for di, (durl, items) in enumerate(sorted(by_doc.items())):
    for ci in range(0, len(items), 8):
        chunk = items[ci:ci + 8]
        name = f'link-d{di}c{ci // 8}'
        n += 1
        if not run_link_batch(chunk, durl, name):
            failed.append((chunk, durl, name))
print(f'first pass: {n} batches, {len(failed)} failed', flush=True)
for chunk, durl, name in failed:
    half = len(chunk) // 2 or 1
    for j in range(0, len(chunk), half):
        run_link_batch(chunk[j:j + half], durl, f'{name}r{j}')

# ---- vocab batches (frequent terms only, split by class) ----
def frequent(d, n=3):
    return sorted([k for k, v in d.items() if v >= n])
vocab_spec = {
    'entity_types': frequent(vocab['entity_types']),
    'entity_kinds': frequent(vocab['entity_kinds']),
    'predicates': frequent(vocab['predicates']),
}
if not state['vocab_judgments']:
    for cls, terms in vocab_spec.items():
        prompt = (
            'You are a strict vocabulary judge. Group the terms below into '
            'synonym groups: terms that mean the SAME thing with different '
            'spelling, case, or abbreviation. Terms that are genuinely '
            'different concepts stay alone. Output ONLY a JSON object, no '
            'prose, no markdown fences, of the form '
            '{"mapping":{"<original term>":"<canonical term>"}} where the '
            'canonical term is the most frequent member of its group, '
            'lowercased. Every input term must appear exactly once as a key. '
            'Do not merge distinct concepts.'
            f'\nCLASS: {cls}\nTERMS:\n' + json.dumps(terms))
        obj, latency = call_model(prompt, f'vocab-{cls}')
        if obj and isinstance(obj.get('mapping'), dict):
            out = {t: obj['mapping'][t] for t in terms if t in obj['mapping']}
            state['vocab_judgments'][cls] = out
            log_call(f'vocab-{cls}', 'ok', latency, len(out))
            save()
            print(f'vocab-{cls}: ok {len(out)} terms latency={latency}ms', flush=True)
        else:
            log_call(f'vocab-{cls}', 'error', latency, 0, error='bad vocab mapping')
            print(f'vocab-{cls}: FAILED', flush=True)
save()
print(json.dumps({'link_judgments': len(state['link_judgments']),
                  'link_done_of': len(unres),
                  'vocab_classes': {k: len(v) for k, v in state['vocab_judgments'].items()},
                  'nvidia_calls': len(state['nvidia_calls'])}, indent=1), flush=True)
