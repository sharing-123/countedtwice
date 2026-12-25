"""The command line."""

import argparse
import sys

from . import __version__
from .core import LOOK, CountedTwiceError, compare, read


def report(first, second, pairs):
    same = pairs[pairs.verdict == "same array"]
    smaller = min(first.shape[1], second.shape[1])
    lines = [
        f"first   {first.shape[1]:>5} samples",
        f"second  {second.shape[1]:>5} samples",
        "",
    ]
    if same.empty:
        lines.append("No array appears in both tables.")
    else:
        lines.append(f"{len(same)} of {smaller} samples in the smaller table are in the other one too.")
        known = int(same.known_to_geo.sum())
        lines.append(f"GEO itself links {known} of them." if known else "Neither table carries a GEO link between them.")
    closer = len(pairs) - len(same)
    if closer:
        lines.append(f"{closer} more {'pair deserves' if closer == 1 else 'pairs deserve'} a closer look.")
    if len(pairs):
        lines += ["", pairs.head(10).to_string(index=False)]
        if len(pairs) > 10:
            lines.append(f"... and {len(pairs) - 10} more, use --out to save them all")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="countedtwice",
        description="Find arrays that appear in two expression datasets.",
        epilog="Exit code 0 means none found, 1 means at least one found, 2 means the check could not run.",
    )
    parser.add_argument("first", help="GEO accession, series matrix file, CSV or TSV")
    parser.add_argument("second", help="the dataset you want to validate in")
    parser.add_argument("--out", metavar="FILE", help="save every pair to a CSV file")
    parser.add_argument("--json", action="store_true", help="print the pairs as JSON")
    parser.add_argument("--score", type=float, default=LOOK, help="lowest score to list (default %(default)s)")
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    try:
        first, second = read(args.first), read(args.second)
        pairs = compare(first, second, args.score)
    except (CountedTwiceError, OSError) as error:
        print(f"countedtwice: {error}", file=sys.stderr)
        return 2
    if args.out:
        pairs.to_csv(args.out, index=False)
    print(pairs.to_json(orient="records", indent=2) if args.json else report(first, second, pairs))
    return int((pairs.verdict == "same array").any())
