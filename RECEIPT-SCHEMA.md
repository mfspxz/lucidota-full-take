# Full-take per-doc receipts (`lucidota-receipt/1`)

Every doc and every merge action gets a receipt. One GENESIS build row is
not receipts — per-doc chained receipts are. Spec: `~/workspace/proof-ledger/RECEIPT-ENVELOPE.md`.

## Shape (one JSON object per line)

```json
{"env": "lucidota-receipt/1", "ts": "<RFC3339 UTC>", "actor": "slice-<n>-exhaustive",
 "claim_id": "<manifest URL>", "status": "established|claimed",
 "payload": {"url": "...", "manifest_ids": ["doc-095"],
   "original_file": "doc-095.pdf", "sha256": "...", "bytes": 1935268,
   "lines_read": 1466, "read_status": "full|partial|failed|full-alternate-version-1986",
   "nodes": {"entities": N, "assertions": N, "relations": N, "contradictions": N},
   "sections_covered": ["Abstract", "Section 1", "..."],
   "extraction_file": "trees/slice-5/extracted/exhaustive/doc-016.json",
   "note": "free text, incl. version caveats and what was NOT done"},
 "payload_hash": "<sha256 of canonical payload>",
 "prev_hash": "<previous seal in this slice chain, or GENESIS>",
 "seal": "<sha256 of canonical envelope minus seal>"}
```

## Canonical JSON

Keys sorted, compact separators (`,`, `:`), no floats, UTF-8. `payload_hash`
= sha256(canonical payload). `seal` = sha256(canonical envelope with the
`seal` field removed). A verifier recomputes both and walks `prev_hash`.

## Chains (parallel-safe)

- One chain per slice: `trees/slice-<n>/receipts.jsonl`, entry order =
  `extracted.jsonl` order. First receipt `prev_hash` = `GENESIS`.
- `claimed` = chain open, outcome unknown (use for pending items ONLY, e.g.
  doc-087 while its browser fetch runs — never `established` for pending).
- `established` = terminal observation present AND chain verifies.
- Merge (main agent, later) writes one merge receipt sealing the six
  slice-head seals, mirrors all receipts into `db/graph-v4.db` receipts
  table, and rebuilds the audit. Merge never overwrites `extracted.jsonl`;
  exhaustive files live separately under `extracted/exhaustive/`.

## Extraction rules for workers

- Exhaustive, not sampled: EVERY section of the original must yield nodes
  or an explicit empty-with-reason in the receipt note. A section with no
  nodes and no reason fails the receipt.
- Spans are section locators (`Abstract`, `Section 4.2`, `Table 2`) or
  short phrases, never pasted passages.
- Write ONE doc at a time: extraction file, then its receipt line, then a
  progress-log line — in that order, so a dead worker's work survives.
- Never overwrite `extracted.jsonl` or another doc's files. Never present
  a partial/pending doc as full. Never invent a section, a count, or a hash.
