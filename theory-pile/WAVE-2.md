# Wave 2 — absurd internals, RFC series, promotion chain, Rust core, test execution

Method (counts named, per RFC-010 §0 discipline): read in full — `scripts/absurd_worker_contracts.py`
(412 lines), 8 promotion schemas (383 lines total), `scripts/graph_materialization_helper.py`
definitions + materialize head (lines 1-100, 425-470), `graph_promotion_materialize.py`
SET LOCAL lines (278-290), `graph_edge_materialize.py` SET LOCAL lines (78-90),
RFC-000, RFC-001, RFC-010 in full. Surveyed — headings + status lines for all 25 RFC .md
files (RFC-000..200). Consulted — spine claim lines (spine 428-620, consume_one 154-283),
Rust workspace Cargo.toml + crate list + .rs counts. NOT read in full: the other 22 RFCs
(headings + statuses only — full read is wave 3), the rest of scripts/ beyond the files
named here. Live-DB execution: not done, blocked (see §5).

## 1. Promotion chain — VERIFIED end to end in code

The chain wave 1 hypothesized is fully present, link by link:

1. **Packet** (034): `graph_promotion_packet` — candidate_kind enum, `evidence_refs`
   CHECK `jsonb_array_length > 0`, authority_class enum (11 values, identical to
   boring_beast's ALLOWED_AUTHORITY set). Decision table requires evidence + rationale;
   decision enum: candidate/defer/reject/promote/operator_confirmed/superseded.
2. **Role policy + preflight** (044): 4 seeded policies — graph_reader (defer/reject
   only, no materialize), graph_promoter stage-only (defer/reject), graph_promoter
   materialize-confirmed (promote/operator_confirmed, needs operator confirmation +
   evidence + command envelope), operator (all, needs confirmation + evidence).
   `graph_promotion_preflight()` returns allowed + blocker list and audits every call.
3. **Write barrier** (040 + 074): BEFORE INSERT/UPDATE/DELETE triggers on graph_item,
   graph_edge, and graph_journal. A write passes only if the session set
   `lucidota.graph_promotion_path='on'` AND `lucidota.graph_materialization_helper`
   exactly equals `scripts/graph_materialization_helper.py`.
4. **Materialization** (052): receipt table linking packet + decision + journal +
   command envelope + evidence, UNIQUE(packet, decision, kind).
5. **Gate audit** (059): every gate decision logged with candidate payload sha256
   (CHECKed against `^[0-9a-f]{64}$`).
6. **State machine** (069): transitions recorded with evidence CHECK; `allowed` column
   has CHECK `allowed = true` — denied transitions cannot be recorded here; they live
   in the preflight audit instead.
7. **Dedupe** (077): packet dedupe key = sha256(source|kind|payload|sorted evidence|
   authority), UNIQUE constraint, trigger-maintained.
8. **Helper + materializer**: `graph_materialization_helper.py` (604 lines) blocks on
   missing evidence, missing operator confirmation for execute, and command-policy
   denial — each block writes a report with `execute_performed: false,
   db_writes_performed: false`. It shells out to the materializer, which sets both
   session settings inside one transaction (`graph_promotion_materialize.py:288-290`,
   `graph_edge_materialize.py:89-90`) — the exact strings the trigger checks.

Two honest caveats. First, the barrier trusts session settings: anyone holding a DB
session can SET LOCAL both values, so this is a tripwire against accidents and buggy
workers, not access control against a malicious session holder. Second, 034's journal
requirement text says "when later implemented" — stale wording, not a gap: 052 already
requires journal_uuid NOT NULL on every materialization.

## 2. ABSURD queue internals — strong spine, two soft gates

Verified in `absurd_queue_spine.py` + `absurd_consume_one.py`: claim via
`FOR UPDATE SKIP LOCKED`, 5-minute lease, attempt_count+1 on claim, `dead_lettered`
on final attempt else `failed`, dead-letter rows with payload sha256, idempotency by
sha256(queue|workflow|job_kind|payload) with ON CONFLICT update. Contract validation
(`absurd_worker_contracts.py`) is fail-closed: missing contract table = blocker, queue
must have a row with status implemented/verified, job_kind must be in the contract's
list, the contract's script file must exist on disk. Rejection writes failed status +
event + dead letter without running the handler.

Soft gate 1 — **payload hygiene is lexical**. `gate_worker_payload_hygiene` serializes
the job-result payload to JSON text and scores it with decision_hygiene regexes
(evidence/planning/delay/support/boundary/outcome words add points; impulsive/scarcity/
risk words subtract), threshold 250, plus at least one structural hint key
(ok/status/outcome/...). A terse numeric payload fails; a wordy payload passes. The
gate measures whether the payload *sounds* evidenced, not whether it *is* evidenced.
Worse, the fallback regex copy embeds personal names (rowyn, kai) — single-operator
tuning inside a gate that judges machine payloads.

Soft gate 2 — **schema-version check fails open**. `validate_schema_contract_version`
returns PASS on any DB error and PASS when no compatibility-matrix row exists
("assume compatible"). The contract gate fails closed; the version gate fails open.
Both behaviors are documented in-code, so this is a design tension, not a bug — but
it is the one place where the fail-closed doctrine visibly bends.

## 3. RFC series — uniform template, mostly DRAFT, three flagships read

Statuses: RFC-000 ACTIVE, RFC-001 DRAFT-RFC, RFC-020 through RFC-200 DRAFT (23 files).
The series is a design corpus, not ratified law — except RFC-000, which organizes the
program and states its own correctness standard (inspect sources, name contradictions,
cite paths/URLs, state falsifiers, apply or queue the filesystem consequence, record a
receipt). The template holds across the series: §0 ABBA3^5 claim-discipline gate,
thesis, sources, contract/law, whole-system interaction, benefit, correctness argument,
falsifiers. Headings + statuses for all 25 are in this report's method note; full text
read for 000/001/010 only.

- **RFC-000 (ACTIVE)**: the thesis — LUCIDOTA as "local sovereign intelligence OS for
  hypersystemic work", valuable only if scripts behave like composable organs; failure
  mode named as scattering, name drift, unpromoted material, wrong authority gravity.
  Organization law maps authority to filesystem location (doctrine / RFCs / registries /
  schemas+scripts / ALGOS / receipts / runtime).
- **RFC-001 (DRAFT-RFC)**: the system thesis + its own falsifiers, checked against
  wave 1+2 evidence: (a) hidden model control flow — not found at spine level, models
  bounded at nodes; (b) workers must write truth directly — false, trigger blocks it;
  (c) evidence untraceable — false, custody + packet evidence CHECK; (d) organs lack
  executable evidence — false, membrane/percyphon/queue verified; (e) filesystem
  cannot be reorganized without destroying behavior — untested; (f) ontology is really
  ROOT-414 — false, GO-25 locked, ROOT-414 archived. Thesis survives its falsifiers
  on current evidence, with (e) open.
- **RFC-010 (DRAFT)**: the strongest single document in the pile. Slop defined as
  epistemic safety failure; 12 labels (VIBE, SLOP, FANTASY, REINVENTION, UNTRACED,
  DANGEROUS, AUTHORITY_LEAK, SECURITY_THEATER, OPERATIONAL_FRICTION, TERMINOLOGY_FOG,
  TEMPORAL_SLOP, CONTEXT_SLOP); proportionality law (strong gates only at
  materialization/external/destructive/privacy boundaries); reuse law (reinvent only
  for sovereignty, objective superiority, hard need, or explicit operator intent);
  terminology truth law (never present a local nickname as an established concept);
  size thresholds ~100/~500/~2000 LOC as smoke alarm, not fire; test-signal law
  (tiered tests; "14,000 working tests" is not impressive if low-signal);
  deterministic-first routing order (code > Dev Library > local model > cloud model).
  Its §9 verification commands reference scripts that all exist (checked: helper,
  rfc_program_check, spine_authority_checker, dev_library_scan, 4 test files — 8/8
  present). The preflight "script" doesn't exist as a file because preflight is SQL
  function 044 — not a gap.

Correction to wave 1: doc rot is selective, not systemic. The missing paths wave 1
listed (STATUS_LEDGER, CANONICAL_FINISHED_PRODUCT_MAP, blueprint pseudolaw,
SWARM_CURRENT_BRIEF, 02_RECORDS_OFFICE, 07_SURFACES) are still absent, but RFC-010's
own reference set is fully present. Two different shelves, two different states.

## 4. Rust core — present, real, and larger than the Python spine

`01_REPOS/claudecode/rust/`: 9 workspace crates (api, claw-cli, commands,
compat-harness, lsp, plugins, runtime, server, tools), 53 .rs files, 38,369 LOC
(excluding target/), workspace lints `unsafe_code = "forbid"`, clippy pedantic = warn.
This corrects wave 1's caveat in part: the Rust core exists and is substantial — it
was excluded from the pile only because the tree including target/ is 1.8 GB.
NOT verified: that it builds on this VM, or that it implements the spine (target/
fingerprints show it built on the source machine, Oct 10). A cargo build is wave 3.

## 5. Test execution — BLOCKED, not failed

This VM has no psql, no postgres library directory, and no importable psycopg. Every
contract/promotion/queue test needs a live Postgres; none can run here. Pure-Python
tests (ALGOS math, hygiene regexes) could run, but the tests that would prove the
spine cannot. What unblocks it: a Postgres server + DSNs (LUCIDOTA_GO_STATE_DSN /
LUCIDOTA_GO_STORAGE_DSN) or Zack pointing at the machine that holds the live DBs.

## Wave 2 verdict, updated
Wave 1's "amazing" stands and strengthens: the promotion chain is not doctrine prose,
it is 8 schemas + a helper + 2 materializers that handshake through exact session
strings, with dedupe, audit, and state machine. The new weak spots are precise and
small: a lexical hygiene gate judging machine payloads by their words, and a
fail-open version gate inside an otherwise fail-closed system. The RFC series is
honest about its own status (1 ACTIVE, 1 DRAFT-RFC, 23 DRAFT) and its flagships
survive their own falsifiers. What remains unproven is execution: no test has run
against a live DB from this pile, and no Rust build has run here.

## Wave 3 (remaining)
Full read of the other 22 RFCs; absurd-family internals beyond spine/contracts
(workers, river, chrono); test execution vs live DB (blocked, §5); cargo build of
the Rust core; scripts/ breadth survey beyond the absurd family.
