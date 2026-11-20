# V2 Nvidia probe log — timestamps tracked (UTC; PDT = UTC − 7h)

Source of truth for call records: `~/workspace/nvidia-usage/calls.jsonl`
(CLI logs every chat attempt). CLI: `~/workspace/skills/nvidia-nim/bin/nvidia-nim`,
endpoint `https://integrate.api.nvidia.com/v1`, default `--timeout 120s`.

## Probe timeline, 2026-10-26

| # | Time (UTC / PDT) | Model | Result | Latency | Note |
|---|---|---|---|---|---|
| 1 | 11:16:34Z / 04:16:34 | meta/llama-3.1-8b-instruct | error, HTTP 410 Gone | 637 ms | Model retired; catalog stale (still listed) |
| 2 | 11:16:38Z / 04:16:38 | meta/llama-3.1-8b-instruct | error, HTTP 410 Gone | 575 ms | Repeat confirms, not a flake |
| 3 | 11:18:38Z / 04:18:38 | meta/llama-3.2-11b-vision-instruct | error, TimeoutError (SSL read) | 120,580 ms | Hung server-side until the CLI's 120 s default timeout killed it |
| 4 | 11:20:09Z / 04:20:09 | openai/gpt-oss-20b | ok, HTTP 200 | 18,506 ms | Working route. Quirk: `content: null`, output in `reasoning`/`reasoning_content`; `finish_reason: length` at max-tokens 20 — needs generous token budget |

## Why the probe was slow

Not local egress: `GET /v1/models` returns in ~1–2 s, and the 410s
return in ~0.6 s. The slowness was exactly one call: the vision model
returned no bytes at all, so the wall time was the CLI's 120 s default
timeout, not model thinking time. Two compounding causes:

1. Stale catalog: `/v1/models` advertises models that no longer serve
   (llama-3.1-8b-instruct → 410 Gone). The catalog is not evidence of
   servability; only a real completion probe counts (standing rule
   since Oct 6).
2. Non-stationary availability: llama-3.2-11b-vision-instruct returned
   200 on Oct 6 and hangs on Oct 26. Model availability moves day to
   day; a model that worked once is not a standing route.
3. The 120 s default timeout turns any hung model into a 2-minute
   stall. That single default was the whole "probe is slow" symptom.

Auth is NOT the problem: errors are 410/timeout, never 401/403, and
`/v1/models` works. A credential reconnect would change nothing.

## What makes it better (applied for V2)

1. `--timeout 30` on every call: a hung model costs 30 s max, not 120 s.
2. Use only models with a recent 200: `openai/gpt-oss-20b` (200 on
   Oct 6–7 and again 2026-10-26 11:20:09Z). Skip retired IDs
   (llama-3.1-8b), vision models for text work, and historically
   hanging IDs (deepseek-v4.1-flash).
3. Read `reasoning_content` as fallback when `content` is null, and
   set a generous max-tokens budget so answers are not length-cut.
4. Batch judgments (20 decisions/call) instead of one call per
   decision: per-call latency (~19 s for gpt-oss-20b) dominates, so
   batching cuts total wait roughly 20×.
5. Fallback route if direct NIM chat degrades again: the ai-router
   Nvidia lane (healthy Oct 11 with gpt-oss-20b, rpmLimit 40,
   161 successes / 23 failures that week) — a different path to the
   same Nvidia compute. Embeddings (`nvidia/nemotron-3-embed-1b`,
   HTTP 200) is live but is not chat and cannot do judgments.
6. What will NOT help: longer timeouts (worse), retrying dead model
   IDs, credential reconnect (not an auth failure), parallel calls
   (shared 39 RPM quota; a hung model still hangs, and 429 risk rises).
