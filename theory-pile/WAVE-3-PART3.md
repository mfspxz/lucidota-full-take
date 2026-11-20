# WAVE 3, PART 3 — 8 more RFCs in full, OPUS §18 + §22, Darwin Hammer receipts

Date: 2026-10-26, America/Vancouver. Author: Muse (wave worker, main agent).
Status: PARTIAL by the standing done-means-read rule — see §0 for the exact unread list.
All RFC texts below were read in full (muse.read, whole file), not sampled.
OPUS_BRIEFING.md §18 (lines 656–685) and §22 (lines 883–1028, to EOF) read in full.
Cite-presence checks below ran against the diogenes source tree
(`~/workspace/remote-repos/diogenes`), existence only unless stated.

## 0. COUNT CORRECTION + UNREAD LIST (read this first)

- The RFC series is **22 files**, not 25. Wave 2's "25 headings/statuses" was wrong:
  the RFCS/ directory holds 22 RFC-*.md files (000, 001, 010, 020–200 by tens)
  plus README.md, a registry JSON, GOAL_COMPLETION_AUDIT.md,
  GOAL_REQUIREMENT_MATRIX.md, and SOURCES.md. 22 is the directory listing; it wins.
- Full-read after this part: **14 of 22** — 000, 001, 010, 020, 030, 040, 050, 060,
  070, 080, 090, 100, 170, 180.
- **NOT yet read in full (8): 110, 120, 130, 140, 150, 160, 190, 200.**
  Thesis+falsifiers for all 22 were extracted in wave 2; only these 8 lack a full read.
- OPUS_BRIEFING.md appended §§14–18 (lines 686–772) are still NOT read.
  Everything else in the briefing (§§1–17, §18, §19 heads, §20, §21 heads, §22, §23)
  has now been read at least at section level; §19/§21 detail and appended
  §§14–18 remain the last unread briefing spans.

## 1. RFC-020 MAIN SPINE — the doctrine's thesis statement

- Thesis: the spine is "durable, authority-gated execution" from intent/artifact to
  receipt-backed candidate and optional materialization. "The spine is correct
  when it is boring" (intent → envelope → ABSURD/Postgres order → bounded worker
  → receipt/event/dead letter → candidate → authority mapping → promotion gate
  → optional operator-confirmed materialization → review/export/status).
- Correctness, stated narrowly and honestly: NOT "the graph is always right" but
  "the spine makes wrongness findable" — a bad claim must be traceable to source
  artifact, parser/model/template/workflow, the authority rule that allowed it,
  and the receipt that records it. That is the strongest single correctness claim
  in the whole RFC series so far, and it is falsifiable.
- Mutation classes (8): read_only, receipt_only, custody_writer, queue_writer,
  candidate_writer, authority_gate, materializer, external_effect. Default for an
  undeclared component is read-only; a model has no materialization authority by
  default; a worker has no canonical graph authority by default.
- Materialization requires 7 things: evidence refs, authority class, preflight,
  command envelope (when confirmation required), guarded helper path, journal
  append, materialization receipt — matches the wave-2 SQL verification exactly.
- Falsifiers include "model calls must control routing invisibly for the system
  to function." Live inversion, from briefing §16: the gap is not invisible model
  control but the ABSENCE of a unified routing kernel (only a 116-line receipt
  stub). Routing today = queue contracts + governors + percyphon + bandit, i.e.
  distributed and inspectable, not centrally intelligent. The falsifier survives
  but the interesting failure mode is the opposite one: no router, not a hidden one.
- Cites present: spine_authority_checker.py YES, graph_promotion_gate.py YES,
  ACTIVE_SPEC/02 + 05 YES, 035_absurd_queue_spine.sql YES.
  Cites absent as named: 00_PROJECT_BRAIN/spine_authority_registry.json NO —
  the checker script exists and may carry the classes inline; that is UNVERIFIED,
  not a proven gap. OFFICIAL_ONTOLOGY.json not checked this turn.

## 2. RFC-030 FULL ETL — custody-first as a correction to an observed failure

- Thesis: "raw storage first, derived compute later, expensive cognition queued,
  and every failure represented as a record." Explicitly NOT speculative: it is a
  correction to the failure chain recorded in LIVE_INGEST_NOTES.md — a synchronous
  heroic mega-pipeline that jammed raw ingest with River, MinHash, graph
  promotion, autovacuum/checkpoint pressure, and dashboard confusion.
- Hot lane MUST stay boring: quarantine screen, hash/CAS, MIME classification,
  stable metadata, cheap extraction, componentization, queue insertion, receipts.
  Slow lane MAY be adaptive: OCR, Whisper, embeddings, GLiNER, River, MinHash,
  promotion review, model repair, synthesis. "The slow lane cannot hold the hot
  lane hostage" — the best one-line form of the doctrine.
- Rust/Python split: Rust SHOULD own stable high-volume work (walking, hashing,
  CAS locking, archive expansion, extraction, row-level failure recording,
  JSONL/COPY output, enqueueing); Python SHOULD own wet-clay adaptive work.
  Guardrail: stable Python lanes need a Rust-port candidacy decision or a
  keep-Python rationale, and "a future Rust hot path only wins if it produces
  the same or better custody receipts, not merely because Rust is faster."
  Python KORPUS stays valid until a side-by-side receipt proves replacement.
- VERDICT on the Rust leg from this pile: UNVERIFIABLE. RFC-030 cites
  `01_REPOS/lucidota_etl/README.md`; the source tree's 01_REPOS/ holds only
  README.md, claudecode/, llama.cpp/, needle/ — no lucidota_etl. The Rust ETL
  candidate lives in a repo that is not vendored here. Python KORPUS is the only
  proven ETL path in this pile.
- Cites present: korpus_krampii.py YES, LIVE_INGEST_NOTES.md YES,
  023_etl_pipeline.sql YES, 019_korpus_krampii.sql YES.

## 3. RFC-040 DEV LIBRARY — the library is an access layer, not authority

- Thesis: reuse must be faster than reinvention, but "indexed artifacts are parts,
  references, experiments, labs, corpses, or candidates. They are not production
  truth merely because they are findable."
- Classification law (10 classes): sovereign_original, reference_material,
  sandbox_experiment, reusable_prior, active_runtime, legacy_compatibility,
  paused_lab, corpse_preserved_for_hashes, external_repo, generated_receipt.
  "Unclassified artifacts may exist during discovery. They MUST NOT gain
  production authority by accident."
- Promotion path: indexed → candidate → copied/adapted into a production lane →
  component contract → tests/checks/receipts → runtime registration only if
  needed. The original stays preserved unless the operator names it for mutation.
- Operational rule: "search first, then write" — a search hit is an obligation to
  CONSIDER reuse, not an order to use it; a rejected reuse should say why.
  This is the anti-reinvention gate that makes TICKLETRUNK a tool instead of a
  museum. The rename posture is also sane: the old vibe-name stays as
  compatibility until a mechanical, receipt-backed rename is safe; stability
  beats performative renaming.
- Cites present: dev_library_scan.py YES, tickletrunk_scan.py YES,
  ACTIVE_SPEC/04_DEV_LIBRARY_REUSE_LAW.md YES, TICKLETRUNK.json YES (in pile).
  This RFC's cite set is the cleanest of the eight.

## 4. RFC-050 DIOGENES KERNEL — authority is orthogonal to usefulness

- Thesis: the kernel is not a daemon but "the authority organ": command envelopes,
  control packets, permission boundaries, receipts, proof custody, promotion
  guardrails. "Permission must be represented as a packet, authority class,
  operator confirmation, or policy row that later workers can inspect" — a shell
  command working, a model suggesting a fix, a queue row existing, or a human
  being impatient are NOT permission.
- Control packets (kernel_control_packet.py) require: lane, valid action,
  authorized_by, domain-separated hash, optional previous packet hash, optional
  expiry. Invalid/expired packets fail verification. The organ is the contract
  across packet hashing, authorization enforcement, proof custody, and the graph
  gate — "not a mascot daemon."
- Key distinction, stated twice because it matters: byte custody ("these bytes
  existed and were stored") is NOT graph promotion ("this claim/relation is
  allowed to enter memory under this evidence and authority"). Mixing them is
  authority leakage. This is the same cut as wave 2's proof-vs-truth split, now
  with an enforcement mechanism attached.
- Falsifiers include "receipt/control-packet hashes are not checked by workers"
  and "graph materialization bypasses the gate in normal operation" — both are
  testable against code, and neither was tested this turn (existence only).
  The falsifiers are good; the testing is still owed.
- Cites present: kernel_control_packet.py, spine_kernel_authorization.py,
  spine_authority_checker.py, proof_kernel.py, graph_promotion_gate.py — all YES.
  spine_authority_registry.json NO (same caveat as RFC-020).

## 5. RFC-070 KRAMPUS/KORPUS — mechanical ingestion, no LLM in the loop

- Thesis: KORPUS is "the ported, repo-native core of the Krampus Express idea:
  reclaim the jungle by hashing, locking, deduplicating, componentizing, routing,
  and indexing artifacts before any interpretive layer gets to tell stories."
  Pipeline: path → hash → CAS/occurrence → file object → component → entity/
  concept candidate → GO routing/tags/minhash/embedding status → ABSURD event
  or derived queue → promotion candidate, never automatic truth.
- korpus_krampii.py states its own workflow as scan → SHA-256 → UUID → CAS lock →
  exact dedupe → componentize → extraction → GO routing → Postgres → ABSURD
  event, with "No LLM calls." The derived-compute queue (020) "explicitly says
  raw evidence ingest must not depend on the queue draining" — the same
  hot/slow decoupling as RFC-030, now in schema.
- What KORPUS is NOT is enforced by filesystem exile, not just prose: Ahoy now
  belongs under /home/mfspx/BOARD_GAMES/AHOY/, ROOT-414 under
  /home/mfspx/Documents/ROOT_414/. "KORPUS may reference external archives as
  evidence or historical material; it must not let them become active repo
  gravity again." Exile-as-architecture is a real pattern, and it is why the
  export's tree is clean of both.
- Falsifier worth stealing for any ingest system: "component IDs are unstable
  across repeat ingest of identical content." Content-addressed identity is the
  whole game; if IDs wobble, custody is theater.
- Cites present: korpus_krampii.py YES, spine_krampus_worker.py YES,
  019 YES, 020 YES, ACTIVE_SPEC 02/03/05 YES.

## 6. RFC-080 LOCAL LLM FABRIC — hardware truth, advisory-only governors

- Thesis: "sovereignty without fantasy." The registry truth is a 4GB GTX 1650
  with llama.cpp/Ollama, GGUF inventory, and "explicit rejection of unbounded
  4GB inference claims." Correct behavior: route work, quantize expectations,
  swap/advise slots, preserve receipts — "not by pretending the hardware is a
  datacenter."
- Fabric law (4): hardware truth first (GPU existence ≠ feasible resident
  inference; VRAM budget, model size, context, batch, adapter headroom explicit);
  advisory planning before allocation (governors/schedulers plan/score/defer/
  receipt; they must NOT silently import/load weights as a side effect of policy
  checks); local-first sovereignty (remote downloads/services need explicit
  operator acceptance + provenance); draft-only output (model text is candidate
  synthesis unless a downstream gate promotes it).
- The governor (lucidota_model_governor.py) and VRAM scheduler
  (model_vram_scheduler.py, ALGOS's largest file at 721 LOC) are advisory-only:
  they observe hardware/registry and write receipts rather than importing
  weights. The scheduler's dual-engine plan (CPU FairyFuse-style smoothing +
  GPU Q4 DeepSeek/Mamba synthesis/cache lanes) is explicitly "reasoned about
  separately" — the backends may change; the required property is explicit
  residency, memory pressure, adapter swapping, outbound status. This is the
  honest version of the endpoint_circuit_breaker lane split found in ALGOS.
- Falsifier that bites: "model policy checks load weights or allocate VRAM as
  hidden side effects." Advisory-only is a behavior claim about code, testable
  by import-tracing the governor/scheduler; not tested this turn.
- Cites present: gpu_model_runtime_registry.json YES, lucidota_model_governor.py
  YES. (model_vram_scheduler.py is in ALGOS, analyzed in the algos pass.)

## 7. RFC-090 PERCYPHONAI — contract survives, implementation description is STALE

- Thesis: "not every AI teammate behavior should cost a model call." Percyphon
  creates stable procedural entity masks and fluid slots with deterministic
  integer/hash logic — "a cheap identity lattice" for roles, villagers,
  witnesses, scribes, routing surfaces, without VRAM and without pretending
  generated masks are facts. `zero_vram: True` is "the central design clue."
- Contract (good, and it holds): may generate slot names/aliases/personas/
  UUID-like IDs/fluid refs; may use telemetry-like ratios for offsets; may route,
  label, stage, present; must NOT claim a generated slot is an external person,
  must NOT write canonical graph facts without separate evidence+authority,
  must NOT require model weights.
- **STALE — read the RFC against the exported code, not the RFC's own §1/§6:**
  the RFC says "12 stable procedural slots plus configurable fluid slots" and
  "Slot names and UUID-like values are generated from SHA-256 of the seed/index,"
  importing hashlib/json/dataclasses/typing, no model libraries. The exported
  percyphon.py (Oct 10 tree) is 128 slots (28 fixed + 100 fluid), xxHash128, a
  procedural_entity_generator with fluid_slots=100 default, villager_scaffold,
  a matrix generator, AND scaffold_log_entry INSERTs into a Postgres table the
  May briefing said did not exist. The RFC describes the MAY implementation;
  the export is a later rewrite. The contract (scaffold ≠ truth, zero-VRAM)
  survives; the implementation description does not. Any citation of RFC-090
  must carry this qualifier.
- §9 hunch record: runtime binding
  `04_RUNTIME/indy_percyphon_hunch_subtleknife_binding.json` — file is ABSENT
  from the source tree (NO). The binding is aspirational in the RFC, not a
  verified artifact. Scaffold authority only; hunches still need evidence paths;
  every autonomous cut must point to a receipt/log seal.
- The RFC's own falsifiers now double as the drift detector: "generated
  identities are treated as real-world facts" and "downstream systems cannot
  tell Percyphon scaffolding apart from sourced evidence" — the hygiene gate's
  personal-name vocabulary (rowyn, kai) and the scaffold_log DB writes are
  exactly where those falsifiers would trip. Test them, don't just list them.

## 8. RFC-100 ARTIFACT TEMPLATES — the trust boundary is the renderer

- Thesis: artifacts (reports, case packets, bundles, letters, briefs, exports)
  "must be generated from bounded context and evidence refs, not free-prose
  fog." The template organ is intentionally tiny: variable interpolation, simple
  loops, no expression engine, no network calls, no model calls, render
  receipts. "A good artifact is beautiful and useful, but its skeleton must be
  inspectable."
- Artifact contract: type, context input path/JSON, evidence refs, model
  involvement state, output path, context hash, output hash, receipt path,
  export/secret-scan state when leaving the local system. "A generated artifact
  is not correct because it sounds right. It is correct when the source refs,
  render context, generated bytes, and export checks can be inspected."
  This report's own signing + manifest practice is an instance of the contract.
- template_contract.py: deterministic Jinja-like renderer, `model_calls_performed:
  False`; case_packet_compiler.py builds from custody/parse/timeline/staging/
  graph-candidate refs, not summaries; export_bundle.py blocks on secret-scan
  failure and verifies hashes. Existence verified this turn (all three YES);
  behavior claims not re-read this turn.
- Falsifier that generalizes: "templates become general code execution engines."
  A tiny renderer that grows an expression engine has crossed the trust
  boundary it was built to enforce. Watch the template organ's feature count
  the way RFC-010 watches LOC.

## 9. OPUS §18 TINSEL INVENTORY — the numbers, and what is NOT in the pile

- Canonical count: **52 TIN_*.py** in the flat directory (58 total .py including
  aliases, test files, infrastructure). Numbering anomalies: gaps 004/005/006
  missing; **10 collision pairs at TIN_026–TIN_035** (two files per slot);
  one lowercase alias (tin001_bcfsa.py), one test file (tin_test_strr_auth.py).
  Collisions are "cleanup items before ABSURD revival, not hard blockers."
- Official-record tier, revive first (9): BCFSA, OrgBook, LTSA, CanLII, Van
  BizLicence, BC Assessment, Corps Canada, BC Geocoder, BC Gazette.
  Market subfleet MKT-001–008 (market/ subdir): SEC EDGAR, Form 4, 13F, FTD,
  dark-pool feeds — mostly no-auth, direct feed into lucidota_core/market
  dual-stream scoring.
- Last live run (2026-03-10 ally_scrape batch): 127 allies processed (89
  persons, 38 companies), 815 facts ingested, 838 seconds. Only 3 scrapers
  produced facts: Reddit 494, OrgBook 165, Van BizLicence 156. Seven returned
  0 facts: BCFSA, LinkedIn, Facebook, CanLII, OpenCorporates, Google Places —
  "likely anti-scraping, login gates, or missing API keys." And the quiet
  killer: **scraper_state.json = {} (empty) — no persistent checkpoint state
  survived.** A scraper fleet with no checkpoint memory re-scrapes or loses
  its place every run; that is a durability gap, not a scraper gap.
- **TINSEL sources are NOT in this pile.** A find for TIN_*.py / *tinsel* across
  the diogenes source tree returns nothing. Wave-3-part2's Krampus module
  assessments are therefore briefing-grade descriptions, not code-verified
  findings — except where export code corroborates (ALGOS mistletoe_graph.py as
  the MISTLETOE port; percyphon.py; the schema/worker code). Say so in any
  citation: the modules are described by the briefing; their bodies live on the
  source machine or in archives not exported here.
- Revival sequence per briefing: dedupe collision pairs first; wire
  ScraperResult envelope to ABSURD queue job_kinds via scraper_registry.py;
  map schedule.json frequencies to ABSURD scheduler intervals; official-record
  scrapers first (no auth), social/platform scrapers after API-key review.
  Sound order. Note the earlier memory note (2026-10-06): GOAL_LOG says 52
  inventoried May 29, briefing says 58+ — reconciled: 52 canonical + 6
  alias/test/infra = 58 total. The "140+ scrapers" figure is a historical
  target, not an inventory.

## 10. OPUS §22 SESSION LOG (2026-05-29, Sonnet 4.6 pre-Opus session)

- Repo fixes applied that session: STATUS_LEDGER --check already PASS;
  percyphon.py truncation already compiles cleanly ("prior session fixed it" —
  this RESOLVES part of the wave-3-part2 drift note: the briefing §23 "truncated"
  claim predates the fix; the session log is newer than §23 on this point.
  The slot-count/hash drift (100→128, SHA→xxHash) is a separate, later rewrite
  and is NOT resolved by this);
  Bytewax bare `python3` → `sys.executable` FIXED in 5 files (absurd_river_worker,
  legacy/dbos_river_worker, legacy/runtime_status_ledger_updater,
  legacy/chrono_service_health_recorder, legacy/daemon_supervision_preflight);
  59 failing tests from RFC/doc-authority drift: 43/43 pass on the 10 targeted
  files — "governance drift was already resolved." Canonical graph write
  scanner: PASS, 0 violations.
- 19 new ALGOS files filed 2026-05-29 (all compile + smoke-test): Batch 1 frontier
  math — kan, state_space_duality (Mamba-2/SSD, sequential↔parallel duality at
  4.44e-16 machine ε), liquid_time_constant (LTC/worm brain, ODE-driven τ_sys),
  diffusion_forcing (per-token noise, causal t_seq sampler); Batch 2 graph/
  physics/signal — ollivier_ricci_curvature (W1 transport bottlenecks),
  caputo_fractional (power-law memory kernel), geometric_product (Clifford,
  ab = a·b + a∧b), koopman_operator (DMD, train MSE 0.017), tropical_maxplus
  (ReLU nets = tropical rational functions, exact), path_signature
  (time-reparametrization invariant), sheaf_cohomology (δ(s)=0 ↔ global
  consistency, pinpoints contradictions); Batch 3 learning/memory/biology —
  ttt_linear, rectified_flow (Euler straightness 0.9999), variational_free_energy
  (active inference), dense_associative_memory (softmax attention ≡ Hopfield
  retrieval at 1.67e-16 — "not metaphor"), rlct_grokking, dendritic_compartment,
  fractional_hdc (cleanup roundtrip 1.0000), jepa_energy (E=0 when abstract
  representations align). Plus 4 promoted from pypeline/math/: bayes_claim_kernel,
  epistemic_certainty, model_vram_scheduler, model_pool. **Seed pool after the
  batch: 80 files.** The algos pass counted 96 in October — the pool grew by 16
  between May 29 and Oct 10. All 19 batch files are present in the October
  analysis; the growth is consistent, not a recount artifact.
- 4 live diagnostic scripts wired to real data, ALL PRESENT in the export:
  absurd_queue_ricci_bottleneck.py (curvature on the ABSURD job graph),
  staging_sheaf_consistency.py (contradictions in the 18,627 staged candidates),
  telemetry_path_signature.py (hw_telemetry.jsonl → invariant features),
  koopman_queue_forecast.py (linearize queue chaos, forecast 10 steps).
  These are the ALGOS-on-his-data pattern in miniature: new math immediately
  pointed at the live queue. Their outputs are not in the pile — the wiring is
  verified, the runs are not.
- Architectural synthesis (the session's design claim): LTC replaces the hard
  fast/slow lane gate (τ_sys is input-complexity-driven: simple evidence fast,
  ambiguous/contradictory evidence slow — "continuous and learned, not binary");
  3-body Ternary Mamba tracks belief across TRUE/UNKNOWN/FALSE with cross-coupling
  γ and Free-Energy surprise minimization, "you can watch a belief transition
  before the output changes" via the dominant Koopman eigenvalue; KAN over the
  GO-25 graph learns lens functions (Φ_0 temporal distance, Φ_1 semantic
  similarity) on a FIXED graph topology; Diffusion Forcing plans work orders
  (completed steps t=0 clean, future steps t=T noisy); Dense Associative Memory
  = Attention exactly, so any attention layer can be replaced with a Hopfield
  retrieval call and "memory capacity becomes explicit." This is a governor
  architecture made of four May-29 algos slotted into existing organs with "no
  new infrastructure needed." It is a design claim, not a deployed system —
  none of the four is shown wired as the governor in the export.
- MATHS/ contains ONLY test files; 03_VAULT/drive_pull/maths/ holds only an
  import manifest of a FAILED GDrive pull; PYPELINE/MATHS and PYPELINE/MATHS_CORE
  on Drive were NOT pulled (connector listed them empty). **Those folders hold
  unknown additional algorithms.** This is the pile's standing unknown-algos
  item: the Drive maths folders were never retrieved, and pulling them needs
  re-authentication. It echoes the standing entire-ingest order.
- Status going into Opus: targeted tests 43/43, STATUS_LEDGER PASS, scanner 0
  violations, Bytewax fixed, percyphon compiles, seed pool 80, Darwin Hammer
  RUNNING gen1, schema backlog ~92/122 unapplied, 18,627 staged candidates
  waiting on write-barrier schemas, **canon graph: 2 items, 0 edges,
  0 materializations.** The promotion machinery — the most verified code in
  this whole wave — guards a graph with two items in it. That is the honest
  scale of the May-29 system: enormous staging, enormous machinery, nearly
  empty canon. The machine was built before it had anything to protect.

## 11. DARWIN HAMMER — paused, not finished; lineage beats the survivor files

- PAUSED.json (2026-05-30T00:04:55Z): **12,514 total survivors** — gen1 170,
  gen2 388, gen3 912, gen4 1,823, gen5 3,044, gen6 3,819, gen7 2,358. Target was
  69,000; the tournament stopped at ~18% of target, "Paused for gauntlet + tard
  hunter analysis pass. DB intact. Resume anytime." Resume command recorded:
  `python3 scripts/darwin_hammer_tournament.py --target 69000 --rounds 9999`.
- lineage.jsonl: 12,516 lines (12,514 survivors + header-ish variance of 2 —
  first/last lines checked: gen1 ternary_router×ssim hybrids at match 1,
  gen6 nested hybrids at match 5,798; the last born timestamp equals the pause
  timestamp). The lineage file is the tournament's real receipt: it names
  parents, match, survivor index, and birth time per line.
- What is NOT in the export: the genN/ survivor .py files (only 2
  GAUNTLET_SURVIVORS files, the May-29 gen-1 pair from the algos pass),
  and darwin.db itself — despite "DB intact," the DB lives on the source
  machine, not here. tournament_stats.json is stale relative to PAUSED.json
  (5,558 survivors, 3 rounds, started 2026-05-29T23:26:08Z) — a mid-run
  checkpoint, not the final count. PAUSED.json wins.
- The two exported GAUNTLET_SURVIVORS (caputo_fractional × minimum_cost_tree,
  hoeffding_tree × gini) are gen-1 tournament products that survived into the
  October tree while 12,512 other survivors' files did not. Selection or
  accident — the export does not say. Do not present the 2 files as "the
  tournament output"; they are 2 of 12,514, and the tournament's own ledger
  says so.

## 12. GOOD / AMAZING verdicts for this batch

- AMAZING: RFC-020's "wrongness findable" correctness frame (§1) — the narrowest,
  most defensible claim in the series, and it reframes the whole machine as a
  debugging instrument for its own beliefs. RFC-030's custody-first as a
  correction to a NAMED observed failure (§2), with the failure chain on record.
  RFC-050's authority ⊥ usefulness cut (§4) — "a model output can be useful but
  unauthorized" is the sentence the entire immune system hangs on.
- GOOD: RFC-040's classification law + search-first rule (§3); RFC-080's
  hardware-truth law + advisory-only governors (§6); RFC-100's tiny renderer as
  a trust boundary (§8); RFC-070's derived-queue-must-not-block-ingest rule
  (§5); the May-29 session's four-algo governor synthesis (§10) as a design —
  LTC + ternary Mamba + KAN lenses + Diffusion Forcing is a coherent governor
  with no new infrastructure, even unbuilt.
- WEAK / STALE (carry as qualifiers, not dismissals): RFC-090's implementation
  description is May-frozen (12 slots/SHA-256 vs 128/xxHash128 + DB writes);
  RFC-030's Rust leg is unverifiable from this tree (lucidota_etl absent);
  spine_authority_registry.json and the §9 hunch-binding JSON are absent as
  cited; TINSEL/Krampus module bodies are absent from the pile (briefing-grade
  only); the canon graph held 2 items against 18,627 staged on May 29; the
  Darwin tournament paused at 18% of target with its DB off-pile; Drive
  PYPELINE/MATHS folders were never pulled — unknown algos remain.
- The through-line of all three wave-3 parts: the doctrine is strongest where
  it names its own failure modes (wrongness findable, custody before meaning,
  authority before usefulness, tiny renderers, advisory governors) and weakest
  wherever a document describes code that has since been rewritten (Percyphon,
  the briefing's percyphon section, the RFC-090 slot counts). The docs rot
  exactly at the seams where the code moved fastest. That is a property of a
  live-coding system, not a scandal — but citations must carry dates.
