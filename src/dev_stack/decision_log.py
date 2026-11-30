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

    Args:
        value: Raw cell text.

    Returns:
        The cleaned cell text.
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

    Args:
        path: Log file. It and its parent folders are created when missing.
        phase: Workflow phase, such as `start` or `verification`.
        decision: What was decided.
        why: Reason for the decision.
        evidence: Pointer to proof, such as a commit SHA, file path or command.
        result: Outcome as observed.
        now: Timestamp to write instead of the current UTC time.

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
    """Run `dev-stack log FILE PHASE DECISION WHY EVIDENCE RESULT`.

    Args:
        argv: The six arguments after the command name.

    Returns:
        0 on success, 1 when the text fails the slop check, 2 on a wrong argument count.
    """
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
