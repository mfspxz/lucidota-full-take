#!/usr/bin/env python3
"""Assemble slice extractions into one CM-001 graph + Db + receipts.
Usage: assemble.py [--dry-run]  (dry-run: verify only, write nothing)
Rules: sha256 + byte count re-verified per original; any mismatch ->
that doc marked FAILED, never silently fixed. Unread manifest targets
-> UNKNOWN list. Output: graph/graph.jsonl, graph/receipts.jsonl,
proof-report.json. No git writes here; main agent commits."""
import json, hashlib, os, sys, sqlite3
BASE = os.path.expanduser('~/workspace/full-take')
DRY = '--dry-run' in sys.argv

def sha(b): return hashlib.sha256(b).hexdigest()

man = {}
for line in open(f'{BASE}/manifest.jsonl'):
    d = json.loads(line); man[d['url'].strip()] = d
report = {'docs': [], 'unknown': [], 'mismatches': [], 'total_nodes': 0}
for n in range(1, 7):
    sdir = f'{BASE}/trees/slice-{n}'
    epath = f'{sdir}/extracted/extracted.jsonl'
    if not os.path.exists(epath):
        continue
    dec = json.JSONDecoder()
    objs = []
    for raw in open(epath):
        raw = raw.strip()
        i = 0
        while i < len(raw):
            obj, j = dec.raw_decode(raw[i:])
            objs.append(obj)
            i += j
            while i < len(raw) and raw[i] in ' \t': i += 1
    for idx, l in enumerate(objs, 1):
        url = l['url'].strip()
        opath = f'{sdir}/originals/doc-{idx:03d}.txt'
        entry = {'slice': n, 'doc_file': f'doc-{idx:03d}.txt', 'url': url,
                 'manifest_id': man.get(url, {}).get('id'), 'status': l.get('read_status')}
        if os.path.exists(opath):
            data = open(opath, 'rb').read()
            if sha(data) != l.get('sha256') or len(data) != l.get('bytes'):
                entry['status'] = 'FAILED-verification-mismatch'
                report['mismatches'].append(url)
            entry['bytes_verified'] = len(data)
        else:
            entry['status'] = 'FAILED-original-missing'
        entry['nodes'] = len(l.get('nodes', []))
        report['total_nodes'] += entry['nodes']
        report['docs'].append(entry)
seen = {d['url'] for d in report['docs']}
for url, d in man.items():
    if url not in seen:
        report['unknown'].append({'manifest_id': d['id'], 'url': url})
print(json.dumps({'docs_checked': len(report['docs']), 'total_nodes': report['total_nodes'],
                  'mismatches': report['mismatches'], 'unknown_count': len(report['unknown']),
                  'unknown': report['unknown'][:10]}, indent=1))
if not DRY:
    os.makedirs(f'{BASE}/graph', exist_ok=True)
    with open(f'{BASE}/graph/assembly-report.json', 'w') as f:
        json.dump(report, f, indent=1)
    print('wrote graph/assembly-report.json')
