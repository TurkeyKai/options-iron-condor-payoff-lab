"""Allow running as `python3 -m options_payoff`."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
