"""The engine as PlumCraft sees it. The golden catalogue catches a renamed port, which would break
saved workflows: when a change is meant, `UPDATE_GOLDEN=1 uv run pytest` rewrites it."""

import json
import os
from pathlib import Path

from plumcraft_engine.cli import Local, hello
from plumcraft_engine.conformance import Run

from plumcraft_duckdb import DuckdbEngine

GOLDEN = Path(__file__).parent / "golden" / "schema.json"


def test_the_catalogue_matches_the_golden(engine):
    schema = engine.schema()
    got = {"wire_types": schema["wire_types"], "nodes": schema["nodes"]}
    if os.environ.get("UPDATE_GOLDEN"):
        GOLDEN.write_text(json.dumps(got, indent=2, sort_keys=True) + "\n")
    assert got == json.loads(GOLDEN.read_text("utf-8"))


def test_the_demo_runs_every_node(demo):
    conn = Local(DuckdbEngine)
    try:
        states = Run(conn, demo, "demo").states()
    finally:
        conn.close()
    assert states == {n: "done" for n in demo["nodes"]}


def test_the_acknowledgements_list_what_it_is_built_from():
    """The editor's Acknowledgements window: hello offers the capability, and the operation answers
    the licences of the SDK, of what the engine is built from, and of what those require."""
    conn = Local(DuckdbEngine)
    try:
        assert "acknowledgements" in hello(conn)["caps"]
        ack = conn.call("acknowledgements", {})
    finally:
        conn.close()
    names = {p["name"].lower() for g in ack["groups"] for p in g["packages"]}
    assert {"plumcraft-engine", "duckdb", "pytz"} <= names
    assert all(g["licence"] and g["text"].strip() for g in ack["groups"])
