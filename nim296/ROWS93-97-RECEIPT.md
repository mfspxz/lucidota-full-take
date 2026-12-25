# NIM-296 rows 93–97 custody receipt (2026-12-24)

Verified by `verify_custody_rows93_97.py` (read-only) + executed tests:
- 93: `full-take/db/graph-v4.db` integrity_check=ok, nodes=4612 edges=580,
  matching `graph/v4-audit.json` totals; .sig files present. Consumer
  wiring beyond custody remains UNKNOWN (no live consumer asserted).
- 94: no `drive-handoff/` dir exists; the LUCIDOTA-CM bundle is
  `~/workspace/rfc-cm-001/` (RFC + STATUS + cm/ + out/, signed).
- 95: `rfc-cm-001/cm` builds and tests: `cargo test --offline -j1` 7/7
  acceptance tests pass (wo_acceptance).
- 96: `cm/out/inventory.json` has 32 entries, not 38 — completeness claim
  DISPROVEN as stated; `audit.json` first_bad_seq=null with 6 explicit
  exceptions (recorded-not-rerun statuses etc.). Receipt, not proof of 38.
- 97: capreg-serve located: `capability-registry/src/bin/serve.rs`;
  `cargo test --offline -j1` in capability-registry 4/4 pass. Live socket
  state not asserted (registry.jsonl/serve.log dirty from live service,
  untouched).
