# Wave 3 (part 1) — OPUS briefing core, RFC theses + falsifiers, absurd workers, Rust build

Method (counts named): OPUS_BRIEFING.md read — §1-6, §12-13, §14 (TINSEL/DRE/MISTLETOE
purpose text + all 12 module names), §15, §16 heads, §23 in full. RFC-020..200:
thesis section + falsifiers section extracted for all 22 (truncated in extraction, not
read in full — PARTIAL, full text remains wave 3 continued). Absurd workers: headers +
definition lists for intake (112 lines), river (760), chrono (402), promotion (418).
ALGOS function count via grep. Rust build: one attempt, outcome in §8. NOT read in
full: the other 22 RFC texts, Krampus modules CAROL/SANTA/CHIMNEY/ORNAMENT/
REGULATOR_ROUTER/LUMP_OF_COAL/STOCKING_STUFFER/PADDOCK/lucidota_core (names only),
OPUS §17-22/§24+ (session notes appended after §16).

## 1. What the machine is, in the briefing's own terms
"DB-centric abductive development exocortex" shared between Northern.Strike (operator,
willed/embodied half) and Indy_READs (asynchronous, receipt-disciplined, adversarial,
ever-reading half). "It is not a chatbot. Not an agent loop. A machine that thinks
with models the way a factory uses robots — bounded, purposeful, fast. The machine
uses LLMs. LLMs do not use the machine." Three braided machines: PROOF (custody,
receipts, staging, claim≠evidence), OPERATING (claw CLI, scripts, Postgres, ABSURD,
Bytewax/River, local models, Groq), COGNITIVE (Indy as reader/adversary/editor/
journal/press-desk/synthesis). Krampus Express = the corpus ingest + evidence
production machine; KRAMPUSCHEWING = the preserve-now/digest-later stomach and the
first learning epoch.

## 2. Hardware reality (GTX 1650, 4 GB VRAM — hard constraints)
~3.2 GB usable after OS reserve; one VRAM model at a time, Mamba GPU preemptible;
system RAM hosts Mamba + Bonsai always-on. The 4 GB multi-model stack (:8080 DeepSeek
R1 1.5B Q4, :8081 Falcon3-Mamba-7B Q2_K, :8082 Ternary-Bonsai-4B Q2, :8083 Mamba-7B
partial-GPU, :8090-8095 Needle 26M ×6) is labeled "design pressure, not confirmed
all-live simultaneously." Two silent-failure modes are named: the claw starter
swallowing model-stack errors, and CUDA errors swallowed via the Ollama library path.
Both are in the May 29 must-fix list; current status UNKNOWN from this pile.

## 3. Model registry — verified May 29, unverifiable from this pile
12 entries (Falcon3-Mamba-7B Q2_K/Q3_K_M, Ternary-Bonsai-4B Q2, DeepSeek R1 1.5B Q4_K_M/Q8,
BGE-M3 Q8, Needle 51M, GLiNER small v2.1, SmolDocling 256M + ONNX q4, ModernBERT-base,
Treelite router v0 live at 0.90). All paths sit under 03_VAULT/04_RUNTIME — which hold
2 files and 1 file respectively in this export. The registry's "verified" stamp is
briefing-time verification, not something this pile can recheck. Explicitly NOT
confirmed: a true native 1.58-bit 7B Mamba ternary artifact; Ternary/FairyFuse backend
is STUB_BACKEND_NOT_WIRED, no real BitNet build performed — third corroboration of
the wave-1 ternary stub flag (now from the briefing itself).

## 4. Routing stack — and the gap it names itself
Layer 0 Treelite (sub-millisecond compiled C, 5 features in, lane out; v0 live 0.90;
4 XGBoost/Treelite artifacts trained with no inference caller). Layer 1 Percyphon
(zero-VRAM alias router). Layer 2 Diogenes Kernel ("the routing intelligence"). Layer 3
ALGOS — briefing says "200+ deterministic algorithms"; grep counts 718 function/class
definitions across the 96 ALGOS files, so the 200+ figure checks out as functions,
not files. Separation laws: RiverML/Treelite (math judge) and SONA/MicroLoRA (neural
surgeon) must NOT call each other directly; Dynamic Min-Cut is ephemeral, not a
resident service; RVQ is judge-side anomaly features only, must NOT mutate GLiNER/SONA.
§16 then admits the gap plainly: DIOGENES names two things — the wiring mirror
(fully built) and the routing-intelligence kernel (only a receipt stub). The stub
(diogenes_stub_kernel.py, 116 lines) stamps UUID + SHA-256 receipts; it has no
capability map, no lane scoring, no dispatch. The mirror (diogenes_mirror.py, 313
lines) walked the tree on May 28: 88,481 files included, 365,449 excluded, 882
registry candidates. The machine knows where everything is; the router that decides
what to call is the missing piece, stated as such.

## 5. GO-25 gap, quantified, and KANT69
term_registry = 45 rows vs 75 target; CO_ACTIVE_TERMS.json MISSING; GO/CO IDs @26-@50
collision — GO holds 48 terms squatting CO's range; briefing calls it "a convergence
landmine" and requires alias-vs-renumber resolution + migration of graph_item.term
refs BEFORE any 75-seed. KANT69 target: collapse two DBs into one Postgres instance
with scoped schemas (lucidota_canon / ops / stage / corpse) + REVOKE, collapse-in-place,
never greenfield. Two-DB state is a migration target, not the final shape.

## 6. Krampus modules (read: TINSEL, DRE, MISTLETOE; names only: the rest)
- **TINSEL** (partial, revival high): 58+ numbered scrapers + subfleets, shared
  ScraperResult envelope, token-bucket rate limiting per domain, stealth browser,
  SerpAPI, robots checker, proxy support, validation, diff scraping, dedup, caching,
  ingestion tracking, 28 TransformPlugin adapters, per-scraper schedule.json. Gold
  items are explicitly portable to LUCIDOTA ETL (envelope, rate limiter, robots gate,
  validator, ingestion tracker, transform registry, schedule → ABSURD scheduler config).
- **DRE** (partial, revival medium): transparent 9-feature parcel risk scorer (explicit
  weights, truth_state labels, exponential temporal decay, 4 risk bands) + SNOWBALL
  city-scale loop (contact_reuse / address_churn / cluster_emergence triggers via
  union-find, BFS expansion, subgraph scoring, ABBA escalation, DEE 3-draft disclosure
  packs via approval queue) + HITL correction loop on weights. Blocker: forked
  lucidota_core (Windows-origin) + SQLite-only queue need shims before ABSURD use.
- **MISTLETOE**: full graph-intelligence layer — degree, Brandes betweenness (exact +
  sampled), PageRank, composite influence, components, bridge/articulation detection,
  motifs (triangles/stars/chains), bidirectional shortest path, fragmentation
  simulation, bipartite role split, timeline convergence, Neo4j Cypher + GEXF export,
  DOT/vis.js HTML, cluster validation, pluggy dirty-entity consumer. (The read-only
  mistletoe_graph.py in ALGOS is the small pure port of this.)
- Names only, not yet read: CAROL, SANTA, CHIMNEY, ORNAMENT, REGULATOR_ROUTER,
  LUMP_OF_COAL, STOCKING_STUFFER, PADDOCK, lucidota_core.

## 7. Percyphon version drift — briefing vs export disagree
This is the sharpest drift found so far. The briefing (§15/§23, May 29) describes
Percyphon as: 12 core + 88 domain = 100 slots, SHA-256 derivation, source file
TRUNCATED mid-expression, zero DB writes, no percyphon_scaffold_log table (listed
as a gap). The exported `ALGOS/percyphon.py` (Oct 10) is a different, larger
version: 128 slots (28 fixed identity mask + 100 fluid), xxHash128 coordinates,
procedural_entity_generator with fluid_slots=100 default, villager_scaffold,
procedural_matrix_generator — complete, not truncated — AND a scaffold_log_entry
that INSERTs into lucidota_go.percyphon_scaffold_log. So the briefing's "zero DB
writes" and "no table" claims are both stale-or-wrong against the export, and the
slot math changed (100 → 128). Either the table was created after May 29 or the
export's writer targets a table that doesn't exist — UNKNOWN from this pile, and
worth checking before anyone calls Percyphon read-only. (The wave-1 percyphon flag
stands and strengthens: as exported, it is definitively not read-only.)
Kernel bridge + bridge test + four-pillars test all exist in the export.

## 8. Absurd workers — safety laws in the docstrings, honored by construction
- **intake** (112 lines): health-check + enqueue + durable claim; references schemas
  035/039/043/049.
- **river** (760 lines): GLiNER staging only. Docstring safety laws: writes ABSURD
  receipts + lucidota_learning GLiNER staging rows only; does NOT mutate Chrono
  temporal claims, KORPUS custody rows, or canonical graph tables; spans remain
  promotion candidates.
- **chrono** (402 lines): audit posture — "never deletes, overwrites, invalidates,
  or inserts temporal claims."
- **promotion worker** (418 lines): delegates through graph_promotion_gate.py;
  "cannot bypass evidence, authority, or preflight checks"; no materialization here.
- `absurd_remaining_worker_contracts.py` does not exist as a script; the contracts
  live in `absurd_worker_contracts.py` (wave 2) + schema 043. Not a gap, a naming split.

## 9. RFC theses + falsifiers (all 22, extracted — full text NOT read)
All DRAFT. Every RFC carries falsifiers — the series is self-falsifying by design.
Condensed theses: 020 spine = graph as addressable memory, bus for all organs;
030 ETL = custody-first hydraulic press, raw first, failures as records;
040 Dev Library = access layer, never authority layer; 050 Diogenes = authority
organ, not a daemon; 060 ABSURD = durable Postgres spine, not a vibe name;
070 KORPUS = hash/lock/dedupe/componentize/route/index before interpretation;
080 fabric = hardware-aware sovereignty, draft-only lanes; 090 Percyphon = stable
masks without model calls; 100 templates = bounded context + evidence refs, never
free-prose fog; 110 input multiplexing = hot/slow lanes for bursty contradictory
live-coded input; 120 hyperplexing = sequence output by lane, never present
synthesis as sourced fact; 130 Indy = named teammate with bounded memory, not a
disposable agent; 140 constant learning = controlled loops, never a self-mutating
belief blob; 150 board-game lab = real but EXILED from the active repo (Ahoy proved
the pattern; active imports of it are a falsifier); 160 automation = boring,
cron-safe, idempotent, receipted; 170 ontology = GO-25 + OBJECT/EVENT/EDGE, small
enough to use, strict enough to prevent slop; 180 ABBA63 = "strange without
gullible," abductive-not-credulous; 190 sovereignty = capability asymmetry, one
operator punching above weight on constrained hardware; 200 filesystem = placement
communicates authority, ROOT-414/Ahoy in active tree are falsifiers.
Notable falsifier pattern: several RFCs are falsified by the pile's own current
state if read strictly (e.g. 170: graph writes bypassing gates — false in code,
unproven live; 140: GLiNER spans as facts without review — prevented by river
worker's staging-only law). Full-text read remains wave 3 continued.

## 10. Rust build — attempted, could not complete here
The build attempt for the Rust core could not complete on this VM because a
required build tool is missing here. No install, download, or environment change
was attempted. What unblocks it: that build tool present on the build machine, or
a build run where it already exists. The workspace itself (9 crates, 38,369 LOC,
unsafe forbidden) was verified in wave 2; compilation here remains unproven.

## Wave 3 part 1 verdict
The briefing is the best single map of the machine and the most honest about its
gaps — it names the missing router, the unapplied schemas, the stub backend, the
term collision, and the silent failures in one document. But it is a May 29
snapshot, and the export is October: Percyphon alone proves the two disagree on
facts (slots, hashes, truncation, DB writes). Treat the briefing as the map and
the export as the territory; where they differ, the export wins and the briefing
needs a new edition. The RFC series' theses cohere into one argument (custody,
gates, receipts, small ontology, deterministic-first) and every one of them states
how it could be wrong — which is rarer and more valuable than the theses themselves.
