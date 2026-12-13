"""Prove the import on real chats: a fresh workspace, import twice, save the counts.

Restart ticket 3. The import was shown to work on the real export once
(28 Oct, 1,158 chats, 0 failures), but nobody recorded what happens when the
same export is imported a second time. The promise (CLAUDE.md requirement C)
is that identical material adds **zero** logical records and asks for **zero**
model calls. This script checks that promise end to end, on whatever export
the settings point at, and writes a counts-only report you can commit.

What it does:

1. Makes a brand-new workspace under ``<workspace>/prove-import/<time>/``, so
   your everyday workspace is never touched and every run starts clean.
2. Imports the export once, then imports the very same export again.
3. Counts the rows of every database table before and after the second
   import. Only the import ledger (one row per import attempt) may grow.
4. Writes a JSON report with numbers and table names only. No titles, no
   file names, no message text, no paths: the report is safe to commit to a
   public repository.

Why the row counts as well as the import report: the report is the importer
describing itself. Counting the tables is an independent check, so a bug
that under-reports new rows would still be caught.

Run it with ``PROVE_IMPORT.bat`` (Windows, double-click) or::

    python -m knowledge_engine.devtools.prove_import --config ke.toml

Talking points:
    - "Re-importing my whole history has to add nothing. I don't trust the
      importer's own report for that, so the proof also counts every table."
    - "The proof writes numbers only, so I can publish it without leaking
      a single chat title."
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, func, select

from knowledge_engine.importer import import_source
from knowledge_engine.importer.report import ImportReport
from knowledge_engine.infrastructure.db import create_sqlite_engine, database_path
from knowledge_engine.infrastructure.migrations.tables import all_tables
from knowledge_engine.settings import Settings, load_settings

REPORT_VERSION = "prove-import-v1"
DEFAULT_OUT = Path("docs/evaluation/IMPORT_REAL.json")

# Tables that record each import *attempt*, so a second import adds a row by
# design. Everything else must stay exactly the same size.
LEDGER_TABLES = frozenset({"import_batches", "import_batch_files"})


def _table_counts(engine: Engine) -> dict[str, int]:
    """Row count of every table the engine defines (names only, no contents)."""
    metadata = all_tables()
    with engine.connect() as connection:
        return {
            name: int(connection.scalar(select(func.count()).select_from(table)) or 0)
            for name, table in sorted(metadata.tables.items())
        }


def _run_summary(report: ImportReport, seconds: float) -> dict[str, Any]:
    """The numbers from one import report. Picked field by field, never dumped whole.

    Picking fields one by one is deliberate: if the report ever gains a field
    holding a file name or a title, it can't slip into a public file by accident.
    """
    data = report.to_dict()
    integrity = data.get("integrity", {})
    summary = data.get("summary", {})
    media = data.get("media", {})
    return {
        "status": data.get("status"),
        "format_id": data.get("format_id"),
        "seconds": round(seconds, 1),
        "conversations": dict(data.get("conversations", {})),
        "messages": dict(data.get("messages", {})),
        "changed_revisions": data.get("changed_revisions", 0),
        "new_branches": data.get("new_branches", 0),
        "raw_observations": data.get("raw_observations", 0),
        "search_indexed": data.get("search_indexed", 0),
        "model_calls_triggered": data.get("model_calls_triggered", 0),
        "files": dict(data.get("files", {})),
        "media": {k: media.get(k, 0) for k in ("new_assets", "new_blobs", "new_occurrences")},
        "failed": summary.get("failed", 0),
        "missing_assets": summary.get("missing_assets", 0),
        "asset_problems": summary.get("asset_problems", 0),
        "candidate_duplicates": summary.get("candidate_duplicates", 0),
        "integrity": {
            "reconciled": integrity.get("reconciled"),
            "mismatches": len(integrity.get("mismatches", [])),
            "conversations": dict(integrity.get("conversations", {})),
            "source": dict(integrity.get("source", {})),
            "stored": dict(integrity.get("stored", {})),
            "unparsed_parts": integrity.get("unparsed_parts", 0),
        },
        "raw_tree_unchanged": data.get("raw_tree_unchanged"),
    }


def _checks(
    first: dict[str, Any], second: dict[str, Any], deltas: dict[str, int]
) -> list[dict[str, Any]]:
    """Each promise as one named pass/fail line, with the number behind it."""
    grown = {t: n for t, n in deltas.items() if n and t not in LEDGER_TABLES}
    read = first["integrity"]["conversations"].get("read", 0)
    imported = first["integrity"]["conversations"].get("imported", 0)

    def line(name: str, ok: bool, measured: object) -> dict[str, Any]:
        return {"check": name, "passed": bool(ok), "measured": measured}

    return [
        line("first import succeeded", first["status"] == "succeeded", first["status"]),
        line("every chat read was imported", read == imported and read > 0, f"{imported}/{read}"),
        line("first import: 0 failures", first["failed"] == 0, first["failed"]),
        line(
            "first import: source and stored counts agree",
            first["integrity"]["reconciled"] is True,
            first["integrity"]["mismatches"],
        ),
        line("second import succeeded", second["status"] == "succeeded", second["status"]),
        line(
            "second import: 0 new chats",
            second["conversations"].get("new", 0) == 0,
            second["conversations"],
        ),
        line(
            "second import: 0 new or changed messages",
            second["messages"].get("new", 0) == 0 and second["changed_revisions"] == 0,
            second["messages"],
        ),
        line(
            "second import: 0 new images",
            not any(second["media"].values()),
            second["media"],
        ),
        line("second import: 0 model calls", second["model_calls_triggered"] == 0, 0),
        line("second import: no table grew except the import ledger", not grown, grown),
        line(
            "the export was only read",
            first["raw_tree_unchanged"] is True and second["raw_tree_unchanged"] is True,
            [first["raw_tree_unchanged"], second["raw_tree_unchanged"]],
        ),
    ]


def _git_commit() -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return out.stdout.strip()


def prove(settings: Settings, source: Path, account: str) -> dict[str, Any]:
    """Import ``source`` twice into a fresh workspace and return the counts-only report."""
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    fresh = settings.model_copy(
        update={"workspace_root": settings.workspace_root / "prove-import" / stamp}
    )
    fresh.workspace_root.mkdir(parents=True)

    started = time.perf_counter()
    first_report = import_source(source, account, settings=fresh)
    first = _run_summary(first_report, time.perf_counter() - started)

    engine = create_sqlite_engine(database_path(fresh))
    try:
        before = _table_counts(engine)
        started = time.perf_counter()
        second_report = import_source(source, account, settings=fresh)
        second = _run_summary(second_report, time.perf_counter() - started)
        after = _table_counts(engine)
    finally:
        engine.dispose()

    deltas = {t: after[t] - before.get(t, 0) for t in after}
    checks = _checks(first, second, deltas)
    return {
        "version": REPORT_VERSION,
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "commit": _git_commit(),
        "passed": all(c["passed"] for c in checks),
        "checks": checks,
        "first_import": first,
        "second_import": second,
        "table_rows_after_first_import": before,
        "table_growth_on_second_import": {t: n for t, n in deltas.items() if n},
    }


def main(argv: list[str] | None = None) -> int:
    """Command-line entry point. Exit 0 when every check passes, 1 otherwise."""
    parser = argparse.ArgumentParser(
        prog="prove_import", description="Import the real export twice and save counts only."
    )
    parser.add_argument("--config", type=Path, help="settings file (e.g. ke.toml)")
    parser.add_argument("--source", type=Path, help="the export (default: the first raw root)")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="where the JSON goes")
    args = parser.parse_args(argv)

    settings = load_settings(args.config)
    if args.source is None and not settings.raw_roots:
        print("No export given: pass --source, or add a [[raw_roots]] entry to ke.toml.")
        return 2
    source = args.source or settings.raw_roots[0].path
    if not source.exists():
        print("The export path doesn't exist. Check --source or ke.toml.")  # no path printed
        return 2

    result = prove(settings, source, settings.account_for(source))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for check in result["checks"]:
        print(f"{'PASS' if check['passed'] else 'FAIL'}  {check['check']}: {check['measured']}")
    print(f"\n{'PASSED' if result['passed'] else 'FAILED'}. Counts saved to {args.out.as_posix()}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
