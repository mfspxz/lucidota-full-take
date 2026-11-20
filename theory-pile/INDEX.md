# Theory pile — all algos + all theory-crafting work, in one place

Built 2026-10-26 PDT from the diogenes tree and the CM-001 build. Copies only — originals untouched. (Manifest counts INDEX.md itself; manifest hash for INDEX.md matches the final text.)
Manifest: MANIFEST.jsonl (path, sha256, bytes per file). Verify: sha256sum -c against the manifest after re-hashing, or check any file's hash against its manifest line.

## Contents (203 files, about 5.6 MB)
- algos/ (94 files): every ALGOS .py — 87 top-level + 7 distilled/ (6 byte-identical duplicates, 1 distinct: clifford_voronoi).
- algos-analysis/ (3 files): the full what/why analysis — ALGOS-ANALYSIS.md, ALGOS-ANALYSIS.csv (filterable), analysis.jsonl.
- project-brain/ (68 files): all of 00_PROJECT_BRAIN — TICKLETRUNK.json/.md (the proof-hoard manifest), RFCS/ (RFC-000 through RFC-200 + subject registry), ACTIVE_SPEC/ (the law files), manuals, registries.
- doctrine/ (26 files): adhkey theory docs — DOCTRINE.md, UNIVERSAL-GRAPH-SUBSTRATE.md, audits, consolidations.
- cm-001/ (11 files): the built RFC-LUCIDOTA-CM-001 (the cognitive-multiplex proof) + STATUS.md + its output JSONs.

## Wave 2 additions (2026-10-26, 05:34 PDT)
- diogenes-full/ (1,875 files): the entire retrievable diogenes tree except vendored
  01_REPOS (1.9 GB third-party), .git, and __pycache__. Includes scripts/ (654 .py),
  tests/ (393 .py), 06_SCHEMA/ (221 SQL), GOALS/, KRAMPUSCHEWING/, core/, services/,
  pypeline/, organelles/, root docs and scripts.
- GOOD-vs-AMAZING.md: wave-1 verdicts — what's good, what's amazing, what's weak,
  each with file evidence and explicit unverified items.

- WAVE-2.md: absurd internals, RFC series (000/001/010 full, 25 headings/statuses),
  promotion chain verified end to end in code, Rust core (9 crates, 38,369 LOC,
  unsafe forbidden), test execution blocked on missing Postgres.
  NOTE: the "25" count in WAVE-2.md is wrong; the series is 22 RFC files.
  WAVE-3.md / WAVE-3-PART2.md / WAVE-3-PART3.md / WAVE-3-PART4.md: OPUS briefing
  fully read (§§1-23, appended §§14-18, §19, §21 detail, §22), Krampus modules,
  RFC series 22/22 in full. WAVE-3-PART4 closes the series; remaining unknowns
  are live-DB verification (blocked), cited audit reports absent from export,
  TINSEL/Krampus bodies absent from pile, Drive PYPELINE/MATHS never pulled,
  and §21 fix status unknown. No briefing-embedded action item was adopted or
  executed in any wave report.

## Scope note
This pile is the diogenes theory layer + the algos + the CM-001 proof. It does NOT include: the full diogenes repos (01_REPOS, services, runtime), thesis-defense/, research_notes/, or Drive content. Say the word and any of those get piled in too.
