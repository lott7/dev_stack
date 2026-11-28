---
name: no-comments
description: Remove comments that restate code and keep only comments that explain why. Use before review or commit, when writing new code, or when asked to remove comments or comment less.
---

# no-comments

Code says what. A comment earns its place only by saying why.

## Rules

1. Delete a comment if renaming a variable or extracting a function would say the same thing.
2. Delete comments that narrate the next line ("increment counter", "loop over items").
3. Delete section banners, change logs, author tags and commented-out code. Version control keeps history.
4. Delete TODO comments unless they name an owner or an issue.
5. Keep a comment when it explains a non-obvious reason: a workaround and its trigger, an invariant, a unit or a protocol quirk, a performance trade-off, a link to the spec or bug.
6. Keep type-checker and linter pragmas, but scope them to one rule (`# type: ignore[arg-type]`, `# noqa: E501`).
7. Docstrings are not comments. Public modules, classes and functions keep Google-style docstrings (see `python-standards`). Docstrings state purpose and contract, not the implementation.
8. A kept comment is one short sentence, placed above the line it explains.

## Process

1. Scan the diff for added `#` and `//` lines and docstring noise.
2. For each, apply the rename-or-extract test (rule 1). If the code can carry it, change the code and drop the comment.
3. Keep only rule 5 survivors.
