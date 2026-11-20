#!/usr/bin/env python3
"""Build full-take graph Db v4 from EXHAUSTIVE extractions + supplements.

Supersedes the sampled build (build-v4.py, preserved in
db/graph-v4-sampled-2026-10-26.db). Rules (standing):
- Source of truth: trees/slice-<n>/extracted/exhaustive/*.json, one file
  per slice-local doc. A *-paper.json supplement SUPERSEDES the base
  file for the same (slice, doc) — the abstract version stays in its
  receipt chain append-only but contributes no Db nodes.
- One exception: doc-087 (Gentner 1983 DOI) has no exhaustive file; its
  sampled entry (failed, 0 nodes, failure-record original) is carried
  as the doc row so the manifest audit stays complete and honest.
- Dedupe by NORMALIZED url (strip trailing slash, case-fold host) ->
  91 distinct manifest URLs. Dupe copies merge nodes under one URL key.
- Verify sha256+bytes per original; a valid-64-hex sha mismatch or a
  bytes mismatch on ALL copies -> FAILED-verification-mismatch for that
  URL, never silently fixed. A malformed (non-64-hex) entry sha with
  matching bytes is hash-field corruption: recomputed sha used + note
  (v3-precedented for PubMed doc-094).
- Node ids: sha256(url + canonical-node-json)[:16], prefixed "url:".
  Stable across rebuilds (never Python hash()).
- Edges: from relation nodes (args[0]->args[1] or from->to or
  source->target), resolved to entity node ids by name within the same
  doc; unresolved recorded in audit. Relations with >2 args collapse
  to the first pair and are counted, not silently dropped from the
  count.
- Receipts: FAIL-CLOSED. Every slice receipt must (a) recompute
  (payload_hash + seal + prev_hash walk from GENESIS) AND (b) cross-
  check against its own extraction file (claim URL, sha256, bytes,
  lines_read, node counts) in its own slice. The slice-5 foreign-
  receipt incident proved a hash-valid chain can carry a foreign
  claim; hash verification alone is never enough. Any failure aborts
  the merge before any Db/audit write.
- Merge receipt: one lucidota-receipt/1 envelope sealing the six
  slice-head seals, written to merge-receipt.jsonl and mirrored into
  the Db receipts table after the 100 slice receipts.
- Output: db/graph-v4.db (fresh) + graph/v4-audit.json. NEVER touches
  db/graph.db (v3 archive). Re-runs overwrite v4, not append. The
  sampled v4/audit are archived once (not overwritten on re-run).
"""
import json, hashlib, os, re, shutil, sqlite3, sys, time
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

def entry_nodes(entry):
    if 'nodes' in entry and isinstance(entry['nodes'], list):
        return [(nd.get('type', 'node'), nd) for nd in entry['nodes']]
    src = entry['nodes'] if isinstance(entry.get('nodes'), dict) else entry
    out = []
    for kind in ('entities', 'assertions', 'relations', 'contradictions'):
        singular = {'entities': 'entity', 'assertions': 'assertion',
                    'relations': 'relation', 'contradictions': 'contradiction'}[kind]
        for nd in src.get(kind, []):
            out.append((singular, nd))
    return out

def node_counts(entry):
    c = {'entities': 0, 'assertions': 0, 'relations': 0, 'contradictions': 0}
    plural = {'entity': 'entities', 'assertion': 'assertions',
              'relation': 'relations', 'contradiction': 'contradictions'}
    for kind, _ in entry_nodes(entry):
        c[plural[kind]] += 1
    return c

STATUS_RANK = {'full': 4, 'full-alternate-version-1986': 3, 'partial': 2, 'failed': 1}

# ---- manifest ----
man_rows = [json.loads(l) for l in open(f'{BASE}/manifest.jsonl') if l.strip()]
man_by_url = {}
man_url_by_norm = {}
for d in man_rows:
    man_by_url.setdefault(norm(d['url']), []).append(d['id'])
    man_url_by_norm.setdefault(norm(d['url']), d['url'])

# ---- sampled entries: (slice, doc) -> entry (fetch targets) ----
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
    if not os.path.exists(epath):
        continue
    for pos, e in enumerate(stream_entries(epath), 1):
        doc = e.get('doc_id') or e.get('doc') or f'doc-{pos:03d}'
        sampled_map[(n, doc)] = e

def resolve_url(sl, doc, file_url, entry_sha, entry_bytes):
    """Return (resolved_url, discrepancy-or-None).

    Prefer the file URL when it matches a manifest URL (normalized).
    Otherwise fall back to the sampled entry's URL for the same
    (slice, doc) ONLY when it matches a manifest URL AND the sampled
    and exhaustive entries share identical sha256+bytes (content-
    proven linkage, not a guess). Files and receipts are NEVER edited;
    a discrepancy is recorded in the audit instead.
    """
    if norm(file_url) in man_by_url:
        return man_url_by_norm[norm(file_url)], None
    s = sampled_map.get((sl, doc))
    if s and s.get('url') and norm(s['url']) in man_by_url:
        if s.get('sha256') and entry_sha and s['sha256'] == entry_sha \
                and s.get('bytes') == entry_bytes:
            return man_url_by_norm[norm(s['url'])], {
                'slice': sl, 'doc': doc, 'file_url': file_url,
                'resolved_url': man_url_by_norm[norm(s['url'])],
                'evidence': 'sampled and exhaustive entries share identical '
                            'sha256+bytes for the same (slice, doc); '
                            'file url field is truncated/wrong, left '
                            'unedited in file and receipt'}
    return file_url, None

# ---- collect exhaustive files, per (slice, doc), supplement wins ----
superseded = []
url_discrepancies = []
receipt_claim_discrepancies = []
collected = []  # (slice, entry, opath)
exhaustive_by_slice_doc = {}
for n in range(1, 7):
    sdir = f'{BASE}/trees/slice-{n}'
    import glob
    files = sorted(glob.glob(f'{sdir}/extracted/exhaustive/*.json'))
    by_doc = {}
    for f in files:
        d = json.load(open(f))
        doc = d.get('doc') or os.path.basename(f)[:-5]
        by_doc.setdefault(doc, []).append((f, d))
    for doc, items in by_doc.items():
        items.sort(key=lambda t: t[0])
        chosen = items[-1] if any(x[0].endswith('-paper.json') for x in items) else items[0]
        # prefer the -paper file explicitly when present
        for f, d in items:
            if f.endswith('-paper.json'):
                chosen = (f, d)
        for f, d in items:
            if f != chosen[0]:
                superseded.append({'slice': n, 'doc': doc, 'file': f,
                                   'superseded_by': chosen[0]})
        f, entry = chosen
        of = entry.get('original_file')
        opath = None
        if of:
            for cand in (f'{sdir}/originals/{of}', f'{sdir}/{of}'):
                if os.path.exists(cand):
                    opath = cand
                    break
        resolved, disc = resolve_url(n, doc, (entry.get('url') or '').strip(),
                                     entry.get('sha256'), entry.get('bytes'))
        entry['_merge_url'] = resolved
        if disc:
            url_discrepancies.append(disc)
        collected.append((n, entry, opath))
        exhaustive_by_slice_doc[(n, doc)] = entry

# ---- doc-087 fallback: sampled entry, failed, failure-record original ----
s3_sampled = sampled_map.get((3, 'doc-015'))
assert s3_sampled is not None, 'slice-3 sampled doc-015 (doc-087) not found'
fallback = {'doc': 'doc-015', 'url': s3_sampled['url'],
            'original_file': 'doc-015.txt', 'sha256': s3_sampled.get('sha256'),
            'bytes': s3_sampled.get('bytes'), 'lines_read': s3_sampled.get('lines_read'),
            'read_status': 'failed', 'nodes': {'entities': [], 'assertions': [],
            'relations': [], 'contradictions': []},
            'note': 'Fallback: no exhaustive file; Gentner 1983 unread, all routes exhausted.'}
fallback['_merge_url'] = man_url_by_norm[norm(s3_sampled['url'])] \
    if norm(s3_sampled['url']) in man_by_url else s3_sampled['url']
fpath = f'{BASE}/trees/slice-3/originals/doc-015.txt'
collected.append((3, fallback, fpath if os.path.exists(fpath) else None))

# ---- verify + mirror receipts (FAIL-CLOSED, before any write) ----
slice_heads = {}
all_receipts = []  # (slice, receipt dict)
for n in range(1, 7):
    sdir = f'{BASE}/trees/slice-{n}'
    lines = [json.loads(l) for l in open(f'{sdir}/receipts.jsonl') if l.strip()]
    prev = 'GENESIS'
    for r in lines:
        ph = sha(canon(r['payload']).encode())
        env = {k: v for k, v in r.items() if k != 'seal'}
        seal = sha(canon(env).encode())
        if ph != r['payload_hash'] or seal != r['seal'] or r['prev_hash'] != prev:
            print(f'ABORT: slice-{n} receipt chain fails recomputation '
                  f'(claim {r.get("claim_id")})', file=sys.stderr)
            sys.exit(1)
        prev = r['seal']
        # cross-check against its own extraction file, same slice
        ef = r['payload'].get('extraction_file')
        if ef:
            base = os.path.basename(ef)
            fpath2 = f'{sdir}/extracted/exhaustive/{base}'
            if not os.path.exists(fpath2):
                print(f'ABORT: slice-{n} receipt extraction file missing: {ef}',
                      file=sys.stderr)
                sys.exit(1)
            fe = json.load(open(fpath2))
            p = r['payload']
            ok = (p.get('url') == fe.get('url')
                  and p.get('sha256') == fe.get('sha256')
                  and p.get('bytes') == fe.get('bytes')
                  and p.get('lines_read') == fe.get('lines_read')
                  and p.get('nodes') == node_counts(fe))
            if not ok:
                print(f'ABORT: slice-{n} receipt cross-check fails vs {base}: '
                      f'payload={p} file url={fe.get("url")} '
                      f'sha={fe.get("sha256")} bytes={fe.get("bytes")} '
                      f'lines={fe.get("lines_read")} counts={node_counts(fe)}',
                      file=sys.stderr)
                sys.exit(1)
        else:
            # claimed-only receipt (doc-087): payload must match fallback
            p = r['payload']
            if p.get('nodes') != {'entities': 0, 'assertions': 0,
                                  'relations': 0, 'contradictions': 0}:
                print(f'ABORT: slice-{n} claimed receipt has nonzero nodes',
                      file=sys.stderr)
                sys.exit(1)
        # claim URL must resolve to a manifest URL, either directly or
        # via the (slice, doc) sampled linkage (slice-1 truncated url
        # fields); an unresolvable claim is a foreign-claim abort.
        if norm(r['claim_id']) not in man_by_url:
            ef = r['payload'].get('extraction_file')
            base = os.path.basename(ef) if ef else ''
            doc = base[:-5]
            if doc.endswith('-paper'):
                doc = doc[:-6]
            s = sampled_map.get((n, doc))
            if s and s.get('url') and norm(s['url']) in man_by_url:
                receipt_claim_discrepancies.append({
                    'slice': n, 'doc': doc, 'claim_id': r['claim_id'],
                    'resolved_url': man_url_by_norm[norm(s['url'])],
                    'note': 'receipt claim_id truncated/wrong vs manifest; '
                            'resolved via (slice, doc) sampled linkage; '
                            'receipt left unedited'})
            else:
                print(f'ABORT: slice-{n} receipt claim_id {r["claim_id"]} '
                      f'resolves to no manifest URL', file=sys.stderr)
                sys.exit(1)
        all_receipts.append((n, r))
    slice_heads[n] = prev
    print(f'slice-{n}: {len(lines)} receipts verified + cross-checked, '
          f'head {prev[:16]}...')

# ---- group by normalized URL (resolved merge URL, not raw file url) ----
docs = {}
for sl, entry, opath in collected:
    url = (entry.get('_merge_url') or entry.get('url') or '').strip()
    if not url:
        continue
    key = norm(url)
    d = docs.setdefault(key, {'url': url, 'manifest_ids': man_by_url.get(key, []),
                              'entries': [], 'slices': set()})
    d['entries'].append((sl, entry, opath))
    d['slices'].add(sl)

audit_docs, rows_docs, rows_nodes, rows_edges = [], [], [], []
total_nodes = total_edges = 0
unresolved, mismatches, hash_notes = [], [], []
multi_arg = 0
for key, d in sorted(docs.items()):
    # per-entry original verification
    verified_entries = []
    for sl, entry, opath in d['entries']:
        verified, vsha, vbytes = False, None, None
        if opath and os.path.exists(opath):
            data = open(opath, 'rb').read()
            vsha, vbytes = sha(data), len(data)
            esha, ebytes = entry.get('sha256'), entry.get('bytes')
            if esha and not re.fullmatch(r'[0-9a-f]{64}', str(esha)) and ebytes == vbytes:
                hash_notes.append((d['url'], f'slice-{sl} entry sha malformed '
                                   f'({len(str(esha))} hex chars, not sha256); '
                                   f'recomputed sha256 used; bytes match'))
                verified = True
            elif esha and vsha != esha:
                mismatches.append({'url': d['url'], 'slice': sl,
                                   'why': 'sha mismatch'})
            elif ebytes is not None and vbytes != ebytes:
                mismatches.append({'url': d['url'], 'slice': sl,
                                   'why': 'bytes mismatch'})
            else:
                verified = True
        verified_entries.append((sl, entry, opath, verified, vsha, vbytes))
    good = [x for x in verified_entries if x[3]]
    if good:
        # best status among verified entries
        best = None
        best_entry = None
        for sl, entry, opath, _, vsha, vbytes in good:
            s = entry.get('read_status', 'failed')
            if best is None or STATUS_RANK.get(s, 0) > STATUS_RANK.get(best, 0):
                best, best_entry = s, (sl, entry, opath, vsha, vbytes)
        sl, entry, opath, vsha, vbytes = best_entry
    else:
        best, sl, entry, opath, vsha, vbytes = 'FAILED-verification-mismatch', \
            d['entries'][0][0], d['entries'][0][1], d['entries'][0][2], None, None
    # nodes: merge across ALL entries for this URL (dupe copies preserved
    # under the shared key), deduped by stable node id
    node_map = {}
    for sl2, e2, _ in d['entries']:
        for kind, nd in entry_nodes(e2):
            nid = f"{d['url']}:{sha((d['url'] + canon(nd)).encode())[:16]}"
            node_map.setdefault(nid, (kind, nd))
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
        if len(args) > 2:
            multi_arg += 1
        a = ent_by_name.get(args[0]) or ent_by_name.get(str(args[0]).lower())
        b = ent_by_name.get(args[1]) or ent_by_name.get(str(args[1]).lower())
        if a and b:
            edges.append((a, b, nd.get('predicate') or nd.get('relation')
                          or nd.get('rel', ''), d['url']))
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
                       'verified_entries': len(good),
                       'entries': len(d['entries']),
                       'original_verified': bool(good),
                       'original_path': opath,
                       'lines_read': entry.get('lines_read')})

manifest_docs = [x for x in audit_docs if x['manifest_ids']]
artifact_docs = [{'url': x['url'], 'status': x['status'], 'slices': x['slices'],
                  'nodes': x['nodes'],
                  'note': 'slice artifact, not a manifest target'}
                 for x in audit_docs if not x['manifest_ids']]
unknown = [{'manifest_id': mid, 'url': u} for u, mids in man_by_url.items()
           if u not in docs for mid in mids]
audit = {'distinct_urls': len(manifest_docs),
         'status_counts': {s: sum(1 for x in manifest_docs if x['status'] == s)
                           for s in sorted(set(x['status'] for x in manifest_docs))},
         'total_nodes': total_nodes, 'total_edges': total_edges,
         'unresolved_relations': len(unresolved),
         'unresolved_sample': unresolved[:50],
         'multi_arg_relations_collapsed_to_first_pair': multi_arg,
         'mismatches': mismatches, 'hash_notes': hash_notes,
         'unknown': unknown, 'docs': audit_docs, 'artifacts': artifact_docs,
         'superseded_abstract_files': superseded,
         'url_field_discrepancies': url_discrepancies,
         'receipt_claim_discrepancies': receipt_claim_discrepancies,
         'slice_heads': slice_heads,
         'receipt_count': len(all_receipts)}

# ---- merge receipt ----
merge_payload = {'slice_heads': slice_heads,
                 'receipt_counts': {str(n): sum(1 for s, _ in all_receipts if s == n)
                                    for n in range(1, 7)},
                 'distinct_urls': audit['distinct_urls'],
                 'status_counts': audit['status_counts'],
                 'total_nodes': total_nodes, 'total_edges': total_edges,
                 'doc_087': 'failed, unread, all routes exhausted',
                 'doc_089': 'full-alternate-version-1986 only',
                 'url_field_discrepancies': url_discrepancies,
                 'receipt_claim_discrepancies': receipt_claim_discrepancies}
merge_env = {'env': 'lucidota-receipt/1',
             'ts': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
             'actor': 'main-agent-merge',
             'claim_id': 'full-take-merge', 'status': 'established',
             'payload': merge_payload}
merge_env['payload_hash'] = sha(canon(merge_payload).encode())
merge_env['prev_hash'] = 'GENESIS'
merge_env['seal'] = sha(canon(merge_env).encode())

# ---- archive sampled v4/audit once, then write fresh ----
db_path = f'{BASE}/db/graph-v4.db'
db_bak = f'{BASE}/db/graph-v4-sampled-2026-10-26.db'
audit_path = f'{BASE}/graph/v4-audit.json'
audit_bak = f'{BASE}/graph/v4-audit-sampled-2026-10-26.json'
if os.path.exists(db_path) and not os.path.exists(db_bak):
    shutil.copy2(db_path, db_bak)
    print(f'archived sampled Db -> {db_bak}')
if os.path.exists(audit_path) and not os.path.exists(audit_bak):
    shutil.copy2(audit_path, audit_bak)
    print(f'archived sampled audit -> {audit_bak}')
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
seq = 0
for n, r in all_receipts:
    seq += 1
    try:
        ts = int(datetime.strptime(r['ts'], '%Y-%m-%dT%H:%M:%SZ')
                 .replace(tzinfo=timezone.utc).timestamp())
    except Exception:
        ts = int(time.time())
    c.execute('INSERT INTO receipts VALUES (?,?,?,?,?,?)',
              (seq, f"slice-{n}:{r['claim_id']}", r['payload_hash'],
               r['prev_hash'], r['seal'], ts))
seq += 1
c.execute('INSERT INTO receipts VALUES (?,?,?,?,?,?)',
          (seq, 'full-take-merge', merge_env['payload_hash'],
           merge_env['prev_hash'], merge_env['seal'], int(time.time())))
for m in mismatches:
    c.execute('INSERT INTO verification_notes VALUES (?,?)',
              (m['url'], f"slice-{m['slice']}: {m['why']}"))
for u, note in hash_notes:
    c.execute('INSERT INTO verification_notes VALUES (?,?)', (u, note))
for disc in url_discrepancies:
    c.execute('INSERT INTO verification_notes VALUES (?,?)',
              (disc['resolved_url'], f"url field discrepancy (slice-{disc['slice']} "
               f"{disc['doc']}): file url {disc['file_url']} does not match "
               f"manifest; keyed by manifest url on identical sha/bytes "
               f"linkage; file and receipt left unedited"))
for disc in receipt_claim_discrepancies:
    c.execute('INSERT INTO verification_notes VALUES (?,?)',
              (disc['resolved_url'], f"receipt claim discrepancy (slice-{disc['slice']} "
               f"{disc['doc']}): claim_id {disc['claim_id']} does not match "
               f"manifest; resolved via sampled linkage; receipt left unedited"))
c.commit()
c.close()
with open(f'{BASE}/merge-receipt.jsonl', 'w') as f:
    f.write(json.dumps(merge_env, sort_keys=True) + '\n')
with open(audit_path, 'w') as f:
    json.dump(audit, f, indent=1)
print(json.dumps({'distinct_urls': audit['distinct_urls'],
                  'status_counts': audit['status_counts'],
                  'total_nodes': total_nodes, 'total_edges': total_edges,
                  'unresolved_relations': len(unresolved),
                  'multi_arg_collapsed': multi_arg,
                  'mismatches': mismatches, 'unknown': unknown,
                  'artifacts': len(artifact_docs),
                  'receipts_mirrored': seq,
                  'merge_seal': merge_env['seal']}, indent=1))
print('wrote db/graph-v4.db + graph/v4-audit.json + merge-receipt.jsonl '
      '(graph.db v3 untouched)')
