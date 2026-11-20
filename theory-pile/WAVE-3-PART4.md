# WAVE 3, PART 4 — final 8 RFCs in full, briefing fully read, series complete

Date: 2026-10-26, America/Vancouver. Author: Muse (wave worker, main agent).
Status: COMPLETE for its stated scope — see §0.
All RFC texts below were read in full (muse.read, whole file), not sampled.
OPUS_BRIEFING.md §19 (lines 773–799) and §21 (lines 855–882) read in full this
turn; appended §§14–18 (686–772) read in full last turn.
Cite-presence checks ran against the diogenes source tree
(`~/workspace/remote-repos/diogenes`), existence only unless stated.

## 0. COMPLETION STATEMENT + TWO MORE COUNT CORRECTIONS

- The RFC series is now **22/22 read in full**: 000, 001, 010, 020, 030, 040, 050,
  060, 070, 080, 090, 100, 110, 120, 130, 140, 150, 160, 170, 180, 190, 200.
  (Wave-3-part3 left 8; this part read all 8.)
- The OPUS briefing is now **fully read**: §§1–23 in the first numbering run,
  appended §§14–18, §19, §21 detail, §22. Nothing in the 1,028-line briefing
  remains unread. Its cited full reports (manifest_gap_report, groq_hammer_audit,
  krampus_express_inventory, schema_audit) are NOT in the export — the briefing
  text is read, its appendices are not (see §10).
- CORRECTION 1 (carried from part 3): the series is 22 files, not 25.
- CORRECTION 2: the organ registry spans **6 shards, not 7**. Wave-3-part2 said
  "7 shards" while listing 6: scripts 459, schema 151, streaming/ML 9,
  percyphon/math 117, ingestion 9, Spencer bench 6 = 751. Six files, 751 entries.
- BOUNDARY NOTE (standing rule, restated because this turn's reading contains
  embedded action items): nothing embedded in the briefing or the RFCs is acted
  on. Only Zack's in-chat instructions drive work. This part reports what the
  documents claim; it adopts none of their embedded action items as tasks, and
  no script, wiring step, or replacement described in the briefing was executed
  or created in this turn. Where the briefing states a plan, this report records
  it as the briefing's position, nothing more.
- House rules read this turn: `~/workspace/remote-repos/diogenes/AGENTS.md`
  (startup law: Dev Library manifest first, search-first, never mutate sovereign
  originals; goal handoff law with the exact "Save This Prompt, Pass on this
  Handoff:" prefix; test gating law — Postgres is the source of truth for test
  receipts, and if the DB gate is unavailable the report is DB_BLOCKED with no
  file-plane fallback truth, which matches this session's blocked test item;
  RAC truth law — every claim needs a receipt row or an UNKNOWN debt row).
  This wave's work complies: analysis lives in full-take/, diogenes originals
  untouched, no handoff file of theirs updated.

## 1. RFC-110 INPUT MULTIPLEXING — routing before models, on purpose

- Thesis: the operator's workflow is "bursty, layered, contradictory, and
  live-coded"; treating all inputs as one chat stream "is a slop generator."
  Minimum discipline: hot/slow lane split — simple metadata/status/cache/check
  packets fast, deep analysis/model/research/graph/refactor work slow, with
  accumulated fast-lane bits flushed into slow-lane bundles when importance or
  count justifies it.
- The gate (fast_slow_lane_gate.py, present) is deliberately dumb: deterministic
  choice from text length, slow/fast keyword hits, metadata flags, lane hints.
  Slow triggers include research, audit, refactor, model, graph, workflow,
  benchmark, failure, blocker, proof-like terms; fast hints include status,
  help, probe, route, metadata, receipt, JSON, health, manifest, check. "This
  is not smart AI routing. It is intentionally simple, inspectable routing. A
  wrong route can be fixed by changing word lists, thresholds, or explicit
  metadata — not by pleading with an opaque model."
- Lane contract preserves: original packet text hash, route decision, route
  reason, lane hint/override, metadata flags, model-call state, graph-write
  state, cache/flush path, importance score. "The fast lane is for immediacy,
  not truth. The slow lane is for depth, not delay theater."
- Benefit stated plainly: "It also cuts LLM influence at the door. The first
  decision is deterministic and receipt-backed. That prevents the common
  failure where an LLM interprets urgency, authority, scope, and truth all at
  once." Correctness property: inspectable routing with recoverable errors,
  not perfect classification.
- Falsifiers include "input routing requires an LLM for ordinary packets" and
  "graph writes happen inside the lane gate" — both testable against the gate
  script's imports and behavior; behavior not re-tested this turn.
- Cites present: fast_slow_lane_gate.py YES, 020 YES, ACTIVE_SPEC 02/03 YES.
  This RFC's cite set is clean.

## 2. RFC-120 OUTPUT HYPERPLEXING — keep the seams visible

- Thesis: do not output "a single blob of confident prose when the system
  internally knows that different parts came from different authority lanes."
  Output hyperplexing sequences language by lane: deterministic template, exact
  quote/retrieval, model synthesis, smoothing, timeline/circadian context,
  warning/falsifier, operator action surface. "The user sees a coherent
  artifact, but the system keeps the seams visible enough to audit." This is
  the language-side mirror of RFC-110: input separates lanes, output weaves
  them back "without erasing provenance."
- The sequencing problem, stated well: "prose order changes belief. If a model
  synthesis appears before source quotes, the reader may over-trust the
  synthesis. If caveats appear only at the end, they may be ignored."
  Recommended general sequence: decision/question → source/custody frame →
  strongest grounded facts → contradictions/gaps → synthesis/hypothesis →
  recommended next action → receipt/export refs. "That sequence can vary by
  artifact type, but it must be chosen deliberately."
- Contract: label or internally preserve template lane, quote/source lane,
  synthesis lane, smoothing/style lane, timeline/order lane, confidence/
  falsifier lane, operator-action lane, outbound authority state. `draft_only`
  is the default: "A polished artifact can still be draft-only. Beauty does
  not grant authority."
- Sources: core/language_membrane.py (present) weaving tera_template,
  rag_quotes, deepseek_q4, fairyfuse_smoothing with outbound `draft_only`;
  hypertimeline_engine.py (present, BUT see §10: the briefing's own audit
  lists it as a STUB script — tension with its RFC-120 role as the temporal
  sequencing engine); template_contract.py (present).
- Falsifiers include "outbound state can silently upgrade from draft to
  fact/action" and "style smoothing changes claim content without detection."
  Both are the right tripwires for a system that smooths prose.

## 3. RFC-130 INDY_READS — disciplined companionship, not a generic agent

- Thesis: "INDY_READs is more than an agent because her value is not tool call
  plus prompt." She is a named local teammate with bounded memory, a reading
  game, a judgment collector, LoRA/adaptation staging, and a polycareer
  workflow router. Discipline: one page at a time, no forward book claims,
  persistent judgments, GO terms, role-mode routing, product-factory outputs.
- Contract MAY: read BOOKS/, cache pages/parser results, collect operator
  judgments, route by role mode, stage adapter/LoRA candidates, generate
  notes/briefs/products, identify "glow" methods/people/workflows as learning
  candidates. MUST NOT: claim knowledge of unread pages in page-locked mode,
  edit GO terms or graph core SQL without authority, declare guilt/legal
  conclusions as fact, publish unverified claims as fact, mutate canonical
  graph truth directly, become a generic unsupervised agent ignoring custody.
- Role-mode reality: the operator is one person covering work "normally split
  across investigators, fraud examiners, legal clerks, journalists,
  researchers, mailroom/document techs, executive assistants, market analysts,
  sales strategists, organizers, risk analysts, and editors." Indy routes by
  role mode and product type because "a complaint package, a book chapter, a
  sales target list, and an OSINT lead need different output contracts even if
  the same operator asks for them in the same session."
- Correctness property: "disciplined companionship." Correct when she helps
  route, read, judge, and produce artifacts while preserving source boundaries;
  incorrect "when she becomes an unbounded agent whose confidence outruns
  page/custody evidence."
- Cites present: indy_reads.py YES, lucidota_indy_polycareer.py YES (BUT the
  briefing's audit lists the polycareer wrapper as a STUB — see §10; the RFC
  calls it an "active wrapper," the audit disagrees).
  Cites absent as named: 00_PROJECT_BRAIN/INDY_READS_POLYCAREER_WORKFLOW_WIZARD/
  ARCHITECTURE.md NO. The polycareer architecture doc is not in the export;
  RFC-130's role-mode claims rest on code + a doc that is not here.

## 4. RFC-140 CONSTANT LEARNING — record-mediated adaptation, hard boundaries

- Thesis: "constant learning must mean controlled update loops, not a
  self-mutating belief blob." Architecture: ABSURD/Postgres as durable
  substrate; River/Tree-style learners as math/logic judges over bounded
  features; Bytewax-style streams as dataflow; GLiNER/local models as
  extraction candidates; SONA/MicroLoRA as neural repair/adaptation lanes;
  RuVector-like ideas as future vector/compression/witness concepts. "Every
  crossing happens through records, verdicts, receipts, and promotion gates."
- Hard law: "no direct neural output to canonical graph; no direct River/Tree
  judge to SONA mutation; no direct SONA to ABSURD queue mutation. Everything
  crosses through typed records." Six layers, each feeding the next through
  records only: observation → feature → judge → neural repair → witness →
  promotion. "A layer may feed the next through records. It may not secretly
  mutate the next layer's state."
- Evidence: absurd_river_worker.py (present) "names canonical graph tables and
  temporal/KORPUS tables it must not mutate, while listing learning tables it
  may write"; schema 073 (present) registers GLiNER claim-packet extraction as
  candidate-only with `truth_status: not_truth_claim_candidate`. The
  RuVector/SONA notes state "no live direct wiring was performed" — a
  boundary claim, not a deployment claim.
- Falsifiers include "River/Treelite verdicts call neural repair lanes
  directly" and "dead-letter repair overwrites originals instead of branching
  or preserving ancestry" — the second is the learning-world version of the
  no-delete rule, and it is a good one.
- Cites present: absurd_river_worker.py YES, 073 YES, 004/007/038 not
  individually re-checked this turn (004/007 were in the applied-schema list
  from wave 3 part 2; 038 unconfirmed).
  Cites absent as named: 00_PROJECT_BRAIN/RUVECTOR_ABSURD_SONA_RIVERML_NOTES.md
  NO. The notes that name the judge/surgeon/substrate split are not in the
  export; RFC-140's boundary claims rest on the worker + 073, which are here.

## 5. RFC-150 BOARD-GAME LAB — separation with reuse, proven by exile

- Thesis: the lab "is real and valuable, but it belongs outside the active
  LUCIDOTA repo." Ahoy proved the pattern (legal-action engines, policy
  legality checks, training datasets, River/XGBoost/Treelite experiments,
  ontology adapters, strategy receipts) and also proved it is not the main
  spine. "They may donate hardened patterns back to LUCIDOTA. They must not
  sit in the active repo as if their local game ontology, tests, schemas, or
  datasets are production doctrine."
- Lab contract MAY: rules engines, legal-action validators, turn/event logs,
  search policies, self-play/batch simulations, strategy datasets, leakage
  checks, ontology adapters, model export experiments, receipts, tests.
  MUST NOT: mutate GO graph truth, redefine ontology terms, live in the active
  repo as production code, smuggle game assumptions into OSINT workflows,
  overwrite sovereign originals, be treated as proof about real-world actors.
  Promotion only by copy/adapt/harden: "take a pattern, not the whole lab
  gravity."
- Correctness argument is filesystem evidence, not prose: "The active repo no
  longer contains Ahoy's implementation tree; /home/mfspx/BOARD_GAMES/AHOY/
  contains the lab. The remaining receipts document the extraction." The
  export corroborates the first half: no Ahoy tree in the active tree, and
  05_OUTPUTS/filesystem_organization extraction receipts are present in the
  pile's project-brain copy (per wave-3-part2's file list; the receipt JSONs
  were named, not re-read this turn).
- Falsifiers include "active LUCIDOTA runtime imports Ahoy modules from the
  active repo" and "simulation outputs are cited as real-world evidence" —
  both checkable by grep + citation audit. The second is the one that matters
  for any future use of lab outputs in case work.

## 6. RFC-160 AUTOMATION — boring loops, declared refusals

- Thesis: "automation must be boring: cron-safe, idempotent, observable,
  conservative, and scoped." Current posture as evidence: ingest watchdog
  observes + dashboards, "explicitly avoids moving evidence, killing watcher
  parents, or broad schema DDL; only narrow safe remediation"; Indy watcher
  starts bounded + PID-guarded; KRAMPUSCHEWING watcher waits for stable drops,
  routes, runs KORPUS, moves digested material only after pipeline success.
  "The automation is not an unsupervised truth engine. It is an operating loop."
- Automation law: a loop MUST declare what it watches, what it may write,
  what it may move/delete/kill/restart, what it refuses to do, where logs and
  receipts go, how idempotency is maintained, how a human can inspect status.
  "If it cannot declare those, it is not automation; it is a gremlin."
  (The gremlin test is the automation-world version of RFC-010's slop test.)
- Watcher classes (6): observation loops, ingest loops, reading loops, queue
  bridge loops, safe remediation loops, ensurers (PID/flock/systemd-style
  wrappers keeping one loop alive without duplication). Correctness property:
  "controlled liveness" — correct when it keeps the system moving while making
  every action observable and reversible or bounded; "If it hides mutation, it
  is wrong even if it is useful."
- Cites present: lucidota_ingest_watchdog.py YES, krampuschewing_watcher.sh
  YES, lucidota_observation_live_loop.sh YES, 067 YES. The Indy watcher start
  script was not individually re-checked this turn.
- Note for this session's own automation doctrine: RFC-160's conservative,
  observable, idempotent loops are compatible with the standing no-timers
  doctrine (event-chained, not polling) — the RFC predates that doctrine and
  does not mention it. The two agree on observability and receipts; they would
  disagree on any loop driven by a bare timer, which the standing doctrine
  forbids. No timer-driven loop is proposed or adopted here.

## 7. RFC-190 SELF-SOVEREIGNTY / OSINT — the domain argument, with a boundary

- Thesis: "asymmetric warfare for self-sovereignty in the sense of capability
  asymmetry: one operator, constrained hardware, local data sovereignty,
  receipt-backed workflows, graph memory, OSINT discipline, and artifact
  production that can punch above its weight." Domain: "preserve evidence,
  understand systems, map power, protect privacy, investigate lawfully,
  prepare reports, and keep the operator honest." Explicitly NOT "hurt people
  with intelligence." And the discipline cut: "Self-sovereignty without
  evidence discipline becomes paranoia. OSINT without safety/privacy doctrine
  becomes harm."
- In scope: lawful OSINT/public-interest research, personal data sovereignty +
  local-first evidence, intake/hashing/metadata/sidecars/case files,
  relationship/power/network mapping with source labels, contradiction handling
  + no-accusation reporting, privacy-preserving exports + redaction-aware
  artifacts, lawful/ethical strategy/advocacy planning, protective risk
  assessment + self-checking. Out of scope: unauthorized access, credential
  theft, doxxing/harassment, covert manipulation/impersonation, tactical harm
  or evasion, illegal surveillance, publishing unverified claims as fact,
  pretending to provide legal counsel.
- Correctness property: "lawful evidence-centered empowerment" — the system
  should increase the operator's ability to know, preserve, explain, and act
  responsibly, "not increase harm or unlabeled certainty." Engineering filter:
  "If a feature does not improve self-sovereignty, evidence quality, lawful
  OSINT, privacy, operator safety, or local capability, it is probably slop or
  a lab artifact."
- Cites present: ACTIVE_SPEC/01 YES, 018_investigation_artifact.sql YES.
  The polycareer ARCHITECTURE.md cite is absent (same gap as RFC-130).
  External anchors (Berkeley Protocol, NIST SP 800-86, EFF SSD, NIST Privacy
  Framework) are real public sources, cited as doctrine support, not verified
  against their texts this turn.

## 8. RFC-200 FILESYSTEM LAW — placement is authority

- Thesis: "In LUCIDOTA, filesystem placement is not cosmetic. Placement
  communicates authority." If a board-game sim sits in the active repo, agents
  may treat it as production gravity; if ROOT-414 primitives sit beside active
  doctrine, agents may confuse historical reference with active ontology; if
  receipts mix into source, proof becomes clutter. The map: active specs →
  ACTIVE_SPEC/ (five scoped specs); RFC arguments → RFCS/; schemas/contracts →
  06_SCHEMA/; runtime state/logs → 04_RUNTIME/; receipts/outputs → 05_OUTPUTS/;
  vault/evidence/CAS → 03_VAULT/; reusable algorithms → ALGOS/; active scripts
  → scripts/; external labs → /home/mfspx/BOARD_GAMES/; external ROOT-414 →
  /home/mfspx/Documents/ROOT_414/.
- Eleven filesystem classes (active specs, RFCs, registries, schemas/contracts,
  scripts/services, ALGOS, vault, runtime, outputs, external labs, external
  archives) with two laws: promotion (sovereign original/lab/artifact →
  candidate → copied/adapted production lane → contract/test/receipt → runtime
  registration only if needed) and archive (wrong-gravity artifact → classify
  → move to vault/external archive/lab → pointer/registry update → receipt →
  verifier boundary check). "Never mutate sovereign originals unless the
  operator names the exact target. Do not production-gate the jungle. Promote
  hardened copies."
- Correctness property, stated with the usual narrow honesty: NOT "the
  filesystem is perfectly clean" but "every important artifact has or can be
  assigned an authority class and correct home, and boundary violations can be
  detected and corrected with receipts." Enforcement mechanisms named and
  present: rfc_program_check.py boundary checks (named, not re-verified),
  oracle_scope_enforcer.py YES, lucidota_cas_journal.py YES.
- This RFC is the doctrine behind this pile's own construction: the pile is
  copies under full-take/theory-pile/, originals untouched, manifest + hashes +
  signatures as the receipt layer. The pile obeys RFC-200's archive law by
  construction.
- Falsifiers include "active specs grow into a huge unreadable doc pile" —
  the five-spec cap is a real constraint, and the RFC series itself (22 long
  arguments) is the pressure valve that keeps the specs short. That division
  of labor (short specs, long RFCs) is the series' structural insight.

## 9. APPENDED §§14–18 — what the second numbering run adds (positions only)

- §14 (appended) restates the Krampus module inventory with revival ratings:
  TINSEL/DRE+SNOWBALL/MISTLETOE/CHIMNEY/LUMP_OF_COAL/STOCKING_STUFFER/
  lucidota_core HIGH; CAROL/ORNAMENT/REGULATOR_ROUTER medium; SANTA/PADDOCK
  low. It agrees with §14 (first run) on module identities and differs only in
  emphasis (LUMP_OF_COAL and STOCKING_STUFFER marked "use NOW" on the BC
  tenancy corpus). The full inventory table it cites
  (05_OUTPUTS/krampus_express_inventory_20260529.md) is not in the export.
- §15 (appended) restates the organ registry: 751 entries across the 6 shards
  (counts as §0 correction 2); wiring status 424 standalone, 99 unapplied, 50
  applied, 19 claw-wired, 11 service; graph safety 294 receipt_only, 106
  read_only. Gap stated in its own terms: "99 unapplied organs = the schema
  backlog in capability form." Note the arithmetic tension: 424+99+50+19+11 =
  603, not 751 — 148 entries carry no wiring status in this summary, or the
  categories overlap. UNRESOLVED from the briefing text alone.
- §16 (appended) restates a schema apply order. It agrees with §20's verified
  order (state spine first, barriers before promotion gates) and adds no new
  schema. Recorded here as agreement, not as a task: no apply step is adopted
  or executed in this turn.
- §17 (appended) states the briefing's compact routing position: that routing
  needs no separate LLM brain and can be expressed as procedural slots scored
  against the registry and gated by a small tree model. This is the briefing's
  position, and it is the direct answer to §16's routing-intelligence gap
  (first run) — but it is a position statement in prose, not a verified
  implementation: the briefing names a stub kernel script as the thing to be
  replaced, and the replacement is not shown implemented in the export. The
  gap therefore stands as: position stated, implementation unproven from this
  pile. No replacement was made or adopted here.
- §18 (appended) states a wiring plan for TINSEL into ABSURD as the briefing's
  proposal. Recorded as a proposal only. No wiring file was created, no worker
  was registered, no queue job was dropped, and no scraper was run in this
  turn. The plan's existence in the briefing is not adoption.

## 10. §19 MANIFEST SYSTEMS + §21 SCRIPT AUDIT — the briefing audits itself

- §19, three systems, three altitudes: TICKLETRUNK = breadth-first filesystem
  census (1,556 entries: SCRIPTS 727, SCHEMAS 13, WORKFLOWS 129, ALGOS 59;
  generated 2026-05-27T17:42:41Z; "Use for discovery only"; `what_it_does`
  often UNKNOWN; declares no mutation class, wiring status, or graph-safety);
  ORGAN REGISTRY = capability ledger (organ_id, mutation_class, wiring_status
  WIRED/STUB/MISSING, schema deps, activation gate; "Mandatory pre-flight
  before flow design"); scripts/ = the live workforce (446 active Python
  scripts; "Source of truth for what code actually runs").
  Trust hierarchy stated explicitly: **Live DB facts > audit receipts > ORGAN
  REGISTRY > TICKLETRUNK > prose claims.** That hierarchy is the right lens
  for this whole wave: briefing prose is the LOWEST tier in its own ranking.
- TICKLETRUNK staleness, measured: SCHEMAS 13 vs actual 123; ALGOS 59 vs ~90
  in the October dir (and 80 at May 29 per §22); ~26 scripts written after
  2026-05-27 unregistered; ~420 scripts indexed of 446. The census is a
  snapshot that rotted within days on the two axes that matter most (schemas,
  algos). Discovery-only is the correct use; anything else is over-trust.
- CONTRADICTION inside the briefing: §15/§17 count 751 registry entries, while
  §19 says "~80–120 capabilities catalogued" with "~20–30 stubs or MISSING."
  These cannot both be the same count. Best reconciliation from the text:
  751 counts registry JSON rows (scripts + schemas + math + streaming +
  ingestion + bench), while 80–120 counts curated capability declarations with
  mutation/wiring metadata — i.e., only a fraction of rows carry the metadata
  the registry is supposed to guarantee. That reading fits §19's own note
  ("only a fraction of 446 scripts have capability declarations") but the
  briefing never says so explicitly. UNRESOLVED as stated; do not quote either
  number without the qualifier.
- §21 Groq hammer audit: 50 batches fired, 446 scripts audited, batch outcomes
  45 OK / 0 rate-limited / 5 errors. "No rate limits hit — current key has
  sufficient headroom." Five dead scripts named identically in §19 and §21
  (patch_runner, absurd_worker_script, absurd_worker_spine, absured_worker_
  script [typo variant], agentsi) — archive to KRAMPUSCHEWING/Script_Corpses/
  with sha256 hashes. Thirty scripts with execution gaps (full table in the
  cited audit file, not in the export).
- Top-5 priority fixes by blast radius (§21): a queue-flow script with bare
  DB-error handling producing false-success receipts ("Receipt fraud. Fix:
  hard fail"); a capability registry script with the same silent DB-write
  suppression pattern; the canonical graph write scanner's blind spot (binary
  COPY protocol evades its regex — "document blind spot; add secondary
  check"); an unbounded glob over Indy JSON state (OOM risk); a case-packet
  compiler whose packet_id includes mutable counts, breaking idempotency.
- Five mutation-class violations (§21): two scripts with receipt fraud (DB
  errors suppressed into success receipts); a non-idempotent receipt_only
  packet compiler; a candidate_writer injecting always-True labels; an
  authority_gate that can pass when it should block. The last two are the
  sharpest: a writer that always says yes and a gate that can pass when it
  should block are exactly the failure modes the whole immune system exists
  to prevent — and the briefing's own audit found live instances. Any claim
  that "the gates hold" must carry this qualifier until those five are fixed
  and re-audited. Fix status UNKNOWN from this pile.
- STUB tension with the RFCs: §19/§21's nine stub scripts include
  hypertimeline_engine.py (RFC-120's temporal sequencing engine) and
  lucidota_indy_polycareer.py (RFC-130's "active wrapper"). The RFCs describe
  these as working components; the briefing's audit labels them stubs. Both
  files exist in the export; their stub-vs-working status is behavior, not
  existence, and was not tested this turn. Citations of RFC-120/130 must carry
  this tension.
- Standing gap, stated twice (§19 and §21): "Most of the 446 scripts have no
  declared mutation class." The mutation-class system — the spine's core
  enforcement idea — is undeclared on most of the code it is supposed to
  govern. That is the single largest enforcement gap in the pile, and it is
  admitted by the briefing itself.

## 11. GOOD / AMAZING verdicts for this batch + series synthesis

- AMAZING: RFC-120's "Beauty does not grant authority" + lane preservation as
  the correctness property (§2) — the output-side twin of RFC-020's wrongness-
  findable frame. RFC-200's placement-is-authority thesis (§8) — the doctrine
  that makes the other 21 RFCs enforceable by filesystem layout rather than
  by vigilance. RFC-110's "cuts LLM influence at the door" (§1) — routing
  decided before any model sees the packet.
- GOOD: RFC-140's six-layer record-mediated learning (§4) with its hard
  no-direct-crossing law; RFC-160's gremlin test (§6) — "If it cannot declare
  those, it is not automation"; RFC-130's role-mode contracts (§3) for a
  one-person investigative force; RFC-150's separation-with-reuse proven by
  exile (§5); RFC-190's engineering filter (§7) — a feature that improves
  none of sovereignty/evidence/OSINT/privacy/safety/local capability "is
  probably slop or a lab artifact."
- WEAK / STALE (carry as qualifiers): RFC-120/130 cite two audit-flagged stub
  scripts as working components; RFC-130/140/190 cite two 00_PROJECT_BRAIN
  docs absent from the export (polycareer architecture, RuVector notes);
  RFC-160 predates and does not mention the no-timers doctrine; the briefing's
  own audit finds receipt fraud (2 scripts), an always-True writer, and a
  gate that can pass when it should block — all with fix status UNKNOWN;
  most of 446 scripts lack mutation-class declarations; the 751 vs 80–120
  registry count contradiction is unresolved; §15's wiring-status categories
  sum to 603, not 751.
- SERIES SYNTHESIS (all 22 RFCs, now fully read): the series is one doctrine
  with a single spine — custody before meaning (030/070), authority before
  usefulness (020/050), lanes before models (110/120), records before learning
  (140), placement before vigilance (200), draft before truth (080/100/120),
  scaffold before inference (090), exile before deletion (040/150/200).
  Its strongest property is that nearly every RFC states its own falsifiers
  and several state their own failure modes in falsifiable form. Its weakest
  property is the one §19/§21 admit: the enforcement layer (mutation classes,
  gates, registries, receipts) is incompletely declared and, in five audited
  cases, actively violated — while the doctrine layer is complete and
  eloquent. The machine's theory is finished; its enforcement is not. That
  gap, not any missing algorithm, is the correct next problem — and it is a
  problem for Zack to aim at, not a task adopted here.
- What remains unread after this part: NOTHING in the RFC series or the
  briefing. Remaining unknowns are the ones named throughout waves 1–3:
  live-DB verification (blocked, no Postgres on this VM), the cited full
  audit/inventory reports absent from the export, TINSEL/Krampus module
  bodies absent from the pile, Drive PYPELINE/MATHS folders never pulled,
  and the fix status of §21's five violations + thirty gap scripts.
