"""Restart ticket 3: the import proof passes on a synthetic export and writes numbers only."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from knowledge_engine.devtools import prove_import
from knowledge_engine.settings import load_settings

EXPORT = Path(__file__).parents[1] / "fixtures" / "e2e" / "export.zip"


def test_importing_twice_adds_nothing_and_the_report_is_counts_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("KE_WORKSPACE_ROOT", str(tmp_path / "ws"))
    out = tmp_path / "IMPORT_REAL.json"

    assert prove_import.main(["--source", str(EXPORT), "--out", str(out)]) == 0

    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["passed"] and all(c["passed"] for c in report["checks"])
    assert report["first_import"]["conversations"] == {"new": 5}
    assert report["second_import"]["conversations"] == {"unchanged": 5}
    # Only the ledger rows for the second attempt appear.
    assert set(report["table_growth_on_second_import"]) <= prove_import.LEDGER_TABLES
    # Nothing private: every fixture title starts with "Synthetic", and no path is kept.
    text = out.read_text(encoding="utf-8")
    assert "Synthetic" not in text and str(tmp_path) not in text and "export.zip" not in text
    assert "Synthetic" not in capsys.readouterr().out
    # The everyday workspace stays empty: the proof used its own fresh folder.
    assert [p.name for p in (tmp_path / "ws").iterdir()] == ["prove-import"]


def test_a_second_import_that_adds_rows_fails_the_check() -> None:
    first = {
        "status": "succeeded",
        "failed": 0,
        "raw_tree_unchanged": True,
        "integrity": {
            "conversations": {"read": 2, "imported": 2},
            "reconciled": True,
            "mismatches": 0,
        },
    }
    second = {
        "status": "succeeded",
        "conversations": {"unchanged": 2},
        "messages": {"unchanged": 4},
        "changed_revisions": 0,
        "media": {"new_assets": 0},
        "model_calls_triggered": 0,
        "raw_tree_unchanged": True,
    }
    checks = prove_import._checks(first, second, {"conversations": 1, "import_batches": 1})
    failed = [c["check"] for c in checks if not c["passed"]]
    assert failed == ["second import: no table grew except the import ledger"]


def test_no_source_and_no_raw_root_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("KE_WORKSPACE_ROOT", str(tmp_path / "ws"))
    assert load_settings().raw_roots == ()
    assert prove_import.main(["--out", str(tmp_path / "x.json")]) == 2
    assert not (tmp_path / "x.json").exists()
