# What's good, what's amazing — wave 1 verdicts on the whole diogenes pile

Scope: everything retrievable in `remote-repos/diogenes` except vendored `01_REPOS`
(claudecode/llama.cpp/needle, 1.9 GB, not his work) — 1,875 files in `diogenes-full/`,
plus the v1 theory layers. Read in full: AGENTS.md, CLAUDE.md, README.md,
GOALS/CURRENT_HANDOFF.md, GOALS/NEXT_GOAL.md, GOALS/AGENTS.md, OFFICIAL_ONTOLOGY.json,
00_PROJECT_BRAIN/READTHISFIRST_CURRENT.md (head), ALGOS analysis (all 94 files).
Surveyed, not fully read: scripts/ (654 .py, ~134k LOC top-level), tests/ (393 .py,
~29.5k LOC), 06_SCHEMA/ (221 SQL files). Live Postgres state was NOT in this export
and was NOT verified — anything depending on it is marked accordingly.

## AMAZING

### 1. The epistemic immune system — receipts, gates, and a promotion chain that cannot be skipped
Workers never write canonical graph truth. The chain is: evidence refs -> authority
class -> graph-promotion preflight -> command envelope -> guarded helper -> graph
journal append -> materialization receipt. Every component declares a mutation class
(read_only, receipt_only, custody_writer, queue_writer, candidate_writer, authority_gate,
materializer, external_effect); a component that can't name its class cannot mutate.
Dry-run is the default for queue-spine actions. A canonical-graph-write scanner exists
to catch bypasses. Test runs are receipt-gated (a passing DB receipt for the same
dependency signature means don't re-run). "Receipts, not prose" is not a slogan here —
it is enforced by code, schemas, and tests in three places at once.
Evidence: `scripts/absurd_queue_spine.py`, `scripts/boring_beast.py`
(ALLOWED_AUTHORITY set, TRACER_LABELS), `scripts/canonical_graph_write_scanner.py`,
`scripts/test_receipt_gate.py`, CLAUDE.md "Execution spine".

### 2. GO-25: an ontology that refuses to grow
25 terms, locked 2026-05-29, and the lock is the idea: all complexity is expressed via
ternary state (+1/0/-1) on those terms, never by adding terms. CLAIM is +1 supported /
0 unknown / -1 refuted; SIGNAL is +1 glow / 0 noise / -1 threat; NAUGHTY/NICE are the
mythic poles of the same axis. The humility contract is written down: "ontology is
not truth; structured hypothesis ecology; rejected hypotheses preserved."
Most systems grow their ontology until it means nothing. This one chose the opposite
discipline and wrote it into law.
Evidence: `OFFICIAL_ONTOLOGY.json` (term_count 25, extensions to 48 by state only),
`00_PROJECT_BRAIN/ACTIVE_SPEC/07_WORKING_REALITY_LAW.md`, `06_SCHEMA/016_go_graph_core.sql`.

### 3. Slop laws with numbers, not vibes
Blueprint first, model second: the workflow path lives in source/schema/queues, models
do bounded extraction at named nodes and never act as hidden controllers. The
simplicity yardstick is PocketFlow (~100 lines): code >5x that gets review, >10x gets
split or templated, >20x needs explicit receipted justification. That is a measurable
anti-slop rule — the first one I've seen in this pile that a third party could actually
audit. Evidence: CLAUDE.md "Core doctrine", `scripts/slop_audit_law.py`.

### 4. Capability preservation: deletion is forbidden, corpses get hashes
Nothing is deleted to "clean up". Dead code is archived into
KRAMPUSCHEWING/Script_Corpses with hashes (manifests: CORPSE_MANIFEST.jsonl,
KRAMPUSCHEWING_SCRIPT_CORPSES.jsonl, SCRIPT_AUDIT_MANIFEST.jsonl). TICKLETRUNK's law
says it plainly: "index the jungle; do not pave it." For a one-operator system, this
is the difference between a graveyard and a compost heap — old work stays retrievable
and attributable. Evidence: `scripts/archive_duplicate_script_dirs.py`, AGENTS.md,
TICKLETRUNK.md.

### 5. ALGOS as a doctrine, not a drawer
88 unique deterministic algorithms (94 files, 6 distilled duplicates) sharing one rule:
pure math layer, runtime scripts own DB/IO/receipts, no LLM calls. They compose into
real pipelines — tri_algo_conduit (signal -> Hoeffding gate -> thanatosis dormancy +
serpentina recovery), rete_bandit_gate (RETE prune -> execute -> reward priced in time
and VRAM -> bandit update). The pricing is the point: the router learns to prefer cheap,
factual engines over expensive speculative ones. Full per-file analysis:
`algos-analysis/ALGOS-ANALYSIS.md`. The honesty flags travel with it (see Weak).

### 6. The membrane and the router are real composition, not docstrings
`core/language_membrane.py` imports ALGOS minhash, the FairyFuse backend, and
pypeline semantic_neighbors and routes through them. `core/model_router.py` is
local-first with Groq fallback and emits one JSON telemetry line per call
(backend, batch, latency, ok). Small files, doing exactly what the doctrine says.

## GOOD

### 7. ABSURD durable queue
Postgres queue done properly: FOR UPDATE SKIP LOCKED, contract validation of
(queue_name, job_kind, worker_key) at dequeue, dead letters, retry/DLQ, idempotency
suppression (schema 060), stale-lock recovery, legal state transitions. Not novel;
well-specified and contract-tested per worker. Evidence: schemas 030/035/039/040/060,
`scripts/absurd_worker_contracts.py`, `tests/test_absurd_*_contract.py`.

### 8. The schema layer as contract
221 numbered SQL files, including graph promotion policy roles, write-barrier
enforcement, journal append, promotion packet dedupe, approval state machine. The
numbering is gappy (missing 15, 24, 33, 63, 127, 140-141, and a run past 200) — scars
of renames/deletes, which fits the no-delete doctrine awkwardly (numbers die, files
get archived).

### 9. Test discipline
393 test files, ~29.5k LOC, with contract tests per worker and a receipt gate that
refuses duplicate ungated runs. Whether they pass here is UNVERIFIED (needs Postgres);
the structure is good regardless.

### 10. Goal handoff law
Exact-prefix handoffs ("Save This Prompt, Pass on this Handoff:"), X/N progress in
CURRENT_HANDOFF.md, appends to GOAL_LOG.md, goal notes confined to GOALS/. Boring,
durable, and the reason a June handoff is still legible in October.

### 11. Model economy law
Cheapest capable model per bounded task, coding-only prompts with exact file ownership
and acceptance checks, disjoint slices parallelized. The anti-army rule, written down.

## WEAK / DUBIOUS — the honest half

- **Doc rot in the law shelf.** CLAUDE.md references files absent from this export:
  STATUS_LEDGER.md, CANONICAL_FINISHED_PRODUCT_MAP.md,
  BLUEPRINT_FIRST_MODEL_SECOND_PSEUDOLAW.md, GOALS/SWARM_CURRENT_BRIEF.md,
  02_RECORDS_OFFICE/, 07_SURFACES/. Either the export is incomplete or the law
  references dead paths. A doctrine that demands receipts should not cite missing
  documents. UNKNOWN which, until a fuller export is checked.
- **Staleness.** CURRENT_HANDOFF is 2026-06-05, READTHISFIRST is 2026-05-26, in a tree
  exported 2026-10-10. The goal layer looks stalled ~4 months. Live truth (Postgres
  facts, 05_OUTPUTS receipts) is not in this export at all — 05_OUTPUTS holds 4 files
  here. Every "live" claim in these docs is unverified from this pile.
- **Elegance war never visibly won.** NEXT_GOAL (2026-05-26) declares a slimming war
  with a ~100 LOC burden-of-proof target per helper. scripts/ alone is ~134k LOC over
  654 files. The slop law and the sprawl coexist; the war game is aspiration, not result.
- **ALGOS flags** (from the full analysis): percyphon claims "no DB writes" but INSERTs;
  counterfactual "refutation suite" only checks an ATE exists; ternary confidence is a
  completeness heuristic, not accuracy; RSA is demo-only; sticker regexes embed personal
  names and case terms (one operator's corpus, will misfire generally); Caputo is O(n^2);
  gpu_memory() is a placeholder; omni has 2 stub hits.
- **Rust-core claim is asserted, not shown.** CLAUDE.md says Rust owns the core, but the
  Rust tree (claudecode fork, claw) lives in excluded 01_REPOS. This pile proves the
  Python workforce, not the Rust core.
- **Single-operator tuning everywhere.** GO-25 terms NAUGHTY/NICE, psyche regexes,
  case-specific patterns — the system is deeply Zack-shaped. Portability to another
  operator is an open question, not a given.

## The one-line answer
The algorithms are good. The doctrine is amazing: a machine that refuses to believe
anything without a receipt, refuses to grow its ontology, refuses to delete, and prices
every decision in time and VRAM. What is unproven is whether the live system ever
matched the law — the receipts that would prove it are not in this pile.

## Wave 2 (continuing, per the long-while order)
Per-area deep dives still to come: scripts/ absurd-family internals, the full RFC-000
to RFC-200 series, schema promotion chain end-to-end, test-suite execution against a
live Postgres (needs a DB — currently unavailable), and the 01_REPOS Rust core once
its size is handled. This report is wave 1 and is labeled as such.
