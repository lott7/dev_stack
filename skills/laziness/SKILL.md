---
name: laziness
description: Make the smallest change that solves the problem and subtract before adding. Use when planning or implementing any change, when a solution feels large, or when asked to keep it simple or minimal.
---

# laziness

The best change is the one you did not have to write.

## Rules

1. Restate the problem in one sentence. If the change does not map to it, cut the part that does not.
2. Look for an existing function, library call, config option or standard-library feature first. Reuse before writing.
3. Prefer deleting or simplifying code over adding code.
4. Change the fewest files and lines that fully solve the problem. A complete small fix beats a partial one, and a large one beats neither.
5. No new abstraction until the third real use. Duplicate twice, extract on the third.
6. No new dependency for something a few lines of the standard library can do.
7. No speculative features, options or error handling for cases that cannot happen.
8. Do not fix unrelated problems in the same change. Note them and move on.
9. If two approaches work, take the one a reader understands faster.

## Check before finishing

1. Could any added line be removed with the problem still solved? Remove it.
2. Is there a simpler change you dismissed too early? Compare once more.
3. Does the diff touch anything that the problem statement does not require?
