# Wave 2 addendum — OPUS_BRIEFING corrections + ALGOS count correction

## Correction 1: ALGOS is 96 files, not 94
The first analysis pass missed `ALGOS/evolved/GAUNTLET_SURVIVORS/` — two DARWIN HAMMER
gen-1 tournament survivors (born 2026-05-29): a Caputo-fractional × minimum-cost-tree
hybrid (255 LOC, verified implementation: Caputo weights + incremental contributions +
fractional_tree_cost + discrete derivative + demo) and a Hoeffding-tree × Gini hybrid
(260 LOC, verified: should_split + gini_gain + hybrid_split_decision + demo). Corrected
totals: 96 files, 16,806 lines, 90 unique + 6 distilled duplicates. The second hybrid
substantially duplicates the hand-curated hoeffding_gini_split.py — the tournament
independently rediscovered the same composition. ALGOS-ANALYSIS.md/.csv/analysis.jsonl
are corrected and re-signed; the correction note sits at the top of the report.

## Correction 2: wave 2's "promotion chain verified" needs its applied-vs-designed qualifier
`OPUS_BRIEFING.md` (1,028 lines; briefing snapshot 2026-05-29) states, in §8
"SCHEMA BACKLOG (critical)": ~92 of 122 schema files were UNAPPLIED at that time;
live DB = base band + schema 016 only. The promotion pipeline (034/044/052) and the
write barriers (040/074) were design on disk, and `graph_promotion_gate.py` blocks
`--materialize` intentionally until barriers are live. 18,627 graph-promotion
candidates were staged and waiting; nothing had been promoted to canon from the full
historical reingest run. Wave 2 verified the chain in code (schemas + helper +
materializers handshake correctly). Whether the chain was later applied to the live
DB is UNKNOWN from this pile — no later status document confirms it. The accurate
claim is: chain verified in code, application to live DB unproven as of the last
dated evidence (May 29).

## What OPUS_BRIEFING adds (sections read: §7 design-vs-reality, §8 backlog, §9 build goal, §11 must-fix list)
- **Bytewax→River**: dead (bare python3, not venv), then fixed 2026-05-29 — first run
  70 events dequeued, 70 River examples accepted, 1:1, cursor advanced, groups_updated=1
  on run 58f5d331. Known gap left open: no quality gate or schema validator between
  stream and learner.
- **Ouroboros bar (acceptance criterion)**: build is NOT done until INGEST-1 (KRAMPUSCHEWING
  backlog) + INGEST-2 (entire repo history) + INGEST-3 (Drive diff, needs OAuth) complete.
  "DB is truth; documents are a library, not proof of labor." ETL laws: ABSURD = durable
  queue + custody; PocketFlow = intra-job microflow only; no `ingested=true`; only 4
  materializers write graph truth; per-artifact-type decision trees.
- **Must-fix list highlights** (May 29; current status of each UNKNOWN unless noted):
  GO/CO ID @26-@50 collision in term_registry; model stack silent failure (`>/dev/null
  2>&1 || true` in the claw launcher); CUDA errors swallowed via Ollama LD_LIBRARY_PATH;
  Ternary/FairyFuse backend STUB_BACKEND_NOT_WIRED (corroborates the wave-1 ternary stub
  flag); cryptographic witness chain for ABSURD job provenance NOT built (queued→leased→
  running→succeeded/failed/dead_lettered hash chain was still to-do); CLAW fork not yet
  on command surface for CEP/kernel/ABSURD; Indy judgment CSV empty except header
  (LoRA cartridges are queued datasets, not trained adapters); Job Fair Allocator file
  missing; git history 1.6G CAS blob (use sanitized mirror branch for push).
- **Krampus corpus (§10)**: active BC tenancy dispute corpus — RTB910237063, 5490 Ash
  Street, 4265 Slocan Kai, BCFSA complaints (Cheung 2026-03-30, Corrado 2026-03-09),
  demand package, tenancy agreement, addenda; plus journalism corpus, chat dumps,
  operator documents going back years. Indy role modes for it: FRAUD_EXAMINER,
  LEGAL_CLERK, OSINT_ANALYST, EVIDENCE_VAULT — companion/synthesis/candidate only,
  operator decides legal/safety/publication/contact.
- **Briefing structure for wave 3**: §1-6 machine/hardware/model-registry/routing/GO-25/
  two-DBs-to-one (KANT69 target); §13 OPUS build plan; §14 Krampus modules
  (TINSEL, DRE, MISTLETOE, CAROL, SANTA, CHIMNEY, ORNAMENT, REGULATOR_ROUTER,
  LUMP_OF_COAL, STOCKING_STUFFER, PADDOCK, lucidota_core); §15 + §23 Percyphon doctrine
  (12 fixed core mask slots, trinary route state, hash algebra, FUNGIBLE ontology).
  These sections are surveyed (headings), not yet read — wave 3.

## Net effect on the verdicts
Wave 1's "amazing" (doctrine) and wave 2's "verified in code" both stand. What this
addendum changes is the liveness claim: as of the last dated evidence, the most
load-bearing machinery — the promotion pipeline and write barriers — was designed,
tested in code, and NOT YET LIVE, with 18,627 candidates queued behind it. Any claim
that the live system enforces the doctrine needs a post-May-29 application receipt,
which this pile does not contain.
