---
name: python-standards
description: Python conventions for lott7 projects, matching the generated ruff and strict mypy config. Use when writing, editing or reviewing Python code, docstrings, type hints or lint configuration.
---

# python-standards

These rules mirror the files `dev-stack sync` generates (`ruff.toml`, `mypy.ini`). Never edit those files by hand; change `dev_stack.toml` and run `dev-stack sync`.

## Style and linting

1. Line length 100, Python 3.13 target, double quotes, ruff format.
2. Ruff rule sets: E, W, F, I, B, UP, N, SIM, C4, RUF, D. Fix findings instead of silencing them.
3. A `# noqa` or `# type: ignore` names one rule and sits on the line that needs it.
4. Legacy debt lives in the `dev_stack.toml` baseline (ruff `per_file_ignores`, mypy `ignore_errors`). Do not add to it for new code, and remove entries when you fix a file.
5. Imports are sorted by ruff (`I`). Use modern syntax: `X | None`, built-in generics, `pathlib`.

## Docstrings (Google style)

6. Every public module, class, method and function has a docstring. Tests under `tests/` are exempt.
7. First line is a one-sentence summary ending with a period, in the imperative mood.
8. Document every parameter of a public function or method in an `Args:` section, except `self` and `cls`. Ruff D417 fails when an `Args:` section misses a parameter but does not require the section, so write it. Add `Returns:` when the function returns a value, `Yields:` for generators and `Raises:` for exceptions it raises on purpose. A function with no parameters that returns `None` and raises nothing needs only the summary.
9. Do not repeat types in the docstring. Annotations carry them. Describe meaning, units and constraints.
10. Dataclasses and typed containers list their fields in an `Attributes:` section. Document `*args` and `**kwargs` as `*args:` and `**kwargs:`.

```python
def load_prices(path: Path, *, start: date | None = None) -> pd.DataFrame:
    """Load daily closing prices from a CSV file.

    Args:
        path: CSV file with `date` and `close` columns.
        start: Drop rows before this date.

    Returns:
        Prices indexed by date, ascending.

    Raises:
        FileNotFoundError: If `path` does not exist.
    """
```

## Typing (mypy strict)

11. All functions are fully annotated, including `-> None`.
12. No bare `Any`. Use a precise type, a `Protocol` or a `TypedDict`.
13. Third-party packages without stubs go in `mypy.ignore_missing_imports` in `dev_stack.toml`, not in code.
14. Prefer dataclasses or typed dicts over loose dicts for structured data.

## Workflow

15. Do not run mypy, ruff or formatters unless asked; pre-commit and CI run them. When asked, run `pre-commit run --all-files`.
16. Tests use pytest and live in `tests/`.
