# Wave 3 (part 2) — remaining Krampus modules, organ registry, schema-apply truth, 3 RFCs full

Method: OPUS §14 remainder (CAROL through lucidota_core) read in full; OPUS §17 organ
registry summary, §16 + §20 schema apply orders read in full; RFC-060, RFC-170, RFC-180
read in full. NOT read in full: remaining 18 RFCs (020/030/040/050/070/080/090/100/110/
120/130/140/150/160/190/200 + 010 already full + 000/001 full), OPUS §22 session log
(headings only), OPUS §18 tinsel inventory (headings only). Rust build: blocked, see §6.

## 1. Remaining Krampus modules — status honesty varies by module
- **CAROL (stub, revival low)**: the name promises an amplification/distribution layer
  (SEO, backlinks, crawl acceleration); the only real artifact is an ORNAMENT signal
  pack (carol_pack.yaml: 10 signals, 4 clusters, 4 hypotheses, 5 questions). Name says
  one thing, artifact is another — the briefing says so itself. The pack itself is
  directly usable by ORNAMENT's loader.
- **SANTA (live, revival medium)**: 267-line Claude API chat wrapper personified as
  "Hector, the Resident Analyst" — session manifest injection, B930 memory enrichment
  (recall_findings + recall_all_decisions), SYNESIS Gate K calibration annotation.
  Closest analogue to a conversational Indy surface. Blockers: Anthropic SDK hardwired,
  Krampus DB schema, RUNS_DIR path absent in LUCIDOTA layout. (Ternary framing note
  from recovered design notes, not proof of deployment: -1 KRAMPUS adversarial/culling,
  0 VILLAGER dormant/baseline, +1 SANTA cooperative execution — SANTA-as-+1 fits.)
- **CHIMNEY (partial, revival high)**: 5-stage ETL (extract/transform/load/enrich/
  classify), checkpoint resume, per-stage retry, dry-run via in-memory SQLite, SHA-256
  dedup, clause-level PDF emitter, evidence_strength taxonomy (direct_admission →
  official_record → documentary → observed → circumstantial → inferred) already
  canonical in LUCIDOTA CLAUDE.md, HITL nudge loop (±1 ordinal at confidence ≥0.3),
  30-day freshness scoring, per-stage metrics JSON. Closest analogue to LUCIDOTA's ETL;
  main adaptation: replace direct DB writes with ABSURD staging.
- **ORNAMENT (live, revival medium)**: 75 signal packs + GLOBAL across 30 categories;
  32 BC regulatory packs; predatory clusters (vulture, displacement_actor, barnacle);
  spider_web cross-case bridge pack (maps to MISTLETOE/GO-25 EDGE); 11-gate pipeline;
  Wilson-score hypotheses with explicit uncertainty; calibration engine (hit/partial/
  miss/undersold/oversold grading); 699 tests (Mar 15). Note: ORNAMENT's 75 packs and
  GO's 75-term target are different 75s — do not conflate; a connection is possible
  (packs as term seeds) but not stated.
- **REGULATOR_ROUTER (live, revival high)**: 51 regulator plugins auto-discovered,
  6 escalation triggers, filing compliance checker, strict [EVID:...] citation lint
  (output aborts without citations — mirrors receipt-not-prose), 14 Jinja template
  dirs, HITL correction hooks, 21 tests. Briefing calls it the most directly
  revivable module; the citation lint is the single most LUCIDOTA-shaped feature in
  the Krampus set.
- **LUMP_OF_COAL (live, revival high)**: final-stage enforcement classifier — lever
  ledger (BCFSA/RTB/BCHRT/City, L1-L4), pressure/domino model, TRPP checker (2025
  Vancouver schedule), geographic scan, 3-tier readiness gate
  (PRELIMINARY/ACTIONABLE/FILING_READY), demand letters; composite 0-100 scorer, 5
  bands, 4 glow levels (SPOTLIGHT/FLASHLIGHT/CANDLE/EMBER); 378 tests. Its
  risk_aggregator self-labels as uncalibrated heuristic with calibration_status +
  estimate_type fields — unusually honest provenance metadata.
- **STOCKING_STUFFER (partial, revival medium)**: 6 output types (letter, BCFSA
  bundle, RTB package, dossier, intel brief, TRPP/bylaw report); EXPORT_ELIGIBLE gate
  blocks inferred-only evidence; exhibit labeling A..Z, AA..; timeline builder;
  submission_validator (min 2 files, 3 evidence items, no inferred-only packages,
  agency + target required); redact_pii Jinja filter; RAG with ChromaDB → keyword →
  template fallbacks.
- **PADDOCK (live, revival medium)**: 44+ tab Streamlit dashboard; portable pieces are
  graph_builder.py (pyvis, role colors, BFS drill-down, centrality sizing),
  helpers.py (correction audit table), _safe_render error-boundary tab pattern,
  style constants. Domain tabs not relevant; component patterns are.
- **lucidota_core (live, revival high)**: the kernel every Krampus module imports —
  unified SQLite+Postgres backend with type-compat matrix, ledger writer with SHA-256
  idempotent dedup + event bus + HITL hooks, deterministic ID primitives
  (fact_id = sha256(source|date|fact), entity_id = sha256(type|name)) that map 1:1
  onto GO-25 staging needs, CQRS commands + time_travel (get_state_at, diff_state),
  synthesis/ 6 cross-case modules, bayesian.py (573 lines), regulator registry,
  ontology bridge (pack-first config with hardcoded fallback). Friction: Windows
  paths, DSN naming, Anthropic dep, autonomous loop bypassing ABSURD.

## 2. Organ registry — 751 capabilities, 529 active, registry drift
§17: 751 organs across 7 shards — scripts 459, schema 151, streaming/ML 9,
percyphon/math 117, ingestion 9, Spencer signal bench 6, plus rollup. 529 classified
active. River governor live at 539 samples (fact, May 28). Live applied schemas
~30/122 named (001, 002, 004, 005, 007, 008, 009, 010, 014, 016, 017, 018, 019, 020×2,
021, 022, 039 partial, 122, 123). Drift note: registry scripts shard says 459, but
scripts/ holds 654 .py files in this export — the registry (May) covers ~70% of the
export's (October) script count. Either growth since May or a narrower registry
definition; either way the registry is not a census of the export.

## 3. Schema-apply truth — the backlog, with an order, and a missing audit
§16 + §20 agree on the apply order: 035 → 039 → 043 → 049 → (082/096/097/098) →
006 refresh → chrono wrappers → intake/custody bridges → storage layer in dependency
order (014 → 003 → 018 → 019 → 020 → 017 → 025 → 026 → 027 → 034 → 038 → 040 last,
after graph tables confirmed live). §20 adds: 003 CONFIRMED MISSING (survey/body-capture
dead without it); 020 prefix collision (two files share it, both needed, track as
020a/020b); 031 is zero-DDL (plan doc only, skip); confirmed-applied skip list is
only 001/002/004/005/007/008 + 016. The §20 audit's ground-truth document,
05_OUTPUTS/schema_audit_20260529.md, is ABSENT from this export (searched, not found)
— so the apply order survives but its evidence base does not travel with the pile.
Combined with §17: as of May 28-29, the ABSURD queue itself (035, absurd_queue_job)
was NOT in the live DB, nor the chrono ledger (025-027, temporal_claim missing),
nor promotion (034/044/052, packet missing), nor barriers (040/074). The wave-2
chain-verified-in-code qualifier now extends to the queue spine itself: designed
and implemented in code, not live as of last dated evidence.

## 4. RFC-060 (ABSURD) — full read
Dead letters as epistemic hygiene ("a failed parser... is evidence about the system.
Erasing that evidence makes the operator repeat mistakes"). State-machine law: a
process exiting zero is not completion if job/event/receipt/artifact disagree; a
crash is honest if lease expiry + attempt counts + dead-letter review record it.
Cites DURABLE_WORKFLOW_DECISION.json (ABSURD as current target, DBOS demoted to
provenance) — that file is ABSENT from this export (checked). Cites schema 082
(present). Falsifiers include "worker contract enforcement blocks necessary live
repair paths without a safe override" — and no override/break-glass path was found
in absurd_worker_contracts.py (grep: no override/bypass/emergency). The fail-closed
gate has no escape hatch; that falsifier is live tension, not hypothetical, if a
repair ever needs an uncontracted worker.

## 5. RFC-170 (ontology) — full read, and its storage claims check out
Contract: OBJECT/EVENT/EDGE collapse; GO terms classify, graph rows remember,
evidence refs justify, journals make mutation auditable. §4's storage claims were
verified against schema 016: approval CHECK (time_approved + approval_scope +
operator_uuid all required), evidence/proof-note CHECK (payload evidence_note or
proof_note non-empty), confidence_bps canonical set {0,2,4,6,10,50,69,150} — the
exact set percyphon snaps to (cross-confirmation: percyphon's BPS set comes from
016, not from percyphon itself). Also in 016: suuid 1..5000 (the Village's 5,000
souls), ternary_valency IN (1,0,-1). Cited files check: fidelity guard, staging
contract, promotion gate, schema 117, working_reality_record.py all present;
BOOKS/GO_ACTIVE_TERMS.json ABSENT from this export (BOOKS/ holds only
IO_ACTIVE_TERMS.json here) — the machine-readable term list the RFC leans on does
not travel with the pile. Falsifiers are precise and testable (ROOT-414 treated as
canonical; writes bypassing gates; CLAIM approved without evidence; softened labels
in promotion surfaces; GO too small even with payloads/layers).

## 6. RFC-180 (ABBA63) — full read, and it forbids the diagnostic misuse
Stance, verbatim from claim-state law: "high-abduction, high-honesty, low-ego,
low-unlabeled-certainty." Stack: hunch capture → evidence demand → hygiene scan →
regret/EV rank → reversibility bias → pivot acceptance → receipt. MUST NOT become:
therapy diagnosis engine, moral judge, reason to ignore operator intent, fake
friction, hidden mutation path, vibe word. That prohibition matters for wave 2's
hygiene-gate flag: the gate scores payloads (not people), so it does not violate
the letter — but the fallback regexes' personal names and risk/scarcity language
are exactly the kind of material this RFC says must never become diagnosis or
judgment. The gate is compliant in mechanism, suspicious in vocabulary.
Falsifier "decision hygiene is used as diagnosis or moral judgment" is the one to
watch; "ABBA63 remains only a phrase with no hooks" is partially true today (hooks
exist in decision_hygiene + regret_engine + GO separation, but no machine registry
for ABBA63 outputs yet — the RFC itself says so).

## 7. Rust build — blocked (split from reading work)
The Rust core build attempt could not complete on this VM because a required build
tool is missing here. No install, download, or environment change was attempted.
This is now tracked as its own blocked item; it does not block the reading waves.

## Wave 3 part 2 verdict
The Krampus archive is not a junk drawer — it is a second, older machine with its
own kernel (lucidota_core), its own ETL (CHIMNEY), its own output surfaces
(REGULATOR_ROUTER, STOCKING_STUFFER), and its own dashboard (PADDOCK), each with a
briefing-grade revival assessment. The most portable ideas are small and
unromantic: SHA-256 ID primitives, a citation lint that aborts output, an
EXPORT_ELIGIBLE strength gate, a 3-tier readiness gate, a correction audit table.
The biggest structural fact remains the applied-vs-designed gap: as of the last
dated evidence, the queue, the chrono ledger, the promotion pipeline, and the
barriers were all designed and coded but not live — and the audit document that
would prove otherwise is not in this pile.
