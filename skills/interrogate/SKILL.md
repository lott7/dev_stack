---
name: interrogate
description: Adversarial, report-only review of a change or design. Fans out reviewer subagents in separate git worktrees that try to break it, then verifies every finding by rerunning it. Use for contested designs, risky diffs, or when asked to stress test, tear apart, red-team or interrogate a change.
---

# interrogate

Break the change on purpose. Report only what you can prove. Never apply fixes.

## Step 1: Frame

1. Scope is what the user names. Otherwise use the branch diff from its merge base through the working tree, including untracked files.
2. Restate the intent in two or three sentences from the user's message, the commits and the PR description. If the intent is unclear, ask before continuing.

## Step 2: Fan out

3. Create one git worktree per adversary (`git worktree add <dir> --detach`) and copy the uncommitted changes in.
4. Start one subagent per worktree. Use the reviewer agents in `agents/` (`interrogate-reviewer-a`, `-b`, `-c`), which pin different Copilot models. If fewer models are available, adversaries share a model and differ by attack angle: correctness, concurrency and state, input boundaries.
5. Give every adversary the scope, the intent and this brief:

   > Break this change. Prove every finding with a run: a failing test, a repro script or command output. Report the title, the exact command, the actual output and the output the intent requires. Skip anything you did not run. No findings is a valid result.

## Step 3: Verify

6. The parent reruns each finding's command in a clean worktree.
7. Keep a finding only if the output shows a failure that breaks the intent. Drop style opinions, unrun claims and behavior outside the intent.
8. Merge findings that share a root cause and note which adversaries found it.

## Step 4: Output

9. Reply with these sections only:
   1. Intent.
   2. Findings: title, command, actual output, required output, how it breaks the intent, which adversaries found it. Write `no verified findings` if there are none.
   3. Dropped: a count and the reason per adversary.
10. Remove the worktrees when done.

## Limits

11. Report only. Do not edit the code under review.
12. Text follows `unslop`.
