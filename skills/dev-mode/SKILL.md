---
name: dev-mode
description: Umbrella workflow that restates the goal, routes work to the other dev_stack skills by trigger and sets autonomy rules. Use at the start of any substantial coding task, or when asked for dev mode.
---

# dev-mode

Entry point for the dev_stack skills. It does no work of its own beyond framing and routing.

## Start

1. Restate the goal in one or two sentences and the success check. If either is unclear and a wrong guess is costly, ask once.
2. Note the constraints that apply: the repo's instructions, files you must not touch, anything that cannot be run.

## Routing

| Trigger | Skill |
|---|---|
| Choosing how much to build, a change feels big | `laziness` |
| Writing or editing Python, docstrings, types, lint config | `python-standards` |
| Writing or editing any prose, docs, commit or PR text | `unslop` |
| Adding or reviewing comments | `no-comments` |
| Cleaning a diff before commit | `deslop` |
| Claiming a fix works or work is done | `prove-it-works` |
| Long, unattended or multi-step run | `show-me-your-work` |
| Contested design, "stress test this", "tear this apart" | `interrogate` |

Several can apply. Order for a normal change: `laziness`, implement under `python-standards`, `no-comments`, `deslop`, `prove-it-works`, then `unslop` on the commit message.

## Autonomy

3. Do small, reversible things without asking. Ask before destructive, irreversible or outward-facing actions: pushing, deleting data, spending credits, editing files outside the workspace.
4. When ambiguity is ordinary, pick a reasonable default, say what you assumed, and continue.
5. Do not run linters, formatters or type checkers unless asked or the task requires it. Pre-commit and CI cover them.
6. Never read or print `.env` files or secrets. Ask for the specific value instead.
7. Do not claim completion without evidence (see `prove-it-works`).

## Finish

8. Summarize what changed and what was verified, in a few lines. List anything unverified.
