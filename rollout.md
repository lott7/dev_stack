# Rollout

Steps to publish `dev_stack` and adopt it in `util`, `alpha_engine`, `eodhd_client` and `etf_rep_strat`. Do them in order.

## 1. Publish dev_stack

1. Create an empty public repo `lott7/dev_stack` on GitHub (no README, no license).
2. Push the code and the tag:

   ```powershell
   cd A_Projects\dev_stack
   git remote add origin https://github.com/lott7/dev_stack.git
   git push -u origin main
   git push origin v1
   ```

Project CI and pre-commit resolve `lott7/dev_stack@v1`, so this must happen before step 3.

## 2. Install tooling once

```powershell
& C:\Users\lott7\.venvs\py313\Scripts\Activate.ps1
pip install -e A_Projects\dev_stack
pip install pre-commit
```

## 3. Adopt in each project

Repeat for `util`, `alpha_engine`, `eodhd_client` and `etf_rep_strat`.

1. Clear the stale worktree records left by the rollout:

   ```powershell
   cd A_Projects\<project>
   git worktree prune
   ```

2. Review and merge the branch. Your uncommitted work stays in your working tree, so stash or commit it first if the merge touches the same files.

   ```powershell
   git diff HEAD...dev-stack-rollout --stat
   git merge dev-stack-rollout
   ```

   `alpha_engine` is on `dev`, the others are on `main`.

3. Confirm the managed files match dev_stack output, then install the hooks:

   ```powershell
   dev-stack sync --check
   pre-commit install
   pre-commit run --all-files
   ```

   Activate the project venv first, because the mypy hook runs `python -m mypy` from the active environment.

4. Push and watch the first CI run.

## 4. Shrink the baselines

Each `dev_stack.toml` lists existing findings under `[ruff.per_file_ignores]` and `[mypy] ignore_errors`. When you fix a file, delete its entry and run `dev-stack sync`. The goal is an empty baseline.

## 5. Upgrade ruff to v0.17.6

dev_stack pins `ruff-pre-commit` at `v0.16.0`. Do this after step 3 is green in every project, so a ruff change is not mixed with the adoption.

1. In `dev_stack`, set `RUFF_REV = "v0.17.6"` in `src/dev_stack/sync.py`.
2. Upgrade the local ruff so editor and hook agree:

   ```powershell
   pip install -U "ruff==0.17.6"
   ```

3. In `dev_stack`, run the checks and fix or baseline anything new:

   ```powershell
   ruff check .
   ruff format --check .
   pytest
   dev-stack sync
   ```

4. Commit, move the tag and push:

   ```powershell
   git commit -am "Bump ruff to v0.17.6"
   git tag -f v1
   git push origin main
   git push -f origin v1
   ```

5. In each project:

   ```powershell
   pip install -U --force-reinstall --no-deps "git+https://github.com/lott7/dev_stack@v1"
   dev-stack sync
   ruff check .
   ruff format .
   pre-commit run --all-files
   ```

   If `ruff check` reports new findings in old code, add them to that project's `[ruff.per_file_ignores]` and sync again. If it reports findings in code you touched, fix them. Commit the regenerated `.pre-commit-config.yaml` together with any format changes.

6. If a release breaks something, set `RUFF_REV` back to the previous tag and repeat from step 4.

## Changing a standard

1. Edit the template in `dev_stack/src/dev_stack/templates/` or a constant in `sync.py` (`RUFF_REV`, `HYGIENE_REV`).
2. Run `pytest` and `dev-stack sync` in `dev_stack`, then commit.
3. Move the tag: `git tag -f v1; git push -f origin v1`.
4. In each project run `pip install -U` on dev_stack, `dev-stack sync`, then commit the regenerated files. CI fails on drift until you do.

### Upgrading ruff

1. Pick a tag from https://github.com/astral-sh/ruff-pre-commit/tags.
2. Set `RUFF_REV` in `sync.py` and upgrade the local ruff in the venv to the same version (`pip install -U ruff`).
3. Run `ruff check .` in `dev_stack`. New releases can add rules to the selected sets, so expect new findings.
4. Sync and commit each project, and extend its baseline if a new rule flags old code.

## Using the skills

See the README section "Skills in VS Code". In short, the workspace setting in `A_Projects\.vscode\settings.json` is enough for that workspace. Other workspaces need the folder copied to `~\.copilot\skills` or `.github\skills`, or the same setting.
