"""Compatibility entry point for the former admin-promotion command.

The application now has an ``agent`` role; this legacy filename promotes to
that role through the supported operator workflow.
"""

from make_agent import main


if __name__ == "__main__":
    main()
