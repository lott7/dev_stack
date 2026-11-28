---
name: deslop
description: Strip AI cruft from a diff before commit, such as redundant comments, defensive code for impossible states, needless abstraction and over-broad try/except. Use before committing, when reviewing generated code, or when asked to deslop or clean up a diff.
---

# deslop

Review your own diff the way a skeptical maintainer would, and remove what a human would not have written.

## Scope

The diff from the merge base through the working tree, nothing else. Do not touch code the change does not own.

## Rules

1. Delete comments that restate the code (see `no-comments`).
2. Delete defensive checks for states the types or callers already rule out (extra `None` checks, `isinstance` on typed arguments, validation of internal values).
3. Delete try/except that swallows errors or catches `Exception` without a specific recovery. Catch the narrowest exception, at the layer that can act on it.
4. Inline helpers, wrappers and classes that have one caller and no reason to exist.
5. Remove parameters, flags and config options nothing uses.
6. Remove "future-proofing": unused hooks, plugin points, abstract base classes with one subclass.
7. Remove duplicated logic that was copied instead of reusing the existing helper in the repo.
8. Remove print or log lines left from debugging.
9. Match the file's existing style, naming and idioms instead of introducing a new one.
10. Remove stray files: scratch scripts, notes, generated markdown that nobody asked for.
11. Keep behavior identical. Deslop deletes and simplifies, it does not change what the code does.

## Process

1. List the diff with `git diff <merge-base>` plus untracked files.
2. Walk each hunk against rules 1 to 10 and make the cut.
3. Re-run the tests that cover the touched code (see `prove-it-works`).
4. Report what you removed in one short list.
