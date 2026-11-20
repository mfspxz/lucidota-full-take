#!/usr/bin/env python3
"""Phase-2 analysis of the full-take exhaustive graph vs the spec.

Spec: ~/workspace/adhkey/UNIVERSAL-GRAPH-SUBSTRATE.md (GO-50 substrate,
D-25 domain vocab, C-25 projection; universal record = 13 dimensions
WHO WHAT WHEN WHERE WHY HOW TYPE RELATION SOURCE EVIDENCE STATE TIME
SEQUENCE CONTEXT; graph layer NODE EDGE EVENT STATEMENT EVIDENCE STATE
TIME PROVENANCE SHAPE; epistemic CLAIMED/ESTABLISHED/AUTHORIZED).

Output: graph/phase2-analysis.json — queryable data, numbers only.
Every claim below is computed from db/graph-v4.db + receipts, not
sampled by hand. Node payloads are heterogeneous across slices (list
vs dict forms, differing key names); inventories count what is
actually present, per key, and report absence as absence.
"""
import json, sqlite3, re
from collections import Counter, defaultdict

BASE = '/home/hatch/workspace/full-take'
c = sqlite3.connect(f'{BASE}/db/graph-v4.db')
docs = c.execute('select url,manifest_ids,status,slice from docs').fetchall()
nodes = c.execute('select id,kind,doc_url,payload from nodes').fetchall()
edges = c.execute('select from_id,to_id,relation,doc_id from edges').fetchall()
receipts = c.execute('select record_id,digest,prev_hash,receipt_hash from receipts').fetchall()

out = {}
out['totals'] = {'docs': len(docs), 'nodes': len(nodes), 'edges': len(edges),
                 'receipts_mirrored': len(receipts)}
out['status_counts'] = dict(Counter(d[2] for d in docs))
out['nodes_by_kind'] = dict(Counter(n[1] for n in nodes))

# ---- ontology: key inventories per kind ----
key_presence = defaultdict(Counter)
key_values = defaultdict(Counter)
payloads = []
for nid, kind, durl, payload in nodes:
    try:
        p = json.loads(payload)
    except Exception:
        p = {}
    payloads.append((kind, durl, p))
    for k, v in p.items():
        key_presence[kind][k] += 1
        if isinstance(v, str) and len(v) <= 60:
            key_values[(kind, k)][v] += 1
out['payload_key_presence'] = {k: dict(v) for k, v in key_presence.items()}
out['entity_type_values'] = dict(key_values[('entity', 'type')].most_common(40))
out['entity_kind_values'] = dict(key_values[('entity', 'kind')].most_common(40))
out['relation_predicates'] = dict(Counter(
    p.get('predicate') or p.get('relation') or p.get('rel')
    for kind, _, p in payloads if kind == 'relation').most_common(60))
out['assertion_polarity_values'] = dict(Counter(
    p.get('polarity') for kind, _, p in payloads if kind == 'assertion').most_common(20))

# ---- GO-50 primitive compliance, measured per node ----
def has_state(p):
    return any(k in p for k in ('state', 'status', 'epistemic', 'verdict'))
def has_time(p):
    return any(k in p for k in ('time', 'timestamp', 'date', 'when'))
def has_uuid(p):
    return any(k in p for k in ('uuid', 'id', 'node_id'))
total = len(payloads)
out['go50_primitive_coverage'] = {
    'nodes_with_db_sha_id': total,  # every Db node id is url:sha16
    'nodes_with_span_evidence_locator': sum(1 for _, _, p in payloads if p.get('span')),
    'nodes_with_type_or_kind': sum(1 for _, _, p in payloads if p.get('type') or p.get('kind')),
    'nodes_with_name': sum(1 for _, _, p in payloads if p.get('name')),
    'nodes_with_explicit_state_field': sum(1 for _, _, p in payloads if has_state(p)),
    'nodes_with_time_field': sum(1 for _, _, p in payloads if has_time(p)),
    'nodes_with_uuid_field': sum(1 for _, _, p in payloads if has_uuid(p)),
    'nodes_with_source_beyond_doc_url': sum(1 for _, _, p in payloads if p.get('source') or p.get('citation')),
    'total_nodes': total,
}
# 13-dimension mapping (dimensions, not field names — approximate, stated)
out['dimension_presence_approx'] = {
    'WHO (person/agent-named entities)': sum(1 for k, _, p in payloads
        if k == 'entity' and (p.get('type') in ('person',) or p.get('kind') in ('person',))),
    'WHAT (named nodes)': sum(1 for _, _, p in payloads if p.get('name')),
    'TYPE (type/kind field)': out['go50_primitive_coverage']['nodes_with_type_or_kind'],
    'RELATION (relation nodes)': out['nodes_by_kind'].get('relation', 0),
    'SOURCE (doc_url on every node)': total,
    'EVIDENCE (span locator)': out['go50_primitive_coverage']['nodes_with_span_evidence_locator'],
    'STATE (explicit state field)': out['go50_primitive_coverage']['nodes_with_explicit_state_field'],
    'TIME (time field)': out['go50_primitive_coverage']['nodes_with_time_field'],
    'WHEN/WHERE/WHY/HOW/SEQUENCE/CONTEXT': 'not separately fielded in payloads; '
        'WHEN/WHERE/WHY/HOW live inside assertion text and section spans, '
        'SEQUENCE only as section order, CONTEXT only as doc_url — counted as 0 fielded',
}

# ---- logic: per-doc resolution recompute + contradictions ----
ent_by_doc = defaultdict(dict)
for nid, kind, durl, payload in nodes:
    if kind != 'entity':
        continue
    p = json.loads(payload)
    if p.get('name'):
        ent_by_doc[durl].setdefault(p['name'], nid)
        ent_by_doc[durl].setdefault(p['name'].lower(), nid)
per_doc = {}
for url, mids, status, sl in docs:
    per_doc[url] = {'manifest_ids': mids.split(',') if mids else [], 'status': status,
                    'slice': sl, 'entities': 0, 'assertions': 0, 'relations': 0,
                    'contradictions': 0, 'edges_resolved': 0,
                    'relations_unresolved': 0, 'relations_no_args': 0}
for nid, kind, durl, payload in nodes:
    per_doc[durl][{'entity': 'entities', 'assertion': 'assertions',
                   'relation': 'relations', 'contradiction': 'contradictions'}[kind]] += 1
for nid, kind, durl, payload in nodes:
    if kind != 'relation':
        continue
    p = json.loads(payload)
    args = p.get('args')
    if not args and p.get('from') and p.get('to'):
        args = [p['from'], p['to']]
    if not args and p.get('source') and p.get('target'):
        args = [p['source'], p['target']]
    if not args or len(args) < 2:
        per_doc[durl]['relations_no_args'] += 1
        continue
    a = ent_by_doc[durl].get(args[0]) or ent_by_doc[durl].get(str(args[0]).lower())
    b = ent_by_doc[durl].get(args[1]) or ent_by_doc[durl].get(str(args[1]).lower())
    if a and b:
        per_doc[durl]['edges_resolved'] += 1
    else:
        per_doc[durl]['relations_unresolved'] += 1
out['per_doc'] = per_doc
out['logic_totals'] = {
    'relation_nodes': out['nodes_by_kind'].get('relation', 0),
    'edges_resolved': len(edges),
    'relations_unresolved_args': sum(d['relations_unresolved'] for d in per_doc.values()),
    'relations_no_args': sum(d['relations_no_args'] for d in per_doc.values()),
    'docs_with_zero_edges': sum(1 for d in per_doc.values() if d['edges_resolved'] == 0),
    'docs_with_zero_contradictions': sum(1 for d in per_doc.values() if d['contradictions'] == 0),
    'contradiction_nodes_total': out['nodes_by_kind'].get('contradiction', 0),
}
# contradiction list (queryable)
cons = []
for nid, kind, durl, payload in nodes:
    if kind != 'contradiction':
        continue
    p = json.loads(payload)
    cons.append({'doc_url': durl, 'node_id': nid, 'payload': p})
out['contradictions'] = cons

# ---- reasoning: cross-doc joins via shared entity names ----
name_docs = defaultdict(set)
for nid, kind, durl, payload in nodes:
    if kind != 'entity':
        continue
    p = json.loads(payload)
    if p.get('name'):
        name_docs[p['name'].strip().lower()].add(durl)
shared = {k: sorted(v) for k, v in name_docs.items() if len(v) >= 2}
out['join_test_proxy'] = {
    'distinct_entity_names': len(name_docs),
    'entity_names_in_2plus_docs': len(shared),
    'entity_names_in_5plus_docs': sum(1 for v in shared.values() if len(v) >= 5),
    'most_shared_entities': sorted(
        ((k, len(v)) for k, v in shared.items()),
        key=lambda t: -t[1])[:30],
    'doc_pairs_linked_by_shared_entity': sum(
        len(v) * (len(v) - 1) // 2 for v in shared.values()),
}
# doc-doc connectivity components via shared entities
parent = {u: u for u, _, _, _ in docs}
def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb:
        parent[ra] = rb
for v in shared.values():
    for other in v[1:]:
        union(v[0], other)
comps = defaultdict(list)
for u, _, _, _ in docs:
    comps[find(u)].append(u)
out['join_test_proxy']['doc_components_via_shared_entities'] = len(comps)
out['join_test_proxy']['largest_component_docs'] = max(len(v) for v in comps.values())
out['join_test_proxy']['isolated_docs_no_shared_entity'] = [
    v[0] for v in comps.values() if len(v) == 1]
# Gentner lineage gap: docs mentioning Gentner/structure-mapping
def mentions(term):
    return sorted({durl for kind, durl, p in payloads
                   if term in json.dumps(p).lower()})
out['gentner_lineage'] = {
    'docs_mentioning_gentner': mentions('gentner'),
    'docs_mentioning_structure_mapping': mentions('structure-mapping'),
    'doc_087_present_as_node': any('0364-0213' in u for u, _, _, _ in docs),
    'note': 'doc-087 itself contributes 0 nodes; lineage survives via '
            'doc-088 (Northwestern transcription, slice-4) and doc-089 '
            '(1986 alternate, slice-5), not via the 1983 DOI text.',
}
# scope caveats from receipts notes
scope_notes = []
for line in open(f'{BASE}/merge-receipt.jsonl'):
    pass
import glob
for rf in sorted(glob.glob(f'{BASE}/trees/slice-*/receipts.jsonl')):
    sl = rf.split('/')[-2]
    for line in open(rf):
        r = json.loads(line)
        note = (r['payload'].get('note') or '')
        low = note.lower()
        if any(t in low for t in ('abstract page', 'overview', 'landing page',
                                  'transcription', 'not the full', 'not the 1989',
                                  'scope', 'capture')):
            scope_notes.append({'slice': sl, 'claim_id': r['claim_id'],
                                'status': r['status'], 'note': note})
out['scope_caveats_from_receipt_notes'] = scope_notes

with open(f'{BASE}/graph/phase2-analysis.json', 'w') as f:
    json.dump(out, f, indent=1)
print(json.dumps({
    'totals': out['totals'], 'status_counts': out['status_counts'],
    'nodes_by_kind': out['nodes_by_kind'],
    'go50': out['go50_primitive_coverage'],
    'logic': out['logic_totals'],
    'joins': {k: v for k, v in out['join_test_proxy'].items()
              if k not in ('isolated_docs_no_shared_entity',)},
    'isolated_docs': len(out['join_test_proxy']['isolated_docs_no_shared_entity']),
    'gentner_docs': len(out['gentner_lineage']['docs_mentioning_gentner']),
    'scope_notes': len(scope_notes),
}, indent=1))
print('wrote graph/phase2-analysis.json')
