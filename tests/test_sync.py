"""Tests for template rendering and `dev-stack sync`."""

import re
import tomllib
from pathlib import Path

import pytest

from dev_stack.sync import ConfigError, load_config, managed_files, render_gitignore, sync

TOML = """\
python = "3.13"
extra_checkouts = ["lott7/util"]
src_on_path = true

[ruff]
per_file_ignores = { "src/legacy.py" = ["D100", "D103"], "tests/**" = ["N"] }

[mypy]
files = ["src"]
mypy_path = ["src"]
ignore_missing_imports = ["pandas"]
ignore_errors = ["pkg.legacy"]

[slop]
exclude = ["README.md"]
"""


def _project(tmp_path: Path, text: str = TOML) -> Path:
    (tmp_path / "dev_stack.toml").write_text(text, encoding="utf-8")
    return tmp_path


def test_rendered_files_are_valid_and_carry_settings(tmp_path: Path) -> None:
    files = managed_files(load_config(_project(tmp_path)))
    ruff = tomllib.loads(files["ruff.toml"])
    assert ruff["line-length"] == 100
    assert ruff["lint"]["pydocstyle"]["convention"] == "google"
    assert ruff["lint"]["per-file-ignores"]["tests/**"] == ["D", "N"]
    assert ruff["lint"]["per-file-ignores"]["src/legacy.py"] == ["D100", "D103"]
    assert "strict = True" in files["mypy.ini"]
    assert "[mypy-pkg.legacy]\nignore_errors = True" in files["mypy.ini"]
    assert "pip install -e ./_util && pip install -e ." in files[".github/workflows/ci.yml"]
    assert "python-ci.yml@v1" in files[".github/workflows/ci.yml"]
    assert "README" in files[".pre-commit-config.yaml"]
    assert re.search(
        r"repo: https://github\.com/lott7/dev_stack\n    rev: [0-9a-f]{40}\n",
        files[".pre-commit-config.yaml"],
    )
    for content in files.values():
        assert content.startswith("# Managed by dev_stack")


def test_sync_writes_then_check_passes_then_detects_drift(tmp_path: Path) -> None:
    root = _project(tmp_path)
    assert sync(root, check=True)
    sync(root)
    assert sync(root, check=True) == []
    (root / "ruff.toml").write_text("line-length = 120\n", encoding="utf-8")
    assert sync(root, check=True) == ["ruff.toml"]


def test_sync_check_does_not_write(tmp_path: Path) -> None:
    root = _project(tmp_path)
    sync(root, check=True)
    assert not (root / "ruff.toml").exists()


def test_gitignore_block_is_idempotent_and_keeps_user_lines() -> None:
    once = render_gitignore("*.log\n")
    assert once.startswith("*.log\n")
    assert "decisions.tsv" in once
    assert ".audit/" in once
    assert render_gitignore(once) == once


def test_unknown_key_is_rejected(tmp_path: Path) -> None:
    root = _project(tmp_path, 'pythn = "3.13"\n')
    with pytest.raises(ConfigError):
        load_config(root)
