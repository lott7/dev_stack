---
name: show-me-your-work
description: Keep an append-only decision log during long, unattended or multi-step runs so every judgment call can be audited afterwards. Use for autopilot work, large refactors, multi-hour tasks, or when asked to log decisions or show your work.
---

# show-me-your-work

Leave a trail a reviewer can audit without replaying the transcript.

## The log

1. Format: TSV with the columns `ts`, `phase`, `decision`, `why`, `evidence`, `result`. The header is in `references/decision-log-template.tsv`.
2. Location: `decisions.tsv` at the repo root, or `.audit/<task-slug>.tsv` for several tasks. Both are gitignored by `dev-stack sync`. Commit a log only when a reviewer needs the trail.
3. Write rows with `dev-stack log <file> <phase> <decision> <why> <evidence> <result>`. The tool stamps `ts`, writes the header on first use, strips tabs and newlines, escapes cells that start with `=`, `+`, `-` or `@`, and rejects text that fails the `unslop` rules.
4. Append only. Never edit or delete a row. If a call was wrong, add a new row that supersedes it and say which earlier decision it replaces.
5. Each run starts with a `start` row stating the goal in the `decision` cell.

## What to log

6. Log decision points, not every action: choosing between approaches, dropping or deferring scope, changing a plan, accepting a risk, overriding a tool or test result, anything surprising.
7. Do not log routine edits, file reads or successful commands.
8. `evidence` is a pointer, never prose: a commit SHA, `path/to/file.py:42`, an artifact path or a command that reproduces the result. Use `none` only when nothing exists.
9. `result` is the outcome as observed (`tests pass`, `rejected`, `reverted`), not an intention.
10. Log text follows the `unslop` skill.

## End of run audit

11. Reread the log against the transcript and the diff.
12. For every decision that is missing, wrong or unevidenced, append a superseding row.
13. Optionally run a review subagent on a different model, chosen in the Copilot model picker, over the log and diff. Record its model name.

## Final reply

14. End the reply with an `Attention` section:
    1. `reviewed by <model>` or `self-reviewed`.
    2. The flags worth a human look, or `No flags`.
