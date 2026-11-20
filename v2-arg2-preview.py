#!/usr/bin/env python3
"""PARTIAL preview only: prospective nvidia_linked edges from arg1 + arg2
judgments judged so far. Read-only. Does NOT modify any Db.
Rule (mirrors build-v5.py + arg2 design): an edge needs arg1
same_as_entity (target1) AND arg2 same_as_entity (target2), both
targets being real v5 node ids. Output: v2-arg2-preview.json."""
import json, sqlite3, os
BASE = os.path.dirname(os.path.abspath(__file__))
arg1 = {j['rel_id']: j for j in json.load(open(f'{BASE}/v2-judgments.json'))['link_judgments']}
arg2 = {j['rel_id']: j for j in json.load(open(f'{BASE}/v2-arg2-judgments.json'))['arg2_judgments']}
arg1_same = {r: j for r, j in arg1.items() if j.get('verdict') == 'same_as_entity'}
try:
    con = sqlite3.connect(f'file:{BASE}/db/graph-v5.db?mode=ro', uri=True)
    node_ids = {row[0] for row in con.execute("SELECT id FROM nodes")}
    con.close()
    db_ok = True
except Exception as e:
    node_ids, db_ok = set(), False
prospective, target_not_in_db, arg2_not_in_arg1 = [], [], []
for r, j in arg2.items():
    if j.get('verdict') != 'same_as_entity' or not j.get('target_entity_id'):
        continue
    if r not in arg1_same:
        arg2_not_in_arg1.append(r); continue
    if db_ok and j['target_entity_id'] not in node_ids:
        target_not_in_db.append(r); continue
    if db_ok and arg1_same[r].get('target_entity_id') not in node_ids:
        target_not_in_db.append(r); continue
    prospective.append(r)
out = {
    'partial': True,
    'arg1_same_as_entity': len(arg1_same),
    'arg2_judged': len(arg2),
    'arg2_pending': len(arg1_same) - len(arg2),
    'arg2_same_as_entity': sum(1 for j in arg2.values() if j.get('verdict') == 'same_as_entity'),
    'prospective_nvidia_linked': len(prospective),
    'prospective_rel_ids': prospective,
    'target_not_in_db': target_not_in_db,
    'arg2_not_in_arg1': arg2_not_in_arg1,
    'db_validated': db_ok,
}
json.dump(out, open(f'{BASE}/v2-arg2-preview.json', 'w'), indent=1)
print('arg2 judged:', out['arg2_judged'], '| pending:', out['arg2_pending'])
print('arg2 same_as_entity:', out['arg2_same_as_entity'])
print('prospective nvidia_linked:', out['prospective_nvidia_linked'], '| db_validated:', db_ok)
print('target_not_in_db:', len(target_not_in_db), '| arg2_not_in_arg1:', len(arg2_not_in_arg1))
