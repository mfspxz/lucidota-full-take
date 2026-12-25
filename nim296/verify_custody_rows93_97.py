#!/usr/bin/env python3
"""NIM-296 rows 93-97 custody verification (C1+C2). Read-only."""
import hashlib, json, os, sqlite3, sys
W = os.path.expanduser("~/workspace")
fail = []
def check(name, cond, detail=""):
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond: fail.append(name)

# Row 93: graph-v4.db integrity + counts match v4-audit.json
p = f"{W}/full-take/db/graph-v4.db"
con = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
check("93 integrity", con.execute("PRAGMA integrity_check").fetchone()[0] == "ok")
nodes = con.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
edges = con.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
con.close()
audit = json.load(open(f"{W}/full-take/graph/v4-audit.json"))
check("93 counts match audit", (nodes, edges) == (audit["total_nodes"], audit["total_edges"]),
      f"db=({nodes},{edges}) audit=({audit['total_nodes']},{audit['total_edges']})")
check("93 sig present", os.path.exists(p + ".sig") and os.path.exists(f"{W}/full-take/graph/v4-audit.json.sig"))

# Row 94: LUCIDOTA-CM bundle located at rfc-cm-001 (no drive-handoff dir)
for f in ["rfc-cm-001/RFC-LUCIDOTA-CM-001-2026-10-25.md", "rfc-cm-001/STATUS.md",
          "rfc-cm-001/cm/Cargo.toml", "rfc-cm-001/cm/out/audit.json"]:
    check(f"94 {f}", os.path.exists(f"{W}/{f}"))
check("94 drive-handoff dir absent (bundle is rfc-cm-001)", not os.path.exists(f"{W}/drive-handoff"))

# Row 95: cm sources present (tests executed separately: cargo test 7/7)
srcs = [f for f in os.listdir(f"{W}/rfc-cm-001/cm/src") if f.endswith(".rs")]
check("95 cm src modules", len(srcs) >= 13, f"{len(srcs)} modules")

# Row 96: inventory/audit — 32 entries recorded, NOT 38; audit exceptions explicit
inv = json.load(open(f"{W}/rfc-cm-001/cm/out/inventory.json"))
check("96 inventory count is 32 not 38", len(inv) == 32, f"len={len(inv)}")
ca = json.load(open(f"{W}/rfc-cm-001/cm/out/audit.json"))
check("96 audit first_bad_seq None", ca["first_bad_seq"] is None)
check("96 audit exceptions recorded", len(ca["exceptions"]) >= 6, f"{len(ca['exceptions'])} exceptions")
for f in ["inventory.json", "audit.json"]:
    fp = f"{W}/rfc-cm-001/cm/out/{f}"
    print("INFO 96", f, hashlib.sha256(open(fp, 'rb').read()).hexdigest()[:16])

# Row 97: capreg-serve located in capability-registry
check("97 capreg-serve source", os.path.exists(f"{W}/capability-registry/src/bin/serve.rs"))
check("97 registry present", os.path.exists(f"{W}/capability-registry/registry.jsonl"))

print("RESULT", "FAIL " + ",".join(fail) if fail else "all custody checks passed")
sys.exit(1 if fail else 0)
