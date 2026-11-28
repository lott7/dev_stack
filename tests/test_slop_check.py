"""Tests for the mechanical slop checks."""

from pathlib import Path

from dev_stack.slop_check import check_text, run


def test_flags_dashes_quotes_and_vocabulary() -> None:
    text = "Fast \u2014 really.\nPages 1\u20135.\nHe said \u201chi\u201d.\nWe delve into it.\n"
    rules = [finding.rule for finding in check_text(text)]
    assert rules == ["S1", "S2", "S3", "S4"]


def test_clean_text_has_no_findings() -> None:
    assert check_text("Plain text, with a hyphen-ated word and 'straight' quotes.") == []


def test_escape_marker_skips_line() -> None:
    assert check_text("quote the em dash \u2014 slop-ok") == []


def test_vocabulary_matches_whole_words_only() -> None:
    assert check_text("The realmlike thing is fine.") == []


def test_commit_message_comment_lines_are_ignored(tmp_path: Path) -> None:
    message = tmp_path / "COMMIT_EDITMSG"
    message.write_text("Add feature\n\n# delve \u2014 comment from git\n", encoding="utf-8")
    assert run(["--commit-msg", str(message)]) == 0


def test_run_reports_failure(tmp_path: Path) -> None:
    doc = tmp_path / "doc.md"
    doc.write_text("This is a game-changer.\n", encoding="utf-8")
    assert run([str(doc)]) == 1
