"""Tests for the decision log helper."""

from datetime import UTC, datetime
from pathlib import Path

from dev_stack.decision_log import COLUMNS, append_row, run, sanitize_cell

NOW = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


def test_header_written_once_and_rows_appended(tmp_path: Path) -> None:
    log = tmp_path / ".audit" / "task.tsv"
    append_row(log, "start", "begin", "kickoff", "abc1234", "ok", now=NOW)
    append_row(log, "build", "pick sqlite", "no server needed", "db.py:10", "ok", now=NOW)
    lines = log.read_text(encoding="utf-8").splitlines()
    assert lines[0].split("\t") == list(COLUMNS)
    assert len(lines) == 3
    assert lines[1].startswith("2026-01-02T03:04:05Z\tstart\t")


def test_tabs_and_newlines_are_stripped(tmp_path: Path) -> None:
    log = tmp_path / "decisions.tsv"
    row = append_row(log, "p", "a\tb\nc", "why", "ev", "res", now=NOW)
    assert row[2] == "a b c"
    assert all(len(line.split("\t")) == len(COLUMNS) for line in log.read_text().splitlines())


def test_formula_prefixes_are_escaped() -> None:
    for prefix in "=+-@":
        assert sanitize_cell(f"{prefix}SUM(A1)") == f"'{prefix}SUM(A1)"
    assert sanitize_cell("plain") == "plain"


def test_run_rejects_slop_and_writes_nothing(tmp_path: Path) -> None:
    log = tmp_path / "decisions.tsv"
    assert run([str(log), "p", "decision", "because \u2014 reasons", "ev", "ok"]) == 1
    assert not log.exists()


def test_run_appends_clean_row(tmp_path: Path) -> None:
    log = tmp_path / "decisions.tsv"
    assert run([str(log), "p", "decision", "reason", "ev", "ok"]) == 0
    assert len(log.read_text(encoding="utf-8").splitlines()) == 2
