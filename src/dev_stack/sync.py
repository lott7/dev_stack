"""Render the managed config files of a project from `dev_stack.toml` and the shared templates."""

import json
import re
import tomllib
from collections.abc import Sequence
from dataclasses import dataclass, field
from importlib import resources
from pathlib import Path
from typing import Any

from dev_stack import DEV_STACK_REF

CONFIG_NAME = "dev_stack.toml"
HYGIENE_REV = "v6.0.0"
RUFF_REV = "v0.16.0"
REUSABLE_WORKFLOW = f"lott7/dev_stack/.github/workflows/python-ci.yml@{DEV_STACK_REF}"
HOOKS_REPO = "https://github.com/lott7/dev_stack"
HOOKS_REV = "af40b43a2ed6052c3f1253067d1ea104466874ed"
GITIGNORE_BEGIN = "# >>> dev_stack managed (do not edit) >>>"
GITIGNORE_END = "# <<< dev_stack managed <<<"
GITIGNORE_LINES = ("decisions.tsv", ".audit/")

_TOP_KEYS = {
    "python",
    "src_dir",
    "src_on_path",
    "extra_checkouts",
    "install_command",
    "self_hosted",
    "large_file_kb",
    "hygiene_exclude",
    "ruff",
    "mypy",
    "slop",
}
_RUFF_KEYS = {"per_file_ignores", "ignore", "exclude"}
_MYPY_KEYS = {
    "files",
    "mypy_path",
    "explicit_package_bases",
    "ignore_missing_imports",
    "ignore_errors",
}
_SLOP_KEYS = {"exclude"}


class ConfigError(ValueError):
    """Raised when `dev_stack.toml` is missing or invalid."""


@dataclass
class Config:
    """Parsed `dev_stack.toml` with defaults applied."""

    python: str = "3.13"
    src_dir: str = "src"
    src_on_path: bool = False
    extra_checkouts: list[str] = field(default_factory=list)
    install_command: str = ""
    self_hosted: bool = False
    large_file_kb: int = 500
    hygiene_exclude: list[str] = field(default_factory=list)
    ruff_per_file_ignores: dict[str, list[str]] = field(default_factory=dict)
    ruff_ignore: list[str] = field(default_factory=list)
    ruff_exclude: list[str] = field(default_factory=list)
    mypy_files: list[str] = field(default_factory=list)
    mypy_path: list[str] = field(default_factory=list)
    mypy_explicit_package_bases: bool = False
    mypy_ignore_missing_imports: list[str] = field(default_factory=list)
    mypy_ignore_errors: list[str] = field(default_factory=list)
    slop_exclude: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        """Fill defaults that depend on other fields."""
        if not self.mypy_files:
            self.mypy_files = [self.src_dir]
        if not self.install_command:
            installs = [f"pip install -e ./_{repo.split('/')[-1]}" for repo in self.extra_checkouts]
            self.install_command = " && ".join([*installs, "pip install -e ."])


def _unknown(section: str, table: dict[str, Any], allowed: set[str]) -> None:
    extra = sorted(set(table) - allowed)
    if extra:
        raise ConfigError(f"{CONFIG_NAME}: unknown key(s) in {section}: {', '.join(extra)}")


def load_config(root: Path) -> Config:
    """Load `root/dev_stack.toml`."""
    path = root / CONFIG_NAME
    if not path.is_file():
        raise ConfigError(f"{path} not found")
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    _unknown("top level", data, _TOP_KEYS)
    ruff = data.get("ruff", {})
    mypy = data.get("mypy", {})
    slop = data.get("slop", {})
    _unknown("[ruff]", ruff, _RUFF_KEYS)
    _unknown("[mypy]", mypy, _MYPY_KEYS)
    _unknown("[slop]", slop, _SLOP_KEYS)
    src_dir = data.get("src_dir", "src")
    return Config(
        python=data.get("python", "3.13"),
        src_dir=src_dir,
        src_on_path=data.get("src_on_path", False),
        extra_checkouts=list(data.get("extra_checkouts", [])),
        install_command=data.get("install_command", ""),
        self_hosted=data.get("self_hosted", False),
        large_file_kb=data.get("large_file_kb", 500),
        hygiene_exclude=list(data.get("hygiene_exclude", [])),
        ruff_per_file_ignores={k: list(v) for k, v in ruff.get("per_file_ignores", {}).items()},
        ruff_ignore=list(ruff.get("ignore", [])),
        ruff_exclude=list(ruff.get("exclude", [])),
        mypy_files=list(mypy.get("files", [])),
        mypy_path=list(mypy.get("mypy_path", [])),
        mypy_explicit_package_bases=mypy.get("explicit_package_bases", False),
        mypy_ignore_missing_imports=list(mypy.get("ignore_missing_imports", [])),
        mypy_ignore_errors=list(mypy.get("ignore_errors", [])),
        slop_exclude=list(slop.get("exclude", [])),
    )


def _template(name: str) -> str:
    return resources.files("dev_stack").joinpath("templates", name).read_text(encoding="utf-8")


def _fill(template: str, values: dict[str, str]) -> str:
    def replace(match: re.Match[str]) -> str:
        return values[match.group(1)]

    return re.sub(r"@@([A-Z_]+)@@", replace, template)


def _toml_list(items: Sequence[str]) -> str:
    return "[" + ", ".join(json.dumps(item) for item in items) + "]"


def _regex_for_paths(paths: Sequence[str]) -> str:
    return "^(" + "|".join(re.escape(path) for path in paths) + ")$"


def render_ruff(config: Config) -> str:
    """Render `ruff.toml`."""
    merged: dict[str, list[str]] = {"tests/**": ["D"]}
    for pattern, rules in config.ruff_per_file_ignores.items():
        merged[pattern] = sorted({*merged.get(pattern, []), *rules})
    lines = [f"{json.dumps(pattern)} = {_toml_list(rules)}" for pattern, rules in merged.items()]
    return _fill(
        _template("ruff.toml.tmpl"),
        {
            "TARGET": "py" + config.python.replace(".", ""),
            "EXCLUDE": _toml_list(config.ruff_exclude),
            "IGNORE": _toml_list(config.ruff_ignore),
            "PER_FILE_IGNORES": "\n".join(lines),
        },
    )


def render_mypy(config: Config) -> str:
    """Render `mypy.ini`."""
    extra = ""
    if config.mypy_path:
        extra += f"mypy_path = {':'.join(config.mypy_path)}\n"
    if config.mypy_explicit_package_bases:
        extra += "explicit_package_bases = True\n"
    sections = ""
    for module in config.mypy_ignore_missing_imports:
        sections += f"\n[mypy-{module}]\nignore_missing_imports = True\n"
    for module in config.mypy_ignore_errors:
        sections += f"\n[mypy-{module}]\nignore_errors = True\n"
    rendered = _fill(
        _template("mypy.ini.tmpl"),
        {
            "PYTHON": config.python,
            "FILES": ", ".join(config.mypy_files),
            "EXTRA": extra,
            "SECTIONS": sections,
        },
    )
    return rendered.rstrip("\n") + "\n"


_SELF_HOSTED_HOOKS = """\
      - id: slop-check
        name: slop-check
        entry: python -m dev_stack slop-check
        language: system
        types: [markdown]{exclude}
      - id: slop-check-commit-msg
        name: slop-check (commit message)
        entry: python -m dev_stack slop-check --commit-msg
        language: system
        stages: [commit-msg]
      - id: decision-log-slop
        name: slop-check (decision log)
        entry: python -m dev_stack slop-check
        language: system
        files: (^|/)(decisions\\.tsv|\\.audit/.*\\.tsv)$
      - id: validate-skills
        name: validate-skills
        entry: python -m dev_stack validate-skills
        language: system
        pass_filenames: false
        files: ^(skills|agents)/
      - id: block-env-files
        name: block .env files
        entry: .env files must not be committed
        language: fail
        files: (^|/)\\.env($|\\.)
        exclude: \\.(example|sample|template)$
"""

_HOSTED_HOOKS = """\
  - repo: {repo}
    rev: {rev}
    hooks:
      - id: slop-check{exclude}
      - id: slop-check-commit-msg
      - id: decision-log-slop
      - id: block-env-files
"""


def render_pre_commit(config: Config) -> str:
    """Render `.pre-commit-config.yaml`."""
    slop_exclude = ""
    if config.slop_exclude:
        slop_exclude = f"\n        exclude: {json.dumps(_regex_for_paths(config.slop_exclude))}"
    hygiene_exclude = ""
    if config.hygiene_exclude:
        hygiene_exclude = (
            f"\n        exclude: {json.dumps(_regex_for_paths(config.hygiene_exclude))}"
        )
    if config.self_hosted:
        hooks = _SELF_HOSTED_HOOKS.format(exclude=slop_exclude)
    else:
        hooks = _HOSTED_HOOKS.format(repo=HOOKS_REPO, rev=HOOKS_REV, exclude=slop_exclude)
    return _fill(
        _template("pre-commit-config.yaml.tmpl"),
        {
            "HYGIENE_REV": HYGIENE_REV,
            "RUFF_REV": RUFF_REV,
            "HYGIENE_EXCLUDE": hygiene_exclude,
            "LARGE_FILE_KB": str(config.large_file_kb),
            "DEV_STACK_HOOKS": hooks.rstrip("\n"),
        },
    )


def render_ci(config: Config) -> str:
    """Render the caller `.github/workflows/ci.yml`."""
    workflow = "./.github/workflows/python-ci.yml" if config.self_hosted else REUSABLE_WORKFLOW
    spec = '\n      dev-stack-spec: "."' if config.self_hosted else ""
    return _fill(
        _template("ci.yml.tmpl"),
        {
            "WORKFLOW": workflow,
            "PYTHON": json.dumps(config.python),
            "SRC_DIR": json.dumps(config.src_dir),
            "SRC_ON_PATH": "true" if config.src_on_path else "false",
            "EXTRA_CHECKOUTS": json.dumps(" ".join(config.extra_checkouts)),
            "INSTALL_COMMAND": json.dumps(config.install_command),
            "DEV_STACK_SPEC": spec,
        },
    )


def _gitignore_block() -> str:
    return "\n".join([GITIGNORE_BEGIN, *GITIGNORE_LINES, GITIGNORE_END]) + "\n"


def render_gitignore(existing: str) -> str:
    """Return `existing` .gitignore text with the managed block inserted or replaced."""
    block = _gitignore_block()
    pattern = re.compile(
        re.escape(GITIGNORE_BEGIN) + r".*?" + re.escape(GITIGNORE_END) + r"\n?", re.DOTALL
    )
    if pattern.search(existing):
        return pattern.sub(lambda _: block, existing, count=1)
    if existing and not existing.endswith("\n"):
        existing += "\n"
    return existing + ("\n" if existing else "") + block


def managed_files(config: Config) -> dict[str, str]:
    """Map each fully managed file (relative path) to its rendered content."""
    return {
        "ruff.toml": render_ruff(config),
        "mypy.ini": render_mypy(config),
        ".pre-commit-config.yaml": render_pre_commit(config),
        ".github/workflows/ci.yml": render_ci(config),
    }


def _read(path: Path) -> str | None:
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


def sync(root: Path, *, check: bool = False) -> list[str]:
    """Render managed files under `root`.

    Args:
        root: Project root containing `dev_stack.toml`.
        check: When true, write nothing and only report drift.

    Returns:
        Relative paths that differ from the rendered content (written, unless `check`).
    """
    config = load_config(root)
    targets = dict(managed_files(config))
    changed: list[str] = []
    for relative, content in targets.items():
        path = root / relative
        if _read(path) != content:
            changed.append(relative)
            if not check:
                _write(path, content)
    gitignore = root / ".gitignore"
    raw = gitignore.read_bytes().decode("utf-8", "replace") if gitignore.exists() else ""
    current = _read(gitignore) or ""
    desired = render_gitignore(current)
    if current != desired:
        changed.append(".gitignore")
        if not check:
            gitignore.write_text(
                desired, encoding="utf-8", newline="\r\n" if "\r\n" in raw else "\n"
            )
    return changed


def run(argv: Sequence[str]) -> int:
    """Entry point for `dev-stack sync [--check] [ROOT]`."""
    check = "--check" in argv
    rest = [arg for arg in argv if arg != "--check"]
    root = Path(rest[0]) if rest else Path.cwd()
    try:
        changed = sync(root, check=check)
    except ConfigError as error:
        print(error)
        return 2
    if check:
        for relative in changed:
            print(f"drift: {relative} differs from dev_stack output; run `dev-stack sync`")
        return 1 if changed else 0
    for relative in changed:
        print(f"updated {relative}")
    return 0
