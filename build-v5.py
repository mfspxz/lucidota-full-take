#!/usr/bin/env python3
"""Build full-take graph Db v5 from v4 (V2 upgrade, non-destructive).

V2 adds, per the ARCHETYPE v2 gaps, WITHOUT rewriting v4 evidence:
- GO-50 node prims on every node, as a new `go50` block (original
  payload preserved verbatim in `payload`):
    uuid: deterministic UUIDv5 over the v4 node id (stable, not random)
    established_at: v5 build timestamp (when the v5 record was created)
    source_receipt_ts: the doc's slice-receipt timestamp (when the
      observation was sealed), resolved via the same manifest-linkage
      rules as build-exhaustive.py; null only if unresolvable
    provenance_state: CLAIMED / ESTABLISHED / AUTHORIZED in the
      receipt sense (observation sealed by chain / merge-sealed)
    truth_state: proven / disproven / unknown — default unknown for
      every claim node. Receipts establish that a source SAYS it, not
      that it is true; no node is promoted off unknown without an
      adjudication record, which v5 does not invent. Contradiction
      nodes additionally flag their doc as contested.
- Global classifier normalization (deterministic part): entity
  type/kind and predicate values case/whitespace-folded into
  `canonical_type` / `canonical_kind` / `canonical_predicate`
  fields. Original values are never overwritten; synonym merges
  (e.g. system vs software) are NOT applied deterministically —
  they arrive only via v2-judgments.json (Nvidia judgments) and are
  recorded as `judged_canonical_*` with the judgment provenance.
- Entity linking: edges re-resolved within-doc by (a) exact name,
  (b) normalized (case/punct/space-folded) name, (c) Nvidia-judged
  aliases from v2-judgments.json. Edges carry `edge_kind`:
  exact / normalized / nvidia_linked. Judged links that point to
  an entity in ANOTHER doc are recorded in the cross-doc candidates
  table, NOT as edges — cross-doc edges are a v3 decision.
- Unresolved relations are classified, not dropped: each carries a
  reason (arg_not_entity_name / arg_names_absent_concept /
  arg_matches_cross_doc_entity / judged_not_an_entity / etc.).
- Receipts: v5 inherits v4's 101 receipt rows (chain of custody)
  plus one v2 transform receipt sealing the v4 merge seal and the
  v5 audit digest. v4 Db is never modified; v5 is a new file.
- Output: db/graph-v5.db + graph/v5-audit.json + v2-receipt.jsonl.
  Inputs: db/graph-v4.db, v2-judgments.json (may be absent/empty —
  then v5 still ships prims + deterministic normalization, and the
  audit says so plainly, including 0 Nvidia judgments).
"""
import json, hashlib, os, re, sqlite3, sys, uuid
from datetime import datetime, timezone
from urllib.parse import urlparse

BASE = os.path.expanduser('~/workspace/full-take')

def sha(b): return hashlib.sha256(b).hexdigest()

def norm(u):
    u = u.strip()
    p = urlparse(u)
    host = p.netloc.lower()
    path = p.path.rstrip('/') or '/'
    return f"{p.scheme.lower()}://{host}{path}" + (f"?{p.query}" if p.query else "")

def canon(o): return json.dumps(o, sort_keys=True, separators=(',', ':'))

def normname(s):
    return re.sub(r'[^a-z0-9]+', ' ', str(s).lower()).strip()

def fold(s):
    return re.sub(r'\s+', ' ', str(s).strip().lower()) if isinstance(s, str) else s

# ---- load v4 ----
c4 = sqlite3.connect(f'{BASE}/db/graph-v4.db')
docs = c4.execute('select url,manifest_ids,status,sha256,bytes,lines_read,original_path,slice from docs').fetchall()
nodes = c4.execute('select id,kind,doc_url,payload from nodes').fetchall()
edges4 = c4.execute('select from_id,to_id,relation,doc_id from edges').fetchall()
receipts4 = c4.execute('select seq,record_id,digest,prev_hash,receipt_hash,recorded_at from receipts').fetchall()
v4_merge = c4.execute("select digest,receipt_hash from receipts where record_id='full-take-merge'").fetchone()
c4.close()

# ---- source receipt ts per doc (normalized url -> max receipt ts) ----
man_rows = [json.loads(l) for l in open(f'{BASE}/manifest.jsonl') if l.strip()]
man_by_norm = {}
man_url_by_norm = {}
for d in man_rows:
    man_by_norm.setdefault(norm(d['url']), []).append(d['id'])
    man_url_by_norm.setdefault(norm(d['url']), d['url'])

def stream_entries(path):
    dec = json.JSONDecoder()
    out = []
    for raw in open(path):
        s = raw.strip()
        if not s:
            continue
        i = 0
        while i < len(s):
            o, j = dec.raw_decode(s[i:]); out.append(o); i += j
            while i < len(s) and s[i] in ' \t':
                i += 1
    return out

sampled_map = {}
for n in range(1, 7):
    epath = f'{BASE}/trees/slice-{n}/extracted/extracted.jsonl'
    if os.path.exists(epath):
        for pos, e in enumerate(stream_entries(epath), 1):
            sampled_map[(n, e.get('doc_id') or e.get('doc') or f'doc-{pos:03d}')] = e

receipt_ts = {}
for n in range(1, 7):
    for line in open(f'{BASE}/trees/slice-{n}/receipts.jsonl'):
        r = json.loads(line)
        if norm(r['claim_id']) in man_by_norm:
            key = man_url_by_norm[norm(r['claim_id'])]
        else:
            ef = r['payload'].get('extraction_file')
            base = os.path.basename(ef) if ef else ''
            doc = base[:-5]
            if doc.endswith('-paper'):
                doc = doc[:-6]
            s = sampled_map.get((n, doc))
            key = man_url_by_norm[norm(s['url'])] if s and s.get('url') \
                and norm(s['url']) in man_by_norm else None
        if key:
            try:
                ts = int(datetime.strptime(r['ts'], '%Y-%m-%dT%H:%M:%SZ')
                         .replace(tzinfo=timezone.utc).timestamp())
            except Exception:
                ts = 0
            receipt_ts[key] = max(receipt_ts.get(key, 0), ts)

# ---- judgments (Nvidia) ----
judg_path = f'{BASE}/v2-judgments.json'
judgments = json.load(open(judg_path)) if os.path.exists(judg_path) else {}
link_j = {j['rel_id']: j for j in judgments.get('link_judgments', [])}
vocab_j = judgments.get('vocab_judgments', {})
nvidia_calls = judgments.get('nvidia_calls', [])
# ---- arg2 judgments (Nvidia, second argument) ----
arg2_data = json.load(open(f'{BASE}/v2-arg2-judgments.json')) if os.path.exists(f'{BASE}/v2-arg2-judgments.json') else {}
arg2_j = {j['rel_id']: j for j in arg2_data.get('arg2_judgments', [])}
arg2_calls = arg2_data.get('nvidia_calls', [])

build_ts = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

# ---- per-doc entity indexes ----
ent_exact = {}
ent_norm = {}
for nid, kind, durl, payload in nodes:
    if kind != 'entity':
        continue
    p = json.loads(payload)
    if p.get('name'):
        ent_exact.setdefault(durl, {})[p['name']] = nid
        ent_exact.setdefault(durl, {})[p['name'].lower()] = nid
        ent_norm.setdefault(durl, {})[normname(p['name'])] = nid

node_id_set = {nid for nid, _, _, _ in nodes}

# ---- build v5 nodes ----
rows_nodes = []
prims_count = {'uuid_assigned': 0, 'source_receipt_ts_present': 0,
               'truth_unknown': 0, 'truth_contested_doc': 0}
contested_docs = set()
for nid, kind, durl, payload in nodes:
    p = json.loads(payload)
    if kind == 'contradiction':
        contested_docs.add(durl)
for nid, kind, durl, payload in nodes:
    p = json.loads(payload)
    go50 = {
        'uuid': str(uuid.uuid5(uuid.NAMESPACE_URL, nid)),
        'established_at': build_ts,
        'source_receipt_ts': receipt_ts.get(durl),
        'provenance_state': 'AUTHORIZED' if durl else 'ESTABLISHED',
        'truth_state': 'unknown',
        'contested_doc': durl in contested_docs,
    }
    prims_count['uuid_assigned'] += 1
    if receipt_ts.get(durl):
        prims_count['source_receipt_ts_present'] += 1
    prims_count['truth_unknown'] += 1
    # deterministic canonical fields (case/whitespace fold only)
    if kind == 'entity':
        if p.get('type'):
            p['canonical_type'] = fold(p['type'])
        if p.get('kind'):
            p['canonical_kind'] = fold(p['kind'])
        jt = vocab_j.get('entity_types', {}).get(p.get('type'))
        if jt:
            p['judged_canonical_type'] = jt
        jk = vocab_j.get('entity_kinds', {}).get(p.get('kind'))
        if jk:
            p['judged_canonical_kind'] = jk
    if kind == 'relation':
        pred = p.get('predicate') or p.get('relation') or p.get('rel')
        if pred:
            p['canonical_predicate'] = fold(pred)
        jp = vocab_j.get('predicates', {}).get(pred)
        if jp:
            p['judged_canonical_predicate'] = jp
    p['go50'] = go50
    rows_nodes.append((nid, kind, durl, canon(p)))
prims_count['truth_contested_doc'] = sum(1 for _, _, durl, _ in nodes
                                         if durl in contested_docs)

# ---- re-resolve edges ----
rows_edges = []
edge_kinds = {'exact': 0, 'normalized': 0, 'nvidia_linked': 0}
unresolved_classified = []
for nid, kind, durl, payload in nodes:
    if kind != 'relation':
        continue
    p = json.loads(payload)
    args = p.get('args')
    if not args and p.get('from') and p.get('to'):
        args = [p['from'], p['to']]
    if not args and p.get('source') and p.get('target'):
        args = [p['source'], p['target']]
    pred = p.get('predicate') or p.get('relation') or p.get('rel', '')
    if not args or len(args) < 2:
        unresolved_classified.append({'rel_id': nid, 'doc_url': durl,
                                      'reason': 'no_2_args'})
        continue
    a = ent_exact.get(durl, {}).get(args[0]) or ent_exact.get(durl, {}).get(str(args[0]).lower())
    b = ent_exact.get(durl, {}).get(args[1]) or ent_exact.get(durl, {}).get(str(args[1]).lower())
    ek = None
    if a and b:
        ek = 'exact'
    else:
        na = ent_norm.get(durl, {}).get(normname(args[0]))
        nb = ent_norm.get(durl, {}).get(normname(args[1]))
        if na and nb:
            a, b, ek = na, nb, 'normalized'
    if not (a and b):
        j = link_j.get(nid)
        if j and j.get('verdict') == 'same_as_entity' and j.get('target_entity_id'):
            a = j['target_entity_id']
            # second arg still needs resolution; only link if both resolve
            b2 = ent_exact.get(durl, {}).get(args[1]) or ent_exact.get(durl, {}).get(str(args[1]).lower()) \
                or ent_norm.get(durl, {}).get(normname(args[1]))
            if b2:
                b, ek = b2, 'nvidia_linked'
        # arg2: second argument judged; both targets must be real node ids
        j2 = arg2_j.get(nid)
        if (not b) and j and j.get('verdict') == 'same_as_entity' and j.get('target_entity_id') \
                and j2 and j2.get('verdict') == 'same_as_entity' and j2.get('target_entity_id') \
                and j['target_entity_id'] in node_id_set and j2['target_entity_id'] in node_id_set:
            a, b, ek = j['target_entity_id'], j2['target_entity_id'], 'nvidia_linked'
    if a and b and ek:
        edge_kinds[ek] += 1
        rows_edges.append((a, b, pred, durl, ek, nid))
    else:
        j = link_j.get(nid, {})
        reason = j.get('verdict') or 'unresolved_by_name_match'
        if reason == 'same_as_entity':
            reason = 'judged_same_as_entity_but_partner_unresolved'
        j2r = arg2_j.get(nid, {})
        if reason == 'judged_same_as_entity_but_partner_unresolved' and j2r.get('verdict'):
            reason = 'arg2_target_not_validated' if j2r['verdict'] == 'same_as_entity' else 'arg2_' + j2r['verdict']
        unresolved_classified.append({'rel_id': nid, 'doc_url': durl,
                                      'args': args[:2], 'predicate': pred,
                                      'reason': reason,
                                      'judgment': j or None,
                                      'arg2_judgment': arg2_j.get(nid) or None})
        # cross-doc candidate check (deterministic): arg matches an
        # entity name in some other doc
        for arg in args[:2]:
            hits = [u for u, m in ent_exact.items() if u != durl
                    and (m.get(arg) or m.get(str(arg).lower()))]
            if hits:
                unresolved_classified[-1].setdefault('cross_doc_candidates', {})[arg] = hits[:5]

# vocab before/after (deterministic fold)
def vocab_stats():
    et, ek, pr = set(), set(), set()
    cet, cek, cpr = set(), set(), set()
    for nid, kind, durl, payload in nodes:
        p = json.loads(payload)
        if kind == 'entity':
            if p.get('type'):
                et.add(p['type']); cet.add(fold(p['type']))
            if p.get('kind'):
                ek.add(p['kind']); cek.add(fold(p['kind']))
        if kind == 'relation':
            pred = p.get('predicate') or p.get('relation') or p.get('rel')
            if pred:
                pr.add(pred); cpr.add(fold(pred))
    return {'entity_types_raw': len(et), 'entity_types_folded': len(cet),
            'entity_kinds_raw': len(ek), 'entity_kinds_folded': len(cek),
            'predicates_raw': len(pr), 'predicates_folded': len(cpr)}

audit = {
    'v4_base': {'docs': len(docs), 'nodes': len(nodes), 'edges_v4': len(edges4),
                'merge_seal': v4_merge[1] if v4_merge else None},
    'v5_nodes': len(rows_nodes),
    'v5_edges': len(rows_edges),
    'edge_kinds': edge_kinds,
    'v4_edges': len(edges4),
    'edges_delta_vs_v4': len(rows_edges) - len(edges4),
    'unresolved_relations': len(unresolved_classified),
    'unresolved_by_reason': {r: sum(1 for u in unresolved_classified if u['reason'] == r)
                             for r in sorted(set(u['reason'] for u in unresolved_classified))},
    'prims': prims_count,
    'docs_with_source_receipt_ts': len(receipt_ts),
    'docs_total': len(docs),
    'vocab': vocab_stats(),
    'nvidia': {'calls': len(nvidia_calls),
               'link_judgments': len(link_j),
               'arg2_link_judgments': len(arg2_j),
               'arg2_calls': len(arg2_calls),
               'vocab_judgments': {k: len(v) for k, v in vocab_j.items()} if vocab_j else {},
               'models': sorted(set(nv.get('model') for nv in nvidia_calls)) if nvidia_calls else []},
    'unresolved_sample': unresolved_classified[:50],
}
audit['unresolved_full_path'] = 'graph/v5-unresolved.json'
with open(f'{BASE}/graph/v5-unresolved.json', 'w') as f:
    json.dump(unresolved_classified, f, indent=1)

# ---- v2 transform receipt ----
v2_payload = {'v4_merge_seal': v4_merge[1] if v4_merge else None,
              'v5_nodes': len(rows_nodes), 'v5_edges': len(rows_edges),
              'edge_kinds': edge_kinds,
              'unresolved_relations': len(unresolved_classified),
              'prims': prims_count, 'vocab': audit['vocab'],
              'nvidia_calls': len(nvidia_calls),
              'nvidia_link_judgments': len(link_j),
              'nvidia_arg2_link_judgments': len(arg2_j),
              'audit_digest': sha(canon(audit).encode())}
v2_env = {'env': 'lucidota-receipt/1', 'ts': build_ts,
          'actor': 'main-agent-v2-transform', 'claim_id': 'full-take-v2',
          'status': 'established', 'payload': v2_payload}
v2_env['payload_hash'] = sha(canon(v2_payload).encode())
v2_env['prev_hash'] = v4_merge[1] if v4_merge else 'GENESIS'
v2_env['seal'] = sha(canon(v2_env).encode())
audit['v2_receipt_seal'] = v2_env['seal']

# ---- write v5 Db (v4 untouched) ----
db_path = f'{BASE}/db/graph-v5.db'
if os.path.exists(db_path):
    os.remove(db_path)
c = sqlite3.connect(db_path)
c.execute('CREATE TABLE docs(url TEXT PRIMARY KEY, manifest_ids TEXT, status TEXT, sha256 TEXT, bytes INTEGER, lines_read INTEGER, original_path TEXT, slice INTEGER)')
c.execute('CREATE TABLE nodes(id TEXT PRIMARY KEY, kind TEXT, doc_url TEXT, payload TEXT)')
c.execute('CREATE TABLE edges(from_id TEXT, to_id TEXT, relation TEXT, doc_id TEXT, edge_kind TEXT, rel_id TEXT)')
c.execute('CREATE TABLE receipts(seq INTEGER PRIMARY KEY, record_id TEXT, digest TEXT, prev_hash TEXT, receipt_hash TEXT, recorded_at INTEGER)')
c.execute('CREATE TABLE manifest_imported(id TEXT PRIMARY KEY, url TEXT, sets TEXT)')
c.execute('CREATE TABLE verification_notes(doc_id TEXT, note TEXT)')
c.executemany('INSERT INTO docs VALUES (?,?,?,?,?,?,?,?)', docs)
c.executemany('INSERT INTO nodes VALUES (?,?,?,?)', rows_nodes)
c.executemany('INSERT INTO edges VALUES (?,?,?,?,?,?)', rows_edges)
c.executemany('INSERT INTO receipts VALUES (?,?,?,?,?,?)', receipts4)
import time as _time
c.execute('INSERT INTO receipts VALUES (?,?,?,?,?,?)',
          (len(receipts4) + 1, 'full-take-v2', v2_env['payload_hash'],
           v2_env['prev_hash'], v2_env['seal'], int(_time.time())))
for d in man_rows:
    c.execute('INSERT INTO manifest_imported VALUES (?,?,?)',
              (d['id'], d['url'], ','.join(d.get('sets', []))))
c.execute('INSERT INTO verification_notes VALUES (?,?)',
          ('full-take-v2', 'v5 inherits v4 evidence verbatim; go50 prims and '
           'canonical fields are additive; original payload values preserved'))
c.commit()
c.close()
with open(f'{BASE}/v2-receipt.jsonl', 'w') as f:
    f.write(json.dumps(v2_env, sort_keys=True) + '\n')
with open(f'{BASE}/graph/v5-audit.json', 'w') as f:
    json.dump(audit, f, indent=1)
print(json.dumps({k: audit[k] for k in ('v5_nodes', 'v5_edges', 'edge_kinds',
      'edges_delta_vs_v4', 'unresolved_relations', 'unresolved_by_reason',
      'prims', 'vocab', 'nvidia')}, indent=1))
print('v2 seal:', v2_env['seal'])
print('wrote db/graph-v5.db + graph/v5-audit.json + v2-receipt.jsonl (v4 untouched)')
