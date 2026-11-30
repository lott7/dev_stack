# dev_stack

One place for AI guardrail skills, Python quality standards and CI. Projects link to it instead of copying config by hand.

## What is in here

| Path | Purpose |
|---|---|
| `skills/<name>/SKILL.md` | Agent Skills for VS Code Copilot: `unslop`, `deslop`, `no-comments`, `prove-it-works`, `laziness`, `python-standards`, `show-me-your-work`, `interrogate`, `dev-mode` |
| `agents/*.agent.md` | Three reviewer agents used by `interrogate`, each pinning a different Copilot model |
| `src/dev_stack/` | The `dev-stack` CLI: `sync`, `slop-check`, `validate-skills`, `log` |
| `src/dev_stack/templates/` | Templates for `ruff.toml`, `mypy.ini`, `.pre-commit-config.yaml` and the caller `ci.yml` |
| `.pre-commit-hooks.yaml` | Hooks other repos pull in |
| `.github/workflows/python-ci.yml` | Reusable workflow every project calls |

## Standards

- ruff: line length 100, Python 3.13, rules `E,W,F,I,B,UP,N,SIM,C4,RUF,D`, Google docstrings with every public parameter documented in `Args:` (D417; relaxed under `tests/`), ruff-format.
- mypy: `strict = true`.
- Pre-commit: hygiene hooks, ruff, mypy, `slop-check`, a commit-msg slop check, and a block on `.env*` files.

## Use it in a project

1. Add `dev_stack.toml` at the project root:

   ```toml
   python = "3.13"
   src_dir = "src"
   extra_checkouts = ["lott7/util"]   # repos cloned next to the project in CI
   install_command = "pip install -e ./_util && pip install -e ."   # optional

   [ruff]
   per_file_ignores = { "src/legacy.py" = ["D100"] }   # baseline, shrink over time

   [mypy]
   files = ["src", "tests"]
   mypy_path = ["src"]
   ignore_missing_imports = ["pandas"]
   ignore_errors = ["pkg.legacy"]   # baseline

   [slop]
   exclude = ["README.md"]   # baseline
   ```

   Other top-level keys: `src_on_path`, `self_hosted`, `large_file_kb`, `hygiene_exclude`, `[ruff] ignore` and `exclude`, `[mypy] explicit_package_bases`.

2. Install the CLI and render the managed files:

   ```powershell
   pip install "git+https://github.com/lott7/dev_stack@v1"
   dev-stack sync
   pre-commit install
   ```

   `sync` writes `ruff.toml`, `mypy.ini`, `.pre-commit-config.yaml`, `.github/workflows/ci.yml` and a managed block in `.gitignore`. These carry a "managed" header. Do not edit them; edit `dev_stack.toml` and sync again. `dev-stack sync --check` fails when they drift, and CI runs it.

3. Remove the duplicated `[tool.ruff]` and `[tool.mypy]` tables from `pyproject.toml`.

The mypy hook runs `python -m mypy` from your active environment, so activate the project venv before committing.

## Skills in VS Code

Add the skills folder to the workspace settings (`.vscode/settings.json` in the folder you open):

```json
{
  "chat.agentSkillsLocations": { "dev_stack/skills": true },
  "chat.agentFilesLocations": { "dev_stack/agents": true }
}
```

Paths are relative to the workspace folder. These settings only affect local VS Code Copilot. GitHub-hosted agents and CI do not see them. Both settings are marked deprecated in current VS Code, but still work; the native locations are `.github/skills` and `~/.copilot/skills`.

### Reviewer agents

`agents/interrogate-reviewer-{a,b,c}.agent.md` pin a model list in `model:`. VS Code uses the first available entry, so edit the lists to match the models your Copilot plan offers.

## Commands

```text
dev-stack sync [--check] [ROOT]
dev-stack slop-check [--commit-msg] FILE...
dev-stack validate-skills [ROOT]
dev-stack log FILE PHASE DECISION WHY EVIDENCE RESULT
```

## Releasing

Project CI and pre-commit resolve `lott7/dev_stack` at the `v1` tag (`DEV_STACK_REF` in `src/dev_stack/__init__.py`). Move the tag after a release: `git tag -f v1 && git push -f origin v1`.

## Development

```powershell
pip install -e ".[dev]"
pytest
pre-commit install
```

dev_stack uses itself: its own `dev_stack.toml` sets `self_hosted = true`, so the managed files reference the local code instead of the `v1` tag.

## License

MIT
