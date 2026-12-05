"""Seed script placeholder (implemented in Phase 1)."""

import sys


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    flags = set(argv)
    unknown = flags - {"--reset", "--if-empty"}
    if unknown:
        print(f"Unknown flags: {', '.join(sorted(unknown))}")
        return 2
    print("Seed is not implemented yet (Phase 1).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
