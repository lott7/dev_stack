"""Validate `SKILL.md` and `*.agent.md` frontmatter."""

import re
from collections.abc import Sequence
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_NAME = 64
MAX_DESCRIPTION = 1024


def parse_frontmatter(text: str) -> dict[str, str | list[str]] | None:
    """Parse single-line `key: value` frontmatter.

    Flow lists such as `['a', 'b']` become lists.

    Args:
        text: Full file text, starting with a `---` fenced block.

    Returns:
        The parsed fields, or None when the text has no terminated frontmatter block.
    """
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields: dict[str, str | list[str]] = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if not line.strip() or line.startswith((" ", "\t", "#")) or ":" not in line:
            continue
        key, _, raw = line.partition(":")
        value = raw.strip()
        if value.startswith("[") and value.endswith("]"):
            items = [_unquote(part.strip()) for part in value[1:-1].split(",") if part.strip()]
            fields[key.strip()] = items
        else:
            fields[key.strip()] = _unquote(value)
    return None


def _unquote(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        return value[1:-1]
    return value


def validate_skill(skill_file: Path) -> list[str]:
    """Validate one `SKILL.md`.

    Args:
        skill_file: Path to the `SKILL.md` file. Its folder name must equal the skill name.

    Returns:
        One message per problem found, empty when the file is valid.
    """
    problems: list[str] = []
    fields = parse_frontmatter(skill_file.read_text(encoding="utf-8"))
    if fields is None:
        return [f"{skill_file}: missing or unterminated frontmatter"]
    name = fields.get("name")
    if not isinstance(name, str) or not name:
        problems.append(f"{skill_file}: 'name' is required")
    else:
        if not NAME_RE.match(name) or len(name) > MAX_NAME:
            problems.append(
                f"{skill_file}: name '{name}' must be lowercase letters, digits, hyphens "
                f"(max {MAX_NAME})"
            )
        if name != skill_file.parent.name:
            problems.append(
                f"{skill_file}: name '{name}' must match folder '{skill_file.parent.name}'"
            )
    description = fields.get("description")
    if not isinstance(description, str) or not description:
        problems.append(f"{skill_file}: single-line 'description' is required")
    elif len(description) > MAX_DESCRIPTION:
        problems.append(f"{skill_file}: description exceeds {MAX_DESCRIPTION} characters")
    return problems


def validate_agent(agent_file: Path) -> list[str]:
    """Validate one `*.agent.md`.

    Args:
        agent_file: Path to the agent file. It must pin a `model`.

    Returns:
        One message per problem found, empty when the file is valid.
    """
    fields = parse_frontmatter(agent_file.read_text(encoding="utf-8"))
    if fields is None:
        return [f"{agent_file}: missing or unterminated frontmatter"]
    problems: list[str] = []
    description = fields.get("description")
    if not isinstance(description, str) or not description:
        problems.append(f"{agent_file}: single-line 'description' is required")
    model = fields.get("model")
    if not model:
        problems.append(f"{agent_file}: 'model' is required so each reviewer pins a model")
    return problems


def validate_tree(root: Path) -> list[str]:
    """Validate every skill and agent file under `root/skills` and `root/agents`.

    Args:
        root: Repository root that holds the `skills` and `agents` folders.

    Returns:
        One message per problem found, empty when the tree is valid.
    """
    problems: list[str] = []
    skills_dir = root / "skills"
    if skills_dir.is_dir():
        for folder in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
            skill_file = folder / "SKILL.md"
            if skill_file.is_file():
                problems.extend(validate_skill(skill_file))
            else:
                problems.append(f"{folder}: missing SKILL.md")
    agents_dir = root / "agents"
    if agents_dir.is_dir():
        for agent_file in sorted(agents_dir.glob("*.agent.md")):
            problems.extend(validate_agent(agent_file))
    return problems


def run(argv: Sequence[str]) -> int:
    """Run `dev-stack validate-skills [ROOT]`.

    Args:
        argv: Optional root folder. Defaults to the current directory.

    Returns:
        1 when any problem was printed, otherwise 0.
    """
    root = Path(argv[0]) if argv else Path.cwd()
    problems = validate_tree(root)
    for problem in problems:
        print(problem)
    return 1 if problems else 0
