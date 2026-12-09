"""The `nyanja` command: run a .ny file from the terminal."""

import sys

from nyanja.runtime import run


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        print("📘 Gwiritsani ntchito · Usage: nyanja <fayilo.ny>")
        return 1

    filename = argv[0]
    try:
        with open(filename, encoding="utf-8") as f:
            code = f.read()
    except FileNotFoundError:
        print(f"💥 Fayilo '{filename}' sinapezeke (file not found)", file=sys.stderr)
        return 1

    # No step limit on your own machine: long programs are fine here.
    result = run(code, max_steps=None, max_output=None)
    sys.stdout.write(result.output)
    if result.errors:
        print(f"💥 {result.errors}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
