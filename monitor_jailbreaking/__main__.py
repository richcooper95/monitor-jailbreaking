#!/usr/bin/env python3
"""
Main entry point for the monitor-jailbreaking package.

This allows the package to be run as:
    python -m monitor_jailbreaking [args...]

Single orchestrator that coordinates argument parsing and execution.
"""

import sys

from .cli import parse_args
from .run import run


def main() -> int:
    """Main entry point function.

    Returns:
        int: Exit code (0 for success, 1 for error)
    """
    try:
        args = parse_args()
        return run(args)
    except Exception as e:
        print(f"Fatal error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
