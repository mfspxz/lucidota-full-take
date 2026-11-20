# RFC-LUCIDOTA-CM-001 — Build Status: STOOD UP, RUNNING, RECEIPTED

Built 2026-10-25 evening PDT on Zackary Cameron's order: build it, enforce
graph, ledger, timestamps, recording, receipts, orchestrate models right,
prove the whole system is wired, show where files are saved and what each
organelle is doing, all with receipts or die.

## Claim ceiling (RFC section 11)

Certify no stronger claim than the scoped evidence supports. What is proven
here is the CM-001 implementation on its own toy fixtures and the RFC's own
examples — NOT a production proof, NOT a verified live system, NOT a claim
about the Cambridge paper or the live rs-router branch. Exceptions are listed
at the bottom and in `cm/out/audit.json`.

## Where files are saved

- RFC source (Drive-verified, 40,507 bytes, sha256
  `e63283ec1cfc4b43d7c68574205b5efec6afdc0f11be12373c549e3003462b97`):
  `~/workspace/rfc-cm-001/RFC-LUCIDOTA-CM-001-2026-10-25.md`
  Drive file `1ooY4iJsveyNajvP_ptTRxi1HU_KhgRyc`, modified
  2026-10-25 22:39:11 PDT, 441 lines, 12 work orders CM-WO-001..012,
  10 research references.
- Implementation (Rust, std + serde + sha2, offline build):
  `~/workspace/rfc-cm-001/cm/` — `Cargo.toml`, `src/lib.rs`,
  `src/types.rs`, `src/store.rs`, `src/analogy.rs`, `src/modes.rs`,
  `src/prove.rs`, `src/time.rs`, `src/nullmodel.rs`,
  `src/executor.rs`, `src/guard.rs`, `src/benchmark.rs`,
  `src/orchestration.rs`, `src/publish.rs`, `src/main.rs`,
  `tests/wo_acceptance.rs`.
- Proof outputs (regenerated every run, chain verified from GENESIS):
  `~/workspace/rfc-cm-001/cm/out/` — `graph.jsonl`, `receipts.jsonl`,
  `audit.json`, `negative-controls.json` (50), `benchmark.json`,
  `nullmodel.json`, `routes.json`, `contract-bundle.json`,
  `inventory.json` (32 entries).
- This status file: `~/workspace/rfc-cm-001/STATUS.md` (signed).
- Ledger: one summary entry in `~/ledger/ledger-0001.jsonl`
  (append-only, seq assigned by `ledger.py`), plus the crate-local
  receipt chain in `cm/out/receipts.jsonl`.

## How to run it (proof it is wired)

```
cd ~/workspace/rfc-cm-001/cm
export PATH="$HOME/.cargo/bin:$PATH"
cargo test --offline        # 7/7 acceptance tests
cargo run --offline         # full demo pipeline, prints audit.json
./target/debug/cm verify out  # graph_records=8 receipts=8 chain_ok=true
```

## Enforcement — on every mutation, not by convention

- Graph: every record appended to `graph.jsonl` with stable id, schema
  `lucidota.cm.v1`, content digest, actor, recorded_at (UTC, distinct
  from valid interval), lineage, independence group.
- Receipts: hash-chained (`receipt_n = sha256(prev || digest || time)`),
  fsynced, re-verified on disk by `cm verify out`. Demo run:
  8 records, 8 receipts, chain_ok=true, chain head
  `61fe2da6cf0071a8265e6ec6af0bf06dbca2e3d3fdb1fb258ee32f645c8b17ef`.
- Timestamps: recorded_at vs valid_from/valid_to kept distinct;
  bitemporal as-of queries reproduce past beliefs without rewriting them.
- Ledger: summary entry in the main append-only ledger (see above).
- Recording: every demo step writes an artifact under `cm/out/`;
  nothing is claimed without a file.

## Work orders — all 12, status

- CM-WO-001 typed substrate: DONE. Contradictory claims sharing one
  source combine to BOTH, never averaged; only CapabilityGrant authorizes.
- CM-WO-002 analogy matcher: DONE. Analogy A (membrane -> verifier) and
  B (ATC -> paid execution) both STRUCTURAL_MATCH, 4/4 relations observed;
  role-reversal rejected as InvalidMapping; lexical decoys yield hypotheses,
  never matches; deterministic reruns identical.
- CM-WO-003 ModeProjection API: DONE. 8 modes over one snapshot =
  diversity 8, independence 1 (one lineage, not eight confirmations);
  high-risk seeding always adds adversarial + temporal + deductive.
- CM-WO-004 PROVE verifier: DONE. Forged FORMALLY_VERIFIED (missing
  digests/verifier) fails; unexecuted test never marked passed;
  REPLICATED requires >= 2 lineages; auth-before-effect certifies at
  STRUCTURAL_MATCH on this evidence — no stronger.
- CM-WO-005 adversarial generator: DONE. 50 seeded, pinned negative
  controls (5 toy architectures x 10 mutations) in
  `negative-controls.json`; defective toys rejected in tests.
- CM-WO-006 cross-view/time: DONE. Belief recorded, later refutation
  supersedes it; as-of at belief time returns the belief, as-of at
  refutation time returns the refutation; original never deleted.
- CM-WO-007 null models: DONE. Degree/type-preserving shuffle baseline,
  200 trials, z-score reported as frequency only, never truth.
- CM-WO-008 effect boundary: DONE. Verified grant + reserve before
  execute = 1 provider call even across retry; unverified grant,
  overbudget, and no-reservation execute = 0 provider calls each.
- CM-WO-009 emotional/normative guard: DONE. Inferred affect cannot be
  asserted as measured fact; user statements are quotable facts about
  what was said; sensitive annotations excluded from public examples.
- CM-WO-010 benchmark: DONE. 20 toy cases: lexical 0.00 accuracy,
  1.00 false-transfer rate, 10 lineage errors; relational 1.00 / 0.00 / 0;
  hybrid 1.00 / 0.00 / 0; PROVE guard 1.00 / 0.00 / 0, at higher cost.
  Lexical baseline is token overlap, NOT embeddings — labelled as such.
- CM-WO-011 publishing: DONE. Contract bundle cross-links analogy ->
  graph claim -> capability contract -> rejected counterexample ->
  executable test (`contract-bundle.json`, complete=true).
- CM-WO-012 release/falsification audit: DONE, this file +
  `cm/out/audit.json`. No `implemented` claim without this run's output;
  no `verified` claim beyond the scoped tests above.

## Model orchestration — wired as router policy

Routes (`cm/out/routes.json`): generation -> DeepSeek first (paid
priority); critique -> Gemini via ai-router; volume -> Groq; compute-heavy
-> NVIDIA at quota; verification -> Muse (never delegated to the
generator). No live model call was made in this proof run — routes are
policy with receipts, not call logs. Live calls go through the existing
ai-router / provider skills with vault keys, and their receipts are
appended by the caller.

## What each organelle is doing (32 entries, full list in inventory.json)

Factory worktrees (presence + Rust file counts re-checked this turn;
verdicts are the recorded 2026-10-12 factory results, NOT re-run):

- city-infra-merkle-sign, city-infra-post-office, city-infra-build-notes:
  Positive, 7 Rust files each.
- city2-merkle-hook, city2-office-daemon, city2-notes-hook,
  city2-trust-audit: Positive, 7 Rust files each.
  city2-build-notes-demo: Positive, 3 Rust files.
- city3-memory-filter, city3-memory-conflict, city3-memory-verify:
  Positive, 7 Rust files each.
- city3-memory-folders: NEGATIVE, 7 Rust files — E0765 unterminated
  string, still stuck since 2026-10-12. This is the one red organelle.
- New in this build: cognitive-multiplex (this crate) — 12 modules,
  7 acceptance tests green, demo pipeline green.

Organelle library crates (`~/workspace/organelles/crates/`, 20 crates):
claim-reconciler, organelle-equivalence, organelle-host,
organelle-manifest, ref-common, ref-file-cas, ref-geo-point,
ref-hash-seal, ref-http-fetch, ref-json-validate, ref-kv-store,
ref-ledger-append, ref-model-call, ref-notify, ref-scrape-extract,
ref-text-transform, ref-time-oracle, surface-mcp, surface-rest,
surface-unix — all present on disk; their tests were NOT re-run this turn.

## Exceptions — what is NOT proven (do not upgrade these)

1. Cambridge design-by-analogy paper: full text unread; no content asserted.
2. Live rs-router branch spend-after-attempt: archived implementation
   only; live branch NOT verified.
3. Matcher enforces role/type/polarity; temporal order is enforced at
   executor + certificate assumptions, not yet inside the matcher.
4. Formal verification here is a bounded toy certificate
   (STRUCTURAL_MATCH), not a production proof.
5. No live model call in this proof run (see orchestration above).
6. Organelle statuses marked "recorded 2026-10-12" were not re-run this
   turn; only presence + file counts re-checked.
7. Workspace is not a git checkout (`git rev-parse` fails), so there is
   no commit pin for this build; the pin is the RFC sha256 + the
   receipt chain head + the signatures below.
