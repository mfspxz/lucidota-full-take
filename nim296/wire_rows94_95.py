#!/usr/bin/env python3
"""NIM-296 rows 94+95 wire/production-E2E (night lane O).

Row 94 = LUCIDOTA-CM reference bundle (rfc-cm-001, mock/reference
only, never a production issuer). Row 95 = CM-001 Rust implementation
(rfc-cm-001/cm, binary `cm`). The bundle's production-shaped consumer
is the cm demo pipeline: it hash-pins the RFC bundle into its graph,
runs the 12 work orders, and emits audit.json + a hash-chained
receipt chain. This harness drives the real binary in temp dirs:
demo stdout audit == out/audit.json == `cm verify out` counts
(equal stable receipt across entrypoints), bundle sha256 pinned to
the STATUS.md value, altered-bundle mutation moves the pinned
digest, tampered graph is a verify denial (exit 1, chain_ok=false),
SIGKILL mid-demo leaves a partial chain that still verifies, and a
fresh rerun completes with equal stable audit fields. Claim ceiling
kept: toy fixtures/RFC examples only, no live model call, not a
production proof. No NIM.
"""
import hashlib, json, os, shutil, signal, subprocess, sys, tempfile, time

W = os.path.expanduser("~/workspace")
RFC = f"{W}/rfc-cm-001/RFC-LUCIDOTA-CM-001-2026-10-25.md"
PINNED_SHA = "e63283ec1cfc4b43d7c68574205b5efec6afdc0f11be12373c549e3003462b97"
fail = []
checks = 0

def check(name, cond, detail=""):
    global checks
    checks += 1
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        fail.append(name)

def build_cm():
    env = {**os.environ, "PATH": os.path.expanduser("~/.cargo/bin") + ":" + os.environ["PATH"]}
    p = subprocess.run(
        ["cargo", "build", "--offline", "-j1", "--manifest-path", f"{W}/rfc-cm-001/cm/Cargo.toml"],
        capture_output=True, text=True, env=env)
    check("cm builds offline -j1", p.returncode == 0, p.stderr[-300:] if p.returncode else "")
    return f"{W}/rfc-cm-001/cm/target/debug/cm"

def layout(rfc_bytes):
    """tmp/RFC...md + tmp/work/out; demo cwd=tmp/work reads ../RFC."""
    tmp = tempfile.mkdtemp(prefix="cm-wire-")
    with open(os.path.join(tmp, "RFC-LUCIDOTA-CM-001-2026-10-25.md"), "wb") as f:
        f.write(rfc_bytes)
    work = os.path.join(tmp, "work")
    os.makedirs(os.path.join(work, "out"))
    return tmp, work

def demo(cm, work):
    p = subprocess.run([cm], cwd=work, capture_output=True, text=True, timeout=120)
    audit = json.loads(p.stdout) if p.returncode == 0 and p.stdout.strip() else {}
    return p, audit

def verify(cm, work):
    p = subprocess.run([cm, "verify", "out"], cwd=work, capture_output=True, text=True, timeout=60)
    return p

STABLE = ["graph_records", "receipts", "receipt_chain_ok", "first_bad_seq",
          "analogy_a_status", "analogy_b_status", "modes_diversity",
          "modes_independence", "prove_certificate", "negative_controls",
          "executor_provider_calls"]

def main():
    cm = build_cm()
    rfc_bytes = open(RFC, "rb").read()
    digest = hashlib.sha256(rfc_bytes).hexdigest()
    check("94 bundle sha256 pinned", digest == PINNED_SHA, digest[:16])
    check("94 bundle bytes", len(rfc_bytes) == 40507, str(len(rfc_bytes)))

    tmp, work = layout(rfc_bytes)
    p, audit = demo(cm, work)
    check("95 demo exit 0", p.returncode == 0, p.stderr[-300:])
    file_audit = json.load(open(os.path.join(work, "out", "audit.json")))
    check("95 stdout audit == file audit", audit == file_audit)
    check("94 audit pins bundle digest", audit.get("rfc", {}).get("sha256") == PINNED_SHA)
    check("95 chain ok", audit.get("receipt_chain_ok") is True and audit.get("first_bad_seq") is None)
    check("95 executor calls op-1=1 op-2=0 op-3=0",
          audit.get("executor_provider_calls") == {"op-1": 1, "op-2": 0, "op-3": 0},
          str(audit.get("executor_provider_calls")))

    v = verify(cm, work)
    check("95 verify exit 0", v.returncode == 0, v.stdout + v.stderr)
    check("95 verify counts == audit counts",
          f"graph_records={audit['graph_records']} receipts={audit['receipts']} chain_ok=true" in v.stdout,
          v.stdout.strip())

    # Rerun: equal stable audit fields (chain head/timestamps move).
    p2, audit2 = demo(cm, work)
    check("95 rerun stable fields equal",
          p2.returncode == 0 and all(audit2.get(k) == audit.get(k) for k in STABLE))

    # Denial: tampered graph record breaks the chain, verify refuses.
    graph = os.path.join(work, "out", "graph.jsonl")
    text = open(graph).read()
    open(graph, "w").write(text.replace("spend authorization", "spend authorizatioX", 1))
    v2 = verify(cm, work)
    check("95 tampered graph verify denial", v2.returncode == 1 and "chain_ok=false" in v2.stdout,
          v2.stdout.strip())
    shutil.rmtree(tmp)

    # Mutation: altered bundle copy moves the pinned digest.
    tmp, work = layout(rfc_bytes + b"\n<!-- lane-o mutation -->\n")
    p3, audit3 = demo(cm, work)
    check("94 altered bundle digest moves",
          p3.returncode == 0 and audit3.get("rfc", {}).get("sha256") != PINNED_SHA
          and audit3.get("rfc", {}).get("bytes") == len(rfc_bytes) + 26,
          str(audit3.get("rfc")))
    shutil.rmtree(tmp)

    # SIGKILL mid-demo (2.1s bitemporal sleep): partial chain on disk
    # still verifies; fresh rerun completes.
    tmp, work = layout(rfc_bytes)
    proc = subprocess.Popen([cm], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(0.7)
    proc.send_signal(signal.SIGKILL)
    proc.wait()
    v3 = verify(cm, work)
    check("95 SIGKILL partial chain verifies", v3.returncode == 0 and "chain_ok=true" in v3.stdout,
          v3.stdout.strip())
    p4, audit4 = demo(cm, work)
    check("95 post-kill rerun completes stable",
          p4.returncode == 0 and all(audit4.get(k) == audit.get(k) for k in STABLE))
    shutil.rmtree(tmp)

    print(f"RESULT {'FAIL ' + ','.join(fail) if fail else f'all {checks} checks passed'}")
    sys.exit(1 if fail else 0)

if __name__ == "__main__":
    main()
