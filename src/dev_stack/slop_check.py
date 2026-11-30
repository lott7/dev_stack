"""Mechanical checks for the `unslop` skill: dashes, curly quotes and banned vocabulary."""

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

ESCAPE_MARKER = "slop-ok"

_CHAR_RULES: tuple[tuple[str, str, str], ...] = (
    ("S1", "\u2014", "em dash; use a comma, colon, period or parentheses"),
    ("S2", "\u2013", "en dash; use a hyphen or the word 'to'"),
    ("S3", "\u2018\u2019\u201c\u201d", "curly quote; use a straight quote"),
)

BANNED_WORDS: tuple[str, ...] = (
    r"delv(?:e|es|ed|ing)",
    r"tapestry",
    r"testament to",
    r"pivotal",
    r"seamless(?:ly)?",
    r"leverag(?:e|es|ed|ing)",
    r"utiliz(?:e|es|ed|ing)",
    r"furthermore",
    r"moreover",
    r"in conclusion",
    r"it(?:'s| is) worth noting",
    r"it is important to note",
    r"in today's",
    r"ever-evolving",
    r"cutting-edge",
    r"game-changer",
    r"unlock(?:s|ed|ing)? the",
    r"elevat(?:e|es|ed|ing)",
    r"showcas(?:e|es|ed|ing)",
    r"underscor(?:e|es|ed|ing)",
    r"intricate",
    r"realm",
)

_BANNED_RE = re.compile(r"\b(?:" + "|".join(BANNED_WORDS) + r")\b", re.IGNORECASE)


@dataclass(frozen=True)
class Finding:
    """One rule violation at a position in a text.

    Attributes:
        source: Label of the checked text, normally the file path.
        line: 1-based line number.
        rule: Rule id, `S1` to `S4`.
        message: What is wrong and how to fix it.
    """

    source: str
    line: int
    rule: str
    message: str

    def __str__(self) -> str:
        """Format the finding for terminal output.

        Returns:
            Text in the form `source:line: rule message`.
        """
        return f"{self.source}:{self.line}: {self.rule} {self.message}"


def check_text(
    text: str, source: str = "<text>", *, skip_git_comments: bool = False
) -> list[Finding]:
    """Return every slop finding in `text`.

    Args:
        text: Text to check.
        source: Label used in findings, normally the file path.
        skip_git_comments: Ignore lines starting with `#`, as git does in commit messages.

    Returns:
        Findings in line order. A line containing `slop-ok` is skipped.
    """
    findings: list[Finding] = []
    for number, line in enumerate(text.splitlines(), start=1):
        if skip_git_comments and line.startswith("#"):
            continue
        if ESCAPE_MARKER in line:
            continue
        for rule, chars, message in _CHAR_RULES:
            if any(char in line for char in chars):
                findings.append(Finding(source, number, rule, message))
        match = _BANNED_RE.search(line)
        if match:
            findings.append(Finding(source, number, "S4", f"banned vocabulary '{match.group(0)}'"))
    return findings


def check_files(paths: Iterable[Path], *, commit_msg: bool = False) -> list[Finding]:
    """Check each file as UTF-8 text.

    Args:
        paths: Files to check.
        commit_msg: Treat the files as commit messages and skip `#` comment lines.

    Returns:
        Findings from all files, in file then line order.
    """
    findings: list[Finding] = []
    for path in paths:
        text = path.read_text(encoding="utf-8", errors="replace")
        findings.extend(check_text(text, str(path), skip_git_comments=commit_msg))
    return findings


def run(argv: Sequence[str]) -> int:
    """Run `dev-stack slop-check [--commit-msg] FILE...`.

    Args:
        argv: Optional `--commit-msg` flag followed by the files to check.

    Returns:
        1 when any finding was printed, otherwise 0.
    """
    commit_msg = "--commit-msg" in argv
    paths = [Path(arg) for arg in argv if arg != "--commit-msg"]
    findings = check_files(paths, commit_msg=commit_msg)
    for finding in findings:
        print(finding)
    return 1 if findings else 0
