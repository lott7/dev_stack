"""Tests for skill and agent validation."""

from pathlib import Path

from dev_stack.validate_skills import validate_tree

GOOD_SKILL = "---\nname: demo\ndescription: Does a thing. Use when asked.\n---\nBody\n"


def _skill(root: Path, folder: str, text: str) -> None:
    path = root / "skills" / folder
    path.mkdir(parents=True)
    (path / "SKILL.md").write_text(text, encoding="utf-8")


def test_valid_skill_and_agent(tmp_path: Path) -> None:
    _skill(tmp_path, "demo", GOOD_SKILL)
    agents = tmp_path / "agents"
    agents.mkdir()
    (agents / "a.agent.md").write_text(
        "---\ndescription: Reviewer\nmodel: ['GPT-5 (copilot)', 'GPT-4.1 (copilot)']\n---\nBody\n",
        encoding="utf-8",
    )
    assert validate_tree(tmp_path) == []


def test_name_must_match_folder(tmp_path: Path) -> None:
    _skill(tmp_path, "other", GOOD_SKILL)
    problems = validate_tree(tmp_path)
    assert any("must match folder" in problem for problem in problems)


def test_invalid_name_and_missing_description(tmp_path: Path) -> None:
    _skill(tmp_path, "Bad_Name", "---\nname: Bad_Name\n---\nBody\n")
    problems = validate_tree(tmp_path)
    assert any("lowercase" in problem for problem in problems)
    assert any("description" in problem for problem in problems)


def test_missing_frontmatter_and_missing_skill_file(tmp_path: Path) -> None:
    _skill(tmp_path, "demo", "no frontmatter\n")
    (tmp_path / "skills" / "empty").mkdir()
    problems = validate_tree(tmp_path)
    assert any("frontmatter" in problem for problem in problems)
    assert any("missing SKILL.md" in problem for problem in problems)


def test_agent_requires_model(tmp_path: Path) -> None:
    agents = tmp_path / "agents"
    agents.mkdir()
    (agents / "a.agent.md").write_text("---\ndescription: Reviewer\n---\nBody\n", encoding="utf-8")
    assert any("model" in problem for problem in validate_tree(tmp_path))
