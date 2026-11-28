---
name: prove-it-works
description: Verify a change against the real artifact before saying it is done. Use before declaring any task complete, fixed or working, and whenever a claim about behavior has not been run.
---

# prove-it-works

"Should work" is not a result. Run it and show the output.

## Rules

1. Reproduce first. For a bug, trigger the original symptom before changing anything and keep the command.
2. After the change, run the same command and confirm the symptom is gone.
3. Verify against the real artifact: the CLI, the built package, the rendered file, the actual query result. A unit test of a mock is not proof for the real thing.
4. Run the smallest check that covers the change: the specific test file, one script, one command. Escalate to the full suite only when the narrow run gives a reason.
5. Add a test that fails without the change and passes with it, when the behavior is worth keeping.
6. Check the negative case: confirm a bad input is rejected or a broken state is caught, not only that the happy path passes.
7. Read the output. Exit code 0 with a warning, a skipped test or zero tests collected is not a pass.
8. If you cannot run something (no credentials, no network, sandbox block), say so and name what stays unverified. Do not imply it passed.
9. Never weaken a test, widen a tolerance or delete an assertion to get green.

## Report

State the command, the relevant output, and what it proves. Keep it to a few lines.
