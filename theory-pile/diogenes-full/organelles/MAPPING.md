# diogenes — organelle mapping decisions

Wave 7a. Decomposed 2026-10-10 under the corrected doctrine (decompose ACTUAL
capabilities; map-or-design per unit, justified). diogenes is Zack's LUCIDOTA
operator repo: ~20 RFCs + Postgres ETL spine + model router + intake membrane
+ ternary routing backend + 719 worker scripts.

Repo AGENTS.md noted: sovereign toolbox originals are NOT mutated (only
`organelles/` added); the repo's test gating law makes Postgres the source of
truth for test receipts — DB-gated tests are reported DB_BLOCKED, not faked.

## Capability units (from actual code)

| Unit | Source | Organelle / codon | Tier | Decision |
|---|---|---|---|---|
| Content-addressed ETL spine | `src/spine.py` (551 lines): walk tree → sha256/file → text chunking → date/entity regex extraction → Postgres (`lucidota_spine.*`) + ingest_run bookkeeping | `diogenes-spine` (`ds`) | B | **Bespoke.** The CAS primitive (sha256 → `cas_object` dedup) *rhymes* with `ref-file-cas`, but `ref-file-cas` is a filesystem CAS while spine's store is Postgres rows with schema, indexes, and per-run bookkeeping — a different storage contract. The real computation is the full ingest pipeline (walk→hash→chunk→extract→persist), which no ref organelle does. |
| Local-first model router | `core/model_router.py` (187 lines): `embed` (bge-m3 → sentence_transformers → llama.cpp), `ner_encode` (modernbert → Groq), `docparse` (smoldocling → Groq vision); exponential backoff, per-call JSONL telemetry to stderr | `diogenes-router` (`dr`) | B | **Adopt primitive + bespoke router.** The inference legs (OpenAI-compatible chat/completions + /embeddings) genuinely ARE `ref-model-call` (`mc`) primitives — the router's LLM edge delegates to them. The failover policy (local→Groq ordering, backoff, backend telemetry) is diogenes-specific and bespoke. |
| Language membrane | `core/language_membrane.py` (89 lines): `route_inbound_text` (RETE regex fast-path → CPU semantic-neighbor fallback), `rag_exact_quotes` (minhash shingle signatures), `weave_output` (4-lane weave: template + RAG quotes + external synthesis + fairyfuse smoothing) | `diogenes-membrane` (`dm`) | B | **Bespoke.** `ref-text-transform` transforms text; the membrane *routes* intake and *weaves* multi-lane output with ternary smoothing. Different computation. All three ops are pure functions of their inputs (the deepseek synthesis in `weave_output` is an input, not a call) → Proven. |
| FairyFuse ternary router | `services/fairyfuse/fairyfuse_backend.py` (332 lines): `route_command` → canonical payload sha256 → primitive_id → deterministic ternary vector + confidence bps; resident engine mmaps weights / ctypes kernel when present, stays in honest symbolic mode otherwise | `diogenes-fairyfuse` (`df`) | B | **Bespoke.** Deterministic hash→ternary routing with an honest symbolic fallback. No ref organelle does this. Proven: pure computation, refuses to fake loaded weights. |
| Doctrine corpus | `00_PROJECT_BRAIN/RFCS/` (21 RFCs: RFC-000 master thesis → RFC-200 filesystem law, incl. RFC-010 SLOP-LAWS / Anti-Bullshit Engineering), `00_PROJECT_BRAIN/` contracts, durable workflow contracts | `diogenes-rfcs` (`rf`) | C | **Declared.** Docs, not code. The SLOP-LAWS and durable-workflow contracts are the *contract library* other organelles cite — exactly what Tier C is for. Valence Candidate, no live registration. |
| Worker scripts | `scripts/*.py` (719 files): `absurd_*` pipeline workers, `abductive_*` gates/ledgers, health checks, handoff tooling | `diogenes-workers` (`wk`) | C | **Declared family.** One family manifest with a `run_script` contract; scripts remain their own CLIs. Mostly DB/API-gated → Candidate, no live adapter. |

## Reference-organelle check (all 12 considered)

- `ref-file-cas`: filesystem CAS. Spine's CAS is Postgres — storage contract differs → bespoke (noted above).
- `ref-model-call`: ADOPTED for the router's inference legs (`embed`→embeddings, `ner_encode`/`docparse`→chat). Nothing reinvented.
- `ref-text-transform`: generic text ops. Membrane routing/weaving and FairyFuse ternary vectors are domain-specific → bespoke.
- `ref-hash-seal`: spine hashes files itself as part of a larger pipeline; sealing receipts belong to the host's receipt chain, not the organelle.
- `ref-kv-store`, `ref-ledger-append`, `ref-notify`, `ref-scrape-extract`, `ref-geo-point`, `ref-time-oracle`, `ref-http-fetch`: no overlap with any diogenes unit.

## Why these six, not more

`core/tickletrunk_war_chest.py` (47 lines) and `core/runtime_dsns.py` (30 lines)
are config/support for the spine/router — not independent capabilities. `src/db_core.py`
is the spine's DB driver — part of `ds`. The systemd `.service`/`.timer` files in
`services/` are deployment, not capability. `tests/` is the harness. Splitting
support files into organelles would manufacture seams the code doesn't have.

## Execution facts (per organelle, see `execution.json`)

- `ds`: Write, Candidate. Needs Postgres (localhost DSN, vault-ref). Kill marks the
  ingest_run failed; state is checkpointable via the run row.
- `dr`: ExternalEffect, Candidate. Network egress allowlist = api.groq.com fallback
  + localhost llama.cpp. GROQ_API_KEY vault-ref only — never in manifest/env dump.
- `dm`, `df`: ReadOnly, Proven. No network, no writes, no secrets.
- `rf`, `wk`: Tier C declared. No live registration, no adapter.
- Tier B surface: `organelles/adapter.py` — JSON-lines stdin/stdout bridge
  (`{"organelle","op","input"}` → `{"ok","output"}` / `{"ok":false,"error"}`).
  DB/API-gated ops return honest errors when backends are unreachable.
  Verified live 2026-10-10: `df/route` (symbolic mode), `dm/route_inbound_text`
  (RETE fast path), `dm/rag_exact_quotes` — 3/3 green.
- All 6 manifests validate against `manifest-json-schema.json` (2026-10-10).
- Codons `ds dr dm df rf wk`: unique against the full registry
  (refs + all migrated waves; checked 2026-10-10).

## Tests

- Adapter pure-op smoke: 3/3 green (above).
- Manifest schema validation: 6/6 green.
- `pytest.ini` suite: DB_BLOCKED — the repo's own test gating law makes Postgres
  the source of truth and the gate (`scripts/test_receipt_gate.py`) is
  unavailable here; per repo law, no file-plane fallback truth is invented.
  `ds`/`dr` adapter ops are unverified here for the same reason (no Postgres,
  no bge-m3/Groq/llama.cpp). Recorded, not faked.
