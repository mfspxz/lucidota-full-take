# Slice-5 receipts chain correction — 2026-10-26

## What was wrong

During final chain verification after doc-015 and doc-016 were sealed, the
chain failed its file cross-check at position 3. The line at position 3 of
`trees/slice-5/receipts.jsonl` was NOT a slice-5 receipt: its payload was
byte-identical (same payload_hash) to line 3 of `trees/slice-2/receipts.jsonl`
(dev.to/avenotech, slice-2 doc-003), written 2026-10-26T09:46:23Z, two seconds
after the slice-2 original (09:46:21Z). The slice-5 doc-003 receipt (datapace)
had never been written; the progress log's doc-003 line and the earlier
summary's doc-003 seal (6aaed28b…) both repeated the foreign receipt's seal.

This was NOT a swap: slice-2's chain already contains its own correct
avenotech receipt at position 3. The foreign line in slice-5's chain was a
duplicate filing, most plausibly the receipt helper appending a slice-2
payload into the slice-5 file.

## What was done (slice-5 files only; no other slice touched)

1. The foreign line was moved verbatim to
   `trees/slice-5/foreign-receipt-quarantine.jsonl` in this directory.
   Nothing was deleted: the same receipt remains live in slice-2's chain.
2. A correct doc-003 receipt was built from the verified exhaustive file
   `trees/slice-5/extracted/exhaustive/doc-003.json` (datapace,
   manifest doc-017, sha256 3b898ffc0d67127b1ef63b8707b11be4713b375eb1467a5308cb8194b11929e7,
   41185 bytes, 254 file lines, E26/A34/R13/C2) and placed at position 3.
   Its sections_covered are exactly the spans present in the exhaustive file.
3. Positions 4–16 were re-chained with unchanged payloads (only prev_hash
   and seal recomputed), since their prev links pointed through the foreign
   line. Positions 1–2 are untouched.
4. The full chain was re-verified: every payload_hash and seal recomputed,
   every prev_hash walked from GENESIS, and every receipt cross-checked
   against its exhaustive file (url, sha256, bytes, lines_read, node counts).

## Seals after correction

- doc-001: f6d70fb85b8c75af42504e74cee6b8cc50ae7bab87252a45e82b5b01496bec1f (unchanged)
- doc-002: f7098714895255aa85eb01a3c9f006775883b613ebd922f9ca231ee784071e49 (unchanged)
- doc-003: 67b3e49d82559c6a49fbcb519be0a207e792083978f3f3ea945bcb313bf1974b (NEW, correct)
- doc-004: 9f1d36512f3b653a047004659709ec266c339e5dc4c374f2615d9ca58cc832f6 (re-chained)
- doc-005: f578f04ee82ffd81d3d721c61303969b86257243253935f19669b147a818b768 (re-chained)
- doc-006: 30e23ae410c2f4af8e782b8b6c29d8e3eeb401ae99d735085677a39213697d16 (re-chained)
- doc-007: 3207647cb1e692ef105fe68fc690122afe288788889875d7f7e7fcf2123272c5 (re-chained)
- doc-008: 300aac8a8b09b334dccef48cce7b7382a0017d3102db4ca876799253bd12e180 (re-chained)
- doc-009: d93ccee158502dc2c763aa5c978912adc439619dd038edb1239d7ed6e7fb9a8a (re-chained)
- doc-010: 3b9064ca18a6b5a53284f80def9159ec0ddd3e957c2d3b6c61a0460b6ae1e2e9 (re-chained)
- doc-011: 2a326e6779b60af4e669421667e208866b260a87ea0c52ee5b27873743e12542 (re-chained)
- doc-012: 36754f7a035ac4f33c82b117149cec4e266595b8fd0f289e01a785012cf456a0 (re-chained)
- doc-013: be4501fae3bbbcb0e4f3b6703ac98a36eb3a0d017f54c4e892a02b7d7f17013c (re-chained)
- doc-014: fe87f8e911cdaa9c70925ece393371b52e6efa5488bb3fd4e03276bf93af6b66 (re-chained)
- doc-015: 28350b5a75b9b44d42bd19aeabcd1a8c1635088726fd9d49aa7e8c398fde82 (re-chained)
- doc-016 (HEAD): 6207a012bbe0dc25d50fef2b7fba01a6839ca5f2af142569faaa2bda68f88a99 (re-chained)

Old head seal 4e2babc4ec4268bdbd9f37339252ef60579f3071ddc0d56e9b85f8a987ac23ab
is superseded. Any downstream reference to pre-correction seals for positions
3–16 must use the seals above.

## Lesson for the merge

The merge step must cross-check every slice receipt against its exhaustive
file (url + sha + counts), not just verify the hash chain: this chain was
hash-valid while containing a foreign claim. The same helper-path failure
could have hit other slices; verify all six slice chains the same way before
sealing the merge receipt.
