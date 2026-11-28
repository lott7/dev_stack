"""Append-only TSV decision log for the `show-me-your-work` skill."""

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from dev_stack.slop_check import check_text

COLUMNS = ("ts", "phase", "decision", "why", "evidence", "result")
_FORMULA_PREFIXES = ("=", "+", "-", "@")
_SLOP_CHECKED = ("decision", "why", "result")


def sanitize_cell(value: str) -> str:
    """Make `value` safe as a single TSV cell.

    Tabs and newlines become spaces, and a leading `=`, `+`, `-` or `@` gets a single quote
    prefix so spreadsheets do not read the cell as a formula.
    """
    cleaned = " ".join(value.replace("\t", " ").replace("\r", " ").replace("\n", " ").split())
    if cleaned.startswith(_FORMULA_PREFIXES):
        return "'" + cleaned
    return cleaned


def append_row(
    path: Path,
    phase: str,
    decision: str,
    why: str,
    evidence: str,
    result: str,
    *,
    now: datetime | None = None,
) -> list[str]:
    """Append one stamped row to the log, writing the header on first use.

    Returns:
        The cells written, in column order.
    """
    stamp = (now or datetime.now(UTC)).strftime("%Y-%m-%dT%H:%M:%SZ")
    row = [stamp, *(sanitize_cell(v) for v in (phase, decision, why, evidence, result))]
    path.parent.mkdir(parents=True, exist_ok=True)
    needs_header = not path.exists() or path.stat().st_size == 0
    with path.open("a", encoding="utf-8", newline="") as handle:
        if needs_header:
            handle.write("\t".join(COLUMNS) + "\n")
        handle.write("\t".join(row) + "\n")
    return row


def run(argv: Sequence[str]) -> int:
    """Entry point for `dev-stack log FILE PHASE DECISION WHY EVIDENCE RESULT`."""
    if len(argv) != 6:
        print("usage: dev-stack log FILE PHASE DECISION WHY EVIDENCE RESULT")
        return 2
    path, phase, decision, why, evidence, result = argv
    cells = dict(zip(COLUMNS[1:], (phase, decision, why, evidence, result), strict=True))
    problems = [
        finding for column in _SLOP_CHECKED for finding in check_text(cells[column], f"<{column}>")
    ]
    if problems:
        for problem in problems:
            print(problem)
        return 1
    append_row(Path(path), phase, decision, why, evidence, result)
    return 0
