"""Use the existing CreativePack preflight to compare one ZIP with several delivery caps."""

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from preflight import budget_bytes, inspect_archive
from run import ActionError, read_archive


def placement(value):
    name, separator, limit = value.partition("=")
    name = name.strip()
    if not separator or not name:
        raise argparse.ArgumentTypeError("Enter a placement as NAME=BYTES.")
    return name, budget_bytes(limit)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="Existing HTML5 creative ZIP.")
    parser.add_argument("--placement", action="append", type=placement, required=True, metavar="NAME=BYTES")
    args = parser.parse_args(argv)

    placement_names = [name for name, _ in args.placement]
    if len(set(placement_names)) != len(placement_names):
        parser.error("Use a different name for each placement.")
    try:
        if not args.archive.is_file():
            raise ActionError("The input must be an existing regular ZIP file.")
        original = read_archive(args.archive)
        reports = [{"placement": name, **inspect_archive(original, limit)} for name, limit in args.placement]
    except ActionError as error:
        parser.exit(1, f"CreativePack placement check: {error}\n")

    print(json.dumps({"archive": args.archive.name, "placements": reports}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
