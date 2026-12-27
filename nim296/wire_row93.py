#!/usr/bin/env python3
"""NIM-296 row 93 wire/crash/production-E2E (night lane S).

Row 93 = full-take graph v4 (db/graph-v4.db: nodes/edges/receipts,
merge seal recompute, per-URL audit). Consumer harness over the
real Db, read-only: python sqlite3 and sqlite3 CLI transports give
equal counts/kind/relation projections; counts match
graph/v4-audit.json; six slice receipt chains link GENESIS->head
with no orphan edges; merge seal recomputes from
merge-receipt.jsonl (canon sha256, seal field excluded per
build-exhaustive.py); per-URL audit joins docs->nodes/edges.
Mutation/denial on a temp copy: tampered receipt prev_hash breaks
the chain check, tampered merge payload breaks the seal.
Crash: SIGKILL a writer mid-transaction on a temp copy; integrity
ok and counts unchanged after reopen. Live Db never written.
No NIM. Run: python3 nim296/wire_row93.py
"""
import hashlib
import json
import os
import shutil
import signal
import sqlite3
import subprocess
import sys
import tempfile
import time

W = os.path.expanduser("~/workspace")
DB = f"{W}/full-take/db/graph-v4.db"
AUDIT = f"{W}/full-take/graph/v4-audit.json"
MERGE = f"{W}/full-take/merge-receipt.jsonl"
fail = []
checks = 0


def check(name, cond, detail=""):
    global checks
    checks += 1
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        fail.append(name)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(",", ":"))


def chain_breaks(con):
    rows = con.execute(
        "SELECT seq, record_id, prev_hash, receipt_hash FROM receipts "
        "ORDER BY seq").fetchall()
    breaks, prev = [], None
    for seq, rid, ph, rh in rows:
        if ph != prev and ph != "GENESIS":
            breaks.append((seq, rid))
        prev = rh
    genesis = sum(1 for _, _, ph, _ in rows if ph == "GENESIS")
    return breaks, genesis, rows[-1][3] if rows else None


def main():
    audit = json.load(open(AUDIT))
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    check("93 integrity", con.execute(
        "PRAGMA integrity_check").fetchone()[0] == "ok")
    counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("nodes", "edges", "receipts", "docs")}
    check("93 counts", counts == {"nodes": 4612, "edges": 580,
                                  "receipts": 101, "docs": 91},
          str(counts))
    check("93 counts match audit",
          counts["nodes"] == audit["total_nodes"]
          and counts["edges"] == audit["total_edges"]
          and counts["docs"] == audit["distinct_urls"])
    kinds = dict(con.execute(
        "SELECT kind, COUNT(*) FROM nodes GROUP BY kind").fetchall())
    check("93 node kinds", kinds == {"assertion": 1940,
                                     "contradiction": 52,
                                     "entity": 1721, "relation": 899},
          str(kinds))
    orphans = con.execute(
        "SELECT (SELECT COUNT(*) FROM edges e LEFT JOIN nodes n "
        "ON n.id=e.from_id WHERE n.id IS NULL) + "
        "(SELECT COUNT(*) FROM edges e LEFT JOIN nodes n "
        "ON n.id=e.to_id WHERE n.id IS NULL)").fetchone()[0]
    check("93 zero orphan edges", orphans == 0, str(orphans))
    breaks, genesis, head = chain_breaks(con)
    check("93 six slice chains + merge link clean",
          breaks == [] and genesis == 7,
          f"breaks={breaks} genesis={genesis}")
    # per-URL audit: docs join nodes/edges for one pinned URL
    url = "http://arxiv.org/abs/2206.13223"
    per_url = con.execute(
        "SELECT (SELECT COUNT(*) FROM nodes WHERE doc_url=?), "
        "(SELECT COUNT(*) FROM edges WHERE doc_id=?), "
        "(SELECT status FROM docs WHERE url=?)",
        (url, url, url)).fetchone()
    check("93 per-URL audit", per_url[0] > 0 and per_url[1] > 0
          and per_url[2] == "full", str(per_url))
    merge_row = con.execute(
        "SELECT digest, receipt_hash FROM receipts "
        "WHERE record_id='full-take-merge'").fetchone()
    con.close()

    # Transport equivalence: sqlite3 CLI read-only, same projection.
    cli = subprocess.run(
        ["sqlite3", "-readonly", DB,
         "SELECT (SELECT COUNT(*) FROM nodes),"
         "(SELECT COUNT(*) FROM edges),"
         "(SELECT COUNT(*) FROM receipts),"
         "(SELECT COUNT(*) FROM docs);"],
        capture_output=True, text=True, timeout=60)
    check("93 CLI transport equal counts",
          cli.returncode == 0
          and cli.stdout.strip() == "4612|580|101|91",
          cli.stdout.strip() + cli.stderr.strip())

    # Merge seal recompute from merge-receipt.jsonl.
    env = json.loads(open(MERGE).read().strip().splitlines()[-1])
    seal = env.pop("seal", None)
    recomputed = hashlib.sha256(canon(env).encode()).hexdigest()
    check("93 merge seal recomputes",
          seal == recomputed == merge_row[1],
          f"{str(seal)[:12]} vs {recomputed[:12]}")
    check("93 merge digest pinned", len(merge_row[0]) == 64)

    tmp = tempfile.mkdtemp(prefix="row93-wire-")
    copy = os.path.join(tmp, "graph-v4.db")
    shutil.copy(DB, copy)
    # Denial/mutation: tampered prev_hash breaks chain check.
    c2 = sqlite3.connect(copy)
    c2.execute("UPDATE receipts SET prev_hash='tampered' WHERE seq=50")
    c2.commit()
    breaks2, _, _ = chain_breaks(c2)
    check("93 tampered prev_hash detected", len(breaks2) >= 1,
          str(breaks2))
    c2.close()
    # Tampered merge payload breaks seal.
    env2 = dict(env)
    env2["actor"] = "tampered"
    check("93 tampered merge payload seal mismatch",
          hashlib.sha256(canon(env2).encode()).hexdigest() != seal)

    # Crash: SIGKILL writer mid-transaction on a fresh copy.
    shutil.copy(DB, copy)
    writer = subprocess.Popen(
        [sys.executable, "-c",
         "import sqlite3,time;"
         f"c=sqlite3.connect({copy!r});"
         "c.execute('BEGIN IMMEDIATE');"
         "c.execute(\"INSERT INTO nodes VALUES ('crash-x','entity',"
         "'u','{}')\");"
         "time.sleep(30)"])
    time.sleep(1.0)
    writer.send_signal(signal.SIGKILL)
    writer.wait(timeout=10)
    c3 = sqlite3.connect(f"file:{copy}?mode=ro", uri=True)
    check("93 SIGKILL writer integrity ok", c3.execute(
        "PRAGMA integrity_check").fetchone()[0] == "ok")
    check("93 SIGKILL uncommitted insert absent",
          c3.execute("SELECT COUNT(*) FROM nodes").fetchone()[0] == 4612
          and c3.execute("SELECT COUNT(*) FROM nodes "
                         "WHERE id='crash-x'").fetchone()[0] == 0)
    c3.close()
    shutil.rmtree(tmp)
    print(f"RESULT {'FAIL ' + ','.join(fail) if fail else 'all pass'} "
          f"({checks} checks)")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
