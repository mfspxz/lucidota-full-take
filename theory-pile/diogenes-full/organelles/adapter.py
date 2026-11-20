#!/usr/bin/env python3
"""diogenes Tier B adapter — thin JSON-lines bridge into the organelle host.

The host's unix-socket surface spawns this script and speaks JSON-lines:
  in:  {"organelle": "ds|dr|dm|df", "op": "<op>", "input": {...}}
  out: {"ok": true, "output": {...}} | {"ok": false, "error": "..."}

Computation stays in Python; authority, receipts, kill, and envelopes are
enforced by the organelle-host. Tier C units (rf, wk) are declared-only and
are NOT served by this adapter.

DB/API-gated ops (ds.*, dr.*) return an honest error when their backend is
unreachable — never a faked result.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import traceback
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))

_DISPATCH: dict[tuple[str, str], object] = {}


def handler(organelle: str, op: str):
    def deco(fn):
        _DISPATCH[(organelle, op)] = fn
        return fn

    return deco


def _fail(msg: str) -> dict:
    return {"ok": False, "error": msg}


# ─── diogenes-membrane (dm) — pure, deterministic ────────────────────────

from core.language_membrane import (  # noqa: E402
    rag_exact_quotes,
    route_inbound_text,
    weave_output,
)


@handler("dm", "route_inbound_text")
def _dm_route(inp: dict) -> dict:
    return route_inbound_text(
        inp["text"],
        enclave_id=inp.get("enclave_id", "language_membrane"),
        k=int(inp.get("k", 5)),
    )


@handler("dm", "rag_exact_quotes")
def _dm_rag(inp: dict) -> dict:
    return {"quotes": rag_exact_quotes(inp["query"], inp["vault_texts"], k=int(inp.get("k", 3)))}


@handler("dm", "weave_output")
def _dm_weave(inp: dict) -> dict:
    return weave_output(
        deterministic_template=inp["deterministic_template"],
        rag_quotes=inp.get("rag_quotes", []),
        deepseek_synthesis=inp["deepseek_synthesis"],
        fairyfuse_context=inp.get("fairyfuse_context"),
    )


# ─── diogenes-fairyfuse (df) — deterministic, stdlib-only ───────────────

from services.fairyfuse.fairyfuse_backend import (  # noqa: E402
    FairyFuseResidentEngine,
    route_command,
)


@handler("df", "route")
def _df_route(inp: dict) -> dict:
    return route_command(
        inp["raw_command"], inp["normalized_intent"], inp.get("context", {})
    ).to_dict()


@handler("df", "weights_receipt")
def _df_weights(inp: dict) -> dict:
    eng = FairyFuseResidentEngine().load()
    try:
        return eng.weights_receipt().to_dict()
    finally:
        eng.close()


# ─── diogenes-spine (ds) — Postgres-gated, via subprocess CLI ───────────

def _spine_cli(argv: list[str]) -> dict:
    try:
        proc = subprocess.run(
            [sys.executable, str(REPO / "src" / "spine.py"), *argv],
            capture_output=True,
            text=True,
            timeout=int(os.environ.get("SPINE_TIMEOUT_S", "3600")),
            cwd=str(REPO / "src"),
        )
    except FileNotFoundError:
        return _fail("spine CLI unavailable")
    except subprocess.TimeoutExpired:
        return _fail("spine CLI timed out")
    if proc.returncode != 0:
        return _fail(f"spine CLI failed: {proc.stderr[-2000:]}")
    try:
        return {"result": json.loads(proc.stdout)}
    except json.JSONDecodeError:
        return {"result": proc.stdout.strip()}


@handler("ds", "init_db")
def _ds_init(inp: dict) -> dict:
    argv = ["--init-db"]
    if inp.get("dsn"):
        argv += ["--dsn", inp["dsn"]]
    return _spine_cli(argv)


@handler("ds", "ingest")
def _ds_ingest(inp: dict) -> dict:
    argv = [inp["root"]]
    if inp.get("dsn"):
        argv += ["--dsn", inp["dsn"]]
    return _spine_cli(argv)


# ─── diogenes-router (dr) — model-gated ─────────────────────────────────

import core.model_router as _router  # noqa: E402


@handler("dr", "embed")
def _dr_embed(inp: dict) -> dict:
    try:
        return {"embeddings": _router.embed(inp["texts"])}
    except Exception as exc:  # models/endpoints missing -> honest error
        return _fail(f"router embed unavailable: {exc}")


@handler("dr", "ner_encode")
def _dr_ner(inp: dict) -> dict:
    try:
        return {"encoded": _router.ner_encode(inp["texts"])}
    except Exception as exc:
        return _fail(f"router ner_encode unavailable: {exc}")


@handler("dr", "docparse")
def _dr_docparse(inp: dict) -> dict:
    try:
        return {"parsed": _router.docparse(inp["paths"])}
    except Exception as exc:
        return _fail(f"router docparse unavailable: {exc}")


# ─── main loop ──────────────────────────────────────────────────────────

def serve_one(line: str) -> dict:
    try:
        req = json.loads(line)
    except json.JSONDecodeError as exc:
        return _fail(f"bad JSON: {exc}")
    key = (req.get("organelle"), req.get("op"))
    fn = _DISPATCH.get(key)
    if fn is None:
        return _fail(f"unknown organelle/op: {key[0]}/{key[1]} (Tier C units are declared-only)")
    try:
        out = fn(req.get("input", {}) or {})
    except KeyError as exc:
        return _fail(f"missing required input: {exc}")
    except Exception:
        return _fail(f"adapter exception: {traceback.format_exc(limit=3)}")
    if isinstance(out, dict) and "ok" in out and "error" in out and not out["ok"]:
        return out  # honest backend-unavailable error, pass through
    return {"ok": True, "output": out}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        sys.stdout.write(json.dumps(serve_one(line)) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
