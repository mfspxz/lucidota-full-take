#!/usr/bin/env python3
"""Build full-take graph Db v4 from slice extractions + recoveries.

Rules (standing):
- True node counts: len(entry['nodes']) where present, else
  len(entities)+len(assertions)+len(relations)+len(contradictions).
- Dedupe by NORMALIZED url (strip trailing slash, case-fold host) -> 91 distinct.
- Verify sha256+bytes per original; mismatch -> FAILED-verification-mismatch,
  never silently fixed.
- Node ids: sha256(url + canonical-node-json)[:16], prefixed "url:".
  Stable across rebuilds (never Python hash()).
- Edges: from relation nodes (args[0]->args[1] or from->to), resolved to
  entity node ids by name within the same doc; unresolved recorded in audit.
- Output: db/graph-v4.db (fresh build) + graph/v4-audit.json.
  NEVER touches db/graph.db (v3 archive). Re-runs overwrite v4, not append.
- Status precedence across dupe copies: full > full-alternate-version-1986
  > partial > failed.
"""
import json, hashlib, os, sqlite3, sys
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

def iter_json_stream(path):
    dec = json.JSONDecoder()
    for raw in open(path):
        s = raw.strip()
        if not s:
            continue
        i = 0
        while i < len(s):
            o, j = dec.raw_decode(s[i:])
            yield o
            i += j
            while i < len(s) and s[i] in ' \t':
                i += 1

def entry_nodes(entry):
    """Return (node_items, kind_of_each) for one extraction entry."""
    if 'nodes' in entry and isinstance(entry['nodes'], list):
        return [(nd.get('type', 'node'), nd) for nd in entry['nodes']]
    # slices 4/6 wrap the EARC lists inside a 'nodes' dict (not a list);
    # top-level EARC lists (slices 1/5) are the fallback source.
    src = entry['nodes'] if isinstance(entry.get('nodes'), dict) else entry
    out = []
    for kind in ('entities', 'assertions', 'relations', 'contradictions'):
        singular = {'entities': 'entity', 'assertions': 'assertion',
                    'relations': 'relation', 'contradictions': 'contradiction'}[kind]
        for nd in src.get(kind, []):
            out.append((singular, nd))
    return out

STATUS_RANK = {'full': 4, 'full-alternate-version-1986': 3, 'partial': 2, 'failed': 1}

man_rows = [json.loads(l) for l in open(f'{BASE}/manifest.jsonl')]
man_by_url = {}
for d in man_rows:
    man_by_url.setdefault(norm(d['url']), []).append(d['id'])

# Collect extraction entries: (slice, entry, original_path or None)
collected = []
for n in range(1, 7):
    sdir = f'{BASE}/trees/slice-{n}'
    epath = f'{sdir}/extracted/extracted.jsonl'
    if not os.path.exists(epath):
        continue
    for pos, entry in enumerate(iter_json_stream(epath), 1):
        doc_id = entry.get('doc_id') or entry.get('doc') or f'doc-{pos:03d}'
        opath = None
        if entry.get('original_file'):
            cand = f'{sdir}/originals/{entry["original_file"]}'
            if os.path.exists(cand):
                opath = cand
        if opath is None:
            for cand in (f'{sdir}/originals/{doc_id}.txt', f'{sdir}/originals/{doc_id}.pdf',
                         f'{sdir}/originals/doc-{pos:03d}.txt', f'{sdir}/originals/doc-{pos:03d}.pdf'):
                if os.path.exists(cand):
                    opath = cand
                    break
        collected.append((n, entry, opath))

# Recovery: doc-095 full read (worker output)
rec095 = f'{BASE}/trees/slice-5/extracted/doc-095-full.json'
if os.path.exists(rec095):
    e = json.load(open(rec095))
    opath = f'{BASE}/trees/slice-5/originals/doc-095-full.txt'
    collected.append((5, e, opath if os.path.exists(opath) else None))
    print('recovery doc-095-full.json present')
else:
    print('recovery doc-095-full.json absent (entry updated in place, or still pending)')

# Alternate: doc-089 1986 version (honest alternate, never presented as 1989)
alt089 = f'{BASE}/trees/slice-5/alternate/doc-089-extraction.json'
if os.path.exists(alt089):
    e = json.load(open(alt089))
    entry = {
        'doc_id': 'doc-089', 'url': e['url'],
        'read_status': 'full-alternate-version-1986',
        'sha256': e.get('sha256'), 'bytes': e.get('bytes'),
        'lines_read': e.get('lines_read_viewer'),
        'entities': e['nodes'].get('entities', []),
        'assertions': e['nodes'].get('assertions', []),
        'relations': e['nodes'].get('relations', []),
        'contradictions': e['nodes'].get('contradictions', []),
        'alternate_url': e.get('alternate_url'), 'note': e.get('note'),
    }
    opath = f'{BASE}/trees/slice-5/alternate/doc-089-falkenhainer86.pdf'
    collected.append((5, entry, opath if os.path.exists(opath) else None))

# Group by normalized URL
docs = {}
for sl, entry, opath in collected:
    url = entry.get('url', '').strip()
    if not url:
        continue
    key = norm(url)
    d = docs.setdefault(key, {'url': url, 'manifest_ids': man_by_url.get(key, []),
                              'entries': [], 'slices': set()})
    d['entries'].append((sl, entry, opath))
    d['slices'].add(sl)

audit_docs = []
total_nodes = 0
total_edges = 0
unresolved = []
mismatches = []
hash_notes = []
rows_docs, rows_nodes, rows_edges = [], [], []

for key, d in sorted(docs.items()):
    # Best status across copies
    best = None
    best_entry = None
    for sl, entry, opath in d['entries']:
        s = entry.get('read_status', 'failed')
        if best is None or STATUS_RANK.get(s, 0) > STATUS_RANK.get(best, 0):
            best, best_entry = s, (sl, entry, opath)
    sl, entry, opath = best_entry
    # Verify original: file is truth. A malformed entry hash (not 64-hex)
    # with matching bytes is hash-field corruption, NOT content mismatch:
    # use recomputed sha + note (v3-precedented for PubMed doc-094).
    # A valid-64-hex sha that differs, or differing bytes, is a real mismatch.
    verified, vsha, vbytes = False, None, None
    if opath and os.path.exists(opath):
        data = open(opath, 'rb').read()
        vsha, vbytes = sha(data), len(data)
        esha = entry.get('sha256')
        ebytes = entry.get('bytes')
        import re as _re
        if esha and not _re.fullmatch(r'[0-9a-f]{64}', str(esha)) and ebytes == vbytes:
            entry['_hash_note'] = (f"entry sha malformed ({len(str(esha))} hex chars, "
                                   f"not sha256); recomputed sha256 used; bytes match")
            verified = True
        elif esha and vsha != esha:
            mismatches.append(d['url'])
            best = 'FAILED-verification-mismatch'
        elif ebytes is not None and vbytes != ebytes:
            mismatches.append(d['url'])
            best = 'FAILED-verification-mismatch'
        else:
            verified = True
    # Nodes (merge across dupe copies, dedupe by node id)
    node_map = {}
    for sl2, e2, _ in d['entries']:
        for kind, nd in entry_nodes(e2):
            nid = f"{d['url']}:{sha((d['url'] + canon(nd)).encode())[:16]}"
            node_map.setdefault(nid, (kind, nd))
    # Edges from relations
    ent_by_name = {}
    for nid, (kind, nd) in node_map.items():
        if kind == 'entity' and nd.get('name'):
            ent_by_name.setdefault(nd['name'], nid)
            ent_by_name.setdefault(nd['name'].lower(), nid)
    edges = []
    for nid, (kind, nd) in node_map.items():
        if kind != 'relation':
            continue
        args = nd.get('args')
        if not args and nd.get('from') and nd.get('to'):
            args = [nd['from'], nd['to']]
        if not args and nd.get('source') and nd.get('target'):
            args = [nd['source'], nd['target']]
        if not args or len(args) < 2:
            unresolved.append({'doc': d['url'], 'rel': nid, 'why': 'no-2-args'})
            continue
        a = ent_by_name.get(args[0]) or ent_by_name.get(str(args[0]).lower())
        b = ent_by_name.get(args[1]) or ent_by_name.get(str(args[1]).lower())
        if a and b:
            edges.append((a, b, nd.get('predicate') or nd.get('relation') or nd.get('rel', ''), d['url']))
        else:
            unresolved.append({'doc': d['url'], 'rel': nid,
                               'why': f"unresolved args {args[0]!r} -> {args[1]!r}"})
    total_nodes += len(node_map)
    total_edges += len(edges)
    rows_docs.append((d['url'], ','.join(d['manifest_ids']), best, vsha, vbytes,
                      entry.get('lines_read'), opath, sl))
    for nid, (kind, nd) in node_map.items():
        rows_nodes.append((nid, kind, d['url'], canon(nd)))
    for a, b, pred, durl in edges:
        rows_edges.append((a, b, pred, durl))
    audit_docs.append({'url': d['url'], 'manifest_ids': d['manifest_ids'],
                       'status': best, 'slices': sorted(d['slices']),
                       'nodes': len(node_map), 'edges': len(edges),
                       'original_verified': verified, 'original_path': opath,
                       'lines_read': entry.get('lines_read')})
    if entry.get('_hash_note'):
        hash_notes.append((d['url'], entry['_hash_note']))

unknown = [{'manifest_id': mid, 'url': u} for u, mids in man_by_url.items()
           if u not in docs for mid in mids]
# Manifest URLs only for headline counts; keys without a manifest id are
# slice artifacts (e.g. the truncated slice-5 DOI string), reported apart.
manifest_docs = [x for x in audit_docs if x['manifest_ids']]
artifact_docs = [{'url': x['url'], 'status': x['status'], 'slices': x['slices'],
                  'nodes': x['nodes'], 'note': 'slice artifact, not a manifest target'}
                 for x in audit_docs if not x['manifest_ids']]
audit = {'distinct_urls': len(manifest_docs),
         'status_counts': {s: sum(1 for x in manifest_docs if x['status'] == s)
                           for s in set(x['status'] for x in manifest_docs)},
         'total_nodes': total_nodes, 'total_edges': total_edges,
         'unresolved_relations': len(unresolved), 'mismatches': mismatches,
         'unknown': unknown, 'docs': audit_docs, 'artifacts': artifact_docs,
         'unresolved_sample': unresolved[:20]}

db_path = f'{BASE}/db/graph-v4.db'
if os.path.exists(db_path):
    os.remove(db_path)
c = sqlite3.connect(db_path)
c.execute('CREATE TABLE docs(url TEXT PRIMARY KEY, manifest_ids TEXT, status TEXT, sha256 TEXT, bytes INTEGER, lines_read INTEGER, original_path TEXT, slice INTEGER)')
c.execute('CREATE TABLE nodes(id TEXT PRIMARY KEY, kind TEXT, doc_url TEXT, payload TEXT)')
c.execute('CREATE TABLE edges(from_id TEXT, to_id TEXT, relation TEXT, doc_id TEXT)')
c.execute('CREATE TABLE receipts(seq INTEGER PRIMARY KEY, record_id TEXT, digest TEXT, prev_hash TEXT, receipt_hash TEXT, recorded_at INTEGER)')
c.execute('CREATE TABLE manifest_imported(id TEXT PRIMARY KEY, url TEXT, sets TEXT)')
c.execute('CREATE TABLE verification_notes(doc_id TEXT, note TEXT)')
c.executemany('INSERT INTO docs VALUES (?,?,?,?,?,?,?,?)', rows_docs)
c.executemany('INSERT INTO nodes VALUES (?,?,?,?)', rows_nodes)
c.executemany('INSERT INTO edges VALUES (?,?,?,?)', rows_edges)
for d in man_rows:
    c.execute('INSERT INTO manifest_imported VALUES (?,?,?)',
              (d['id'], d['url'], ','.join(d.get('sets', []))))
import time
digest = sha(canon(audit).encode())
receipt = sha(('GENESIS' + digest).encode())
c.execute('INSERT INTO receipts VALUES (1,?,?,?,?,?)',
          ('build-v4', digest, 'GENESIS', receipt, int(time.time())))
for m in mismatches:
    c.execute('INSERT INTO verification_notes VALUES (?,?)', (m, 'sha/bytes mismatch vs extraction entry'))
for u, note in hash_notes:
    c.execute('INSERT INTO verification_notes VALUES (?,?)', (u, note))
c.commit()
c.close()
with open(f'{BASE}/graph/v4-audit.json', 'w') as f:
    json.dump(audit, f, indent=1)
print(json.dumps({'distinct_urls': audit['distinct_urls'],
                  'status_counts': audit['status_counts'],
                  'total_nodes': total_nodes, 'total_edges': total_edges,
                  'unresolved_relations': len(unresolved),
                  'mismatches': mismatches, 'unknown': len(unknown)}, indent=1))
print('wrote db/graph-v4.db + graph/v4-audit.json (graph.db v3 untouched)')
