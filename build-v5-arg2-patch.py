#!/usr/bin/env python3
"""Apply the arg2 extension to build-v5.py. DO NOT RUN until arg2 is
complete (181/181 saved) — the script refuses otherwise, and refuses
if build-v5.py is already patched. Each replacement asserts its anchor
occurs exactly once; any mismatch aborts with no write.
Design (minimal, deterministic): an nvidia_linked edge needs arg1
same_as_entity AND arg2 same_as_entity, BOTH targets validated as
real v5 node ids. Model proposes, code decides."""
import json, os, sys
BASE = os.path.dirname(os.path.abspath(__file__))
arg2_path = f'{BASE}/v2-arg2-judgments.json'
if not os.path.exists(arg2_path):
    print('REFUSING: no arg2 judgments file'); sys.exit(2)
n_arg2 = len(json.load(open(arg2_path)).get('arg2_judgments', []))
if n_arg2 != 181:
    print(f'REFUSING: arg2 incomplete ({n_arg2}/181)'); sys.exit(2)
src_path = f'{BASE}/build-v5.py'
src = open(src_path).read()
if 'arg2_judgments' in src:
    print('REFUSING: build-v5.py already patched'); sys.exit(2)

def rep(anchor, replacement):
    global src
    assert src.count(anchor) == 1, f'anchor not unique/found: {anchor[:60]!r} (count {src.count(anchor)})'
    src = src.replace(anchor, replacement)

rep("nvidia_calls = judgments.get('nvidia_calls', [])",
    "nvidia_calls = judgments.get('nvidia_calls', [])\n"
    "# ---- arg2 judgments (Nvidia, second argument) ----\n"
    "arg2_data = json.load(open(f'{BASE}/v2-arg2-judgments.json')) if os.path.exists(f'{BASE}/v2-arg2-judgments.json') else {}\n"
    "arg2_j = {j['rel_id']: j for j in arg2_data.get('arg2_judgments', [])}\n"
    "arg2_calls = arg2_data.get('nvidia_calls', [])")

rep("# ---- build v5 nodes ----",
    "node_id_set = {nid for nid, _, _, _ in nodes}\n\n# ---- build v5 nodes ----")

rep("            if b2:\n                b, ek = b2, 'nvidia_linked'",
    "            if b2:\n                b, ek = b2, 'nvidia_linked'\n"
    "        # arg2: second argument judged; both targets must be real node ids\n"
    "        j2 = arg2_j.get(nid)\n"
    "        if (not b) and j and j.get('verdict') == 'same_as_entity' and j.get('target_entity_id') \\\n"
    "                and j2 and j2.get('verdict') == 'same_as_entity' and j2.get('target_entity_id') \\\n"
    "                and j['target_entity_id'] in node_id_set and j2['target_entity_id'] in node_id_set:\n"
    "            a, b, ek = j['target_entity_id'], j2['target_entity_id'], 'nvidia_linked'")

rep("        if reason == 'same_as_entity':\n            reason = 'judged_same_as_entity_but_partner_unresolved'",
    "        if reason == 'same_as_entity':\n            reason = 'judged_same_as_entity_but_partner_unresolved'\n"
    "        j2r = arg2_j.get(nid, {})\n"
    "        if reason == 'judged_same_as_entity_but_partner_unresolved' and j2r.get('verdict'):\n"
    "            reason = 'arg2_target_not_validated' if j2r['verdict'] == 'same_as_entity' else 'arg2_' + j2r['verdict']")

rep("                                      'judgment': j or None})",
    "                                      'judgment': j or None,\n"
    "                                      'arg2_judgment': arg2_j.get(nid) or None})")

rep("               'link_judgments': len(link_j),",
    "               'link_judgments': len(link_j),\n"
    "               'arg2_link_judgments': len(arg2_j),\n"
    "               'arg2_calls': len(arg2_calls),")

rep("              'nvidia_link_judgments': len(link_j),",
    "              'nvidia_link_judgments': len(link_j),\n"
    "              'nvidia_arg2_link_judgments': len(arg2_j),")

open(src_path, 'w').write(src)
print('PATCHED build-v5.py with arg2 extension (7 replacements)')
