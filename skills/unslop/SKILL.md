---
name: unslop
description: Remove AI tells from prose, docs, docstrings, READMEs, commit messages and PR descriptions. Use when writing or editing any human-facing text, or when asked to unslop, humanize or tighten writing.
---

# unslop

Write like a person who knows the subject and respects the reader's time.

The mechanical rules (S1 to S4) are enforced by the `slop-check` hook. The rest need judgment.

## Mechanical rules (enforced)

1. S1: No em dashes. Use a comma, colon, period or parentheses.
2. S2: No en dashes. Use a hyphen, or write "to" for ranges.
3. S3: No curly quotes. Use straight quotes.
4. S4: No banned vocabulary. The full list is `BANNED_WORDS` in `slop_check.py`. Examples: delve, tapestry, pivotal, seamless, leverage, utilize, furthermore, moreover, "in conclusion", cutting-edge, game-changer, elevate, showcase, realm (slop-ok).
5. A line may opt out with the marker `slop-ok` when it quotes a banned item on purpose.

## Judgment rules

6. Cut filler openers and closers ("Great question", "I hope this helps", "Let me know if").
7. Do not restate the question or the task before answering.
8. Prefer plain verbs: use, build, fix, show. Avoid inflated ones: harness, orchestrate, empower.
9. No forced triples. List two or four items if that is what exists.
10. No "not just X, but Y" or "more than a X, it is a Y" constructions.
11. No generic conclusion or summary paragraph that repeats what was just said.
12. State the specific fact, number or name instead of an adjective ("fast" becomes "p95 40 ms").
13. Hedge once, where the uncertainty is real. Do not stack "may", "might", "could potentially".
14. Commit messages: imperative subject under 72 characters, a body only when the why is not obvious.
15. Docstrings and READMEs say what and why, not how the code reads.

## Process

1. Draft the text.
2. Apply rules 6 to 15 by reading it once as the reader.
3. Run `dev-stack slop-check <file>` on Markdown files to confirm S1 to S4.
