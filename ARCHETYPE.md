# The Graph Archetype — golden-child standard for future graph production

Status: v1 instance = this full-take graph (2026-10-26).
Spec it implements: Zack's existing graph spec — GO-50 universal
primitives, universal graph substrate (`~/workspace/adhkey/UNIVERSAL-GRAPH-SUBSTRATE.md`),
ternary epistemics, receipts-not-prose, the join test. This document
does NOT invent a new framework; it records how this build produced a
graph to that spec, including every failure mode found, so the next
graph starts from the proven path instead of rediscovering it.

## The v1 instance, in numbers (queryable detail in `graph/v4-audit.json`, `graph/phase2-analysis.json`)

- Manifest: 98 targets → 91 distinct URLs (7 duplicate groups, normalized dedup).
- Read verdict: **PARTIAL** — full 89, failed 1 (doc-087, Gentner 1983 DOI,
  unread, all routes exhausted), full-alternate-version-1986 1 (doc-089,
  1986 text only, never presented as the 1989 text).
- Nodes 4612 (entities 1721, assertions 1940, relations 899,
  contradictions 52). Edges resolved 580; relations unresolved 319.
- Receipts: 100 slice receipts + 1 merge receipt, all mirrored in
  `db/graph-v4.db` (101 rows). Merge seal
  `223fefe281fb83b9cc7181736dc20f5ee96c97cfced1d864fd23a4eb7bf451fe`.
- Join test (proxy): 1333 distinct entity names; 148 in 2+ docs; 794
  doc-pairs linked by shared entity names; 81 of 91 docs in one
  component; 5 isolated docs (incl. doc-087 at 0 nodes).

## The pipeline (7 stages, each with a gate)

### 1. Manifest — targets, not status
- One manifest line per fetch target. The manifest's own status field
  goes stale and is NEVER trusted; slice extractions are truth.
- Dedup by NORMALIZED url (strip trailing slash, case-fold host).
  Exact-string dedup silently double-counts variant URLs.
- Gate: distinct-URL count reconciles before any read verdict.

### 2. Read-verified originals — bytes + sha256 + lines, or FAILED
- Every item: saved original file, sha256, bytes, lines read. A
  "done" claim without those three numbers is not a claim.
- Failure records are artifacts, kept (864-byte doc-087 record), never
  deleted and never presented as the document.
- Original resolution honors an entry's `original_file` and tries
  `.txt`/`.pdf` fallbacks; a malformed stored sha with matching bytes
  is hash-field corruption (recomputed sha + note, v3-precedented),
  never a silent fix; a valid-sha or bytes mismatch is a real
  mismatch and fails that URL.
- Gate: DONE MEANS READ — 100% of manifest read in full, else PARTIAL
  with the unread list named.

### 3. Exhaustive extraction — sampled work is never the deliverable
- EVERY section yields nodes, or an explicit empty-with-reason in the
  receipt note. References/citation lists, chrome, glossaries may
  yield nothing — with the reason recorded, not silently skipped.
- Spans are section locators (`Abstract`, `Section 4.2`, `Table 2`),
  never pasted passages.
- Write ONE doc at a time: extraction file → receipt line →
  progress-log line, in that order, so a dead worker's work survives.
  Never overwrite `extracted.jsonl` or another doc's files.
- Supplements supersede: a full-paper supplement replaces the
  abstract-only extraction for the same (slice, doc); the abstract
  version stays in its receipt chain append-only and contributes no
  Db nodes.
- Gate: per-doc section coverage list in the receipt; a doc marked
  full on an abstract page, landing page, or overview is a scope
  violation unless its receipt note names the scope (see failure
  modes).

### 4. Chained receipts — `lucidota-receipt/1`, per slice
- Envelope spec: `~/workspace/proof-ledger/RECEIPT-ENVELOPE.md`.
  Canonical JSON (keys sorted, compact, no floats).
  payload_hash = sha256(canonical payload);
  seal = sha256(canonical envelope minus seal).
- One chain per slice, in `extracted.jsonl` order, first prev_hash =
  GENESIS. `claimed` ONLY for pending items, never `established`.
  `established` = terminal observation AND chain verifies.
- Gate: chain recomputes end to end (see stage 5 — hash recomputation
  alone is NOT the gate).

### 5. Merge — fail-closed, backup first, seal the heads
- Archive the previous Db/audit once before overwriting (never
  delete; sampled v4 lives at `db/graph-v4-sampled-2026-10-26.db`).
- Verify EVERY slice receipt twice: (a) payload_hash + seal +
  prev_hash recomputation, AND (b) cross-check against its own
  extraction file in its own slice (claim URL, sha256, bytes,
  lines_read, node counts). A hash-valid chain can carry a foreign
  claim (proven: slice-5, see failure modes) — hash verification
  alone is never enough. Any failure aborts the merge before any
  write.
- Resolve each extraction to a manifest URL: file URL if it matches
  a manifest URL normalized; else the sampled entry's URL for the
  same (slice, doc) ONLY when sampled and exhaustive entries share
  identical sha256+bytes (content-proven linkage). Files and
  receipts are NEVER edited to fix a URL field; discrepancies are
  recorded in the audit and verification notes.
- Dupe copies merge under the normalized URL key; nodes dedupe by
  stable id `url:sha256(url + canonical node JSON)[:16]` — never
  Python `hash()` (salted per process; caused 1188 phantom nodes in
  v2).
- Write ONE merge receipt sealing the six slice-head seals; mirror
  ALL receipts into the Db receipts table.
- Gate: audit shows distinct URLs = manifest distinct URLs,
  unknown = 0, artifacts = 0, mismatches = 0 — or the merge does not
  ship.

### 6. Audit — the manifest check, not a vibe
- Per-doc table: url, manifest ids, status, slices, nodes, edges,
  verification state, original path, lines read.
- Headline counts are computed from the Db, never hand-typed.
- Gate: the verdict names every non-full item explicitly
  (doc-087 unread; doc-089 1986-only). A verdict that says DONE with
  an unread item is a failed audit, not a completed graph.

### 7. Analysis — ontology, logic, reasoning, per slice and per doc
- Ontology: entity/relation inventories vs GO-50 prims, measured
  (this build: Db sha ids 4612/4612, span evidence 4612/4612,
  type/kind in payload 2646/4612 — Db kind column carries type for
  all nodes, so payload-level ≠ Db-level; report both).
- Logic: relation chaining (resolved vs unresolved, per doc),
  contradictions (52 nodes here), ternary status (node-level state
  fields: 0 here — doc-level receipts carry claimed/established,
  node-level epistemics are the v2 gap).
- Reasoning: join-test proxy — shared entity names across docs,
  doc-pair links, component sizes, isolated docs. Gaps are
  first-class unknowns, listed, never papered over.
- Gate: analysis output is queryable data (JSON), not a prose essay.

## Failure modes found in this build (each: symptom → fix → prevention)

| # | Failure | Detection | Fix / prevention |
|---|---|---|---|
| 1 | Worker died mid-read, left partial text, no extraction (doc-095) | Disk check before re-dispatch | Never re-send a dead worker blind — check disk first, finish directly if needed |
| 2 | Nodes-dict schema missed: slices 4/6 wrap EARC lists in a `nodes` dict; builder read only list form → 335 nodes invisible | Node-count reconciliation vs slice totals | Builder reads list form AND dict form AND top-level EARC; audit reconciles per-slice totals |
| 3 | PMLR abstract pages counted as "full papers" (2 docs) | Short-lines audit + scope flag in progress log | Abstract/landing/overview scope must be named in the receipt; full-paper follow-up is a separate tracked item |
| 4 | Wiley bot wall blocks the canonical article page (doc-087) | Browser task report, all methods tried | Exhaust legitimate routes, record the failure, close PARTIAL — never ask the user to solve a CAPTCHA on a broken screen; purchase/institutional access is his call |
| 5 | Truncated DOI in slice file (doc-089, doc-087) | Manifest-vs-slice URL diff | Fix at the manifest/slice source with a record; workers must never silently repair a URL (the slice-5 worker correctly refused) |
| 6 | Truncated URL fields in exhaustive files + receipts (slice-1, ~90 chars, 3 docs) | Manifest audit: 3 unknown + 3 artifacts | Merge resolves via content-proven (slice, doc) linkage; files/receipts left unedited, discrepancy recorded |
| 7 | Foreign receipt inside a hash-valid chain (slice-5 position 3) | Final verification cross-checked payloads vs files | Merge cross-checks every receipt against its own extraction file; hash-only verification is banned as a gate |
| 8 | Line-count conventions differ (browser viewer lines vs `wc -l` vs pdftotext-layout lines; 3696 vs 2252 for one paper) | Receipt note records which convention | Receipts state the convention (viewer/layout/wc) alongside the number; never compare counts across conventions |
| 9 | Relation args are often phrases, not entity names → 319/899 relations unresolvable by exact name match; 13 docs have 0 resolved edges | Per-doc resolution recompute | Name-match resolution is the v1 edge rule; v2 needs entity linking (aliases, normalization) — recorded as the edge gap, not hidden by dropping relations |
| 10 | Vocabulary unnormalized: entity types `method`/`Method`, `model`/`Model`, `person`/`Person`; predicates `extends`/`EXTENDS` | Key-value inventories | Spec requires GLOBAL classifiers, not per-slice judges — v2 gap: one normalization pass over types and predicates before any classifier claims |
| 11 | Isolated docs (5): no shared entity names, so no joins (incl. Segura survey, Nature Comm analogical guidance) | Shared-name component analysis | Isolation is reported, not fixed by inventing links; naming mismatches are the likely cause and a v2 linking target |
| 12 | Scope caveats hide in notes (overview-only FreshDiskANN summary, PubMed abstract page, landing-page captures, OCR transcription) | Receipt-note scope scan (28 notes here) | Every scoped doc carries its scope in its receipt note AND the audit; "full" always means "full of the saved original as scoped" |

## What v1 does NOT yet do (v2 gaps, stated not hidden)

- Node-level GO-50 prims: no timestamps, no UUIDs, no ternary
  proven/disproven/unknown on nodes (0/4612 fielded). Doc-level
  receipts carry claimed/established; node-level state is unbuilt.
- No global classifier/normalization pass (failure mode 10).
- Edges resolve within-doc only; cross-doc reasoning rides on exact
  shared entity names (failure modes 9, 11).
- Temporal dimension unfielded: no per-node time; sequence exists
  only as section order, context only as doc_url.
- The 13 substrate dimensions are dimensions, not field names — the
  next build should field them explicitly rather than approximating
  them from spans and assertion text.

## Work-signing

Every deliverable from this build is Ed25519-signed (`pl wsign`):
detached `.sig` + manifest entry in
`~/workspace/proof-ledger/signatures/manifest.jsonl`. Unsigned work
is unfinished work.

## V2 (2026-10-26, final)

V2 closes two v1 gaps and measures the third honestly instead of hiding it.

**Node prims (closed):** all 4,612 nodes carry uuid5, established_at, and
source_receipt_ts (4612/4612 each). truth_state is unknown for all 4,612 —
receipts prove a source says it, not truth. 2,606 nodes sit in contested docs.

**Vocab fold (deterministic, closed):** entity types 156→124, predicates
578→555, entity_kinds 45→45 (canonical fold; count≥3 terms only).

**Cross-doc linking via Nvidia (measured, small yield):** model
openai/gpt-oss-20b only. Arg1 judged 316/319 unresolved relations
(83 calls); arg2 judged 181/181 arg1-same relations (69 calls). An edge
forms only when BOTH endpoints judge same_as_entity AND both targets are
real v5 node ids (deterministic code decides; model proposes). Result: **3
nvidia_linked edges**. Edges 580 → 583 (580 exact + 3 nvidia_linked).
Unresolved remainder 316, by reason: arg2_not_an_entity 132,
arg2_concept_not_in_doc 46, concept_not_in_doc 71, not_an_entity 64,
unresolved_by_name_match 3. The 3 never-judged relations stay unresolved,
not dropped.

**Residuals (not hidden):** 2 of 3 vocab classes failed validation
(entity_types 79 terms, predicates 52 terms — model output invalid, not a
timeout; entity_kinds 20 terms succeeded). A chunked vocab retry is
available, not yet run. Doc-087 Gentner 1983 DOI still unread (all routes
exhausted; purchase/institutional access is Zack's call). Doc-089 remains
the author-hosted 1986 text, never the 1989 paper.

**Artifacts:** db/graph-v5.db (sha256
2b07edbb58590b72b28f6da498bd9ac8f7f43fcbac581b04f1e1e79ab2a20527),
graph/v5-audit.json (audit_digest
10f620930696f7e2109930806e1c4149828c3b6d5bb8a61ee20db66c188a788c),
v2-receipt.jsonl. Seal c6b60bdc97e7effd869a9d3d8798ba20b4174c97a24674cc0901ebb8e118032d.
v4 untouched (md5 978493e0ecfd0c5220ea7e97ed37f77c). All four outputs
Ed25519-signed and verified.
