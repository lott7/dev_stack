"""Command line entry point: `dev-stack <command>`."""

import sys
from collections.abc import Callable, Sequence

from dev_stack import decision_log, slop_check, sync, validate_skills

COMMANDS: dict[str, Callable[[Sequence[str]], int]] = {
    "sync": sync.run,
    "slop-check": slop_check.run,
    "validate-skills": validate_skills.run,
    "log": decision_log.run,
}


def main(argv: Sequence[str] | None = None) -> int:
    """Dispatch to a subcommand.

    Args:
        argv: Command line without the program name. Defaults to `sys.argv[1:]`.

    Returns:
        The subcommand's exit code, or 2 when the command is missing or unknown.
    """
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] not in COMMANDS:
        print(f"usage: dev-stack {{{','.join(COMMANDS)}}} [args]")
        return 2
    return COMMANDS[args[0]](args[1:])
