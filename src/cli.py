import argparse
import json
import sys

from .pipeline import run_analysis, run_extraction, run_full


def main() -> None:
    parser = argparse.ArgumentParser(description="TopRank assessment pipeline CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    extract_parser = subparsers.add_parser("extract")
    extract_parser.add_argument("--domain", required=True)

    analyze_parser = subparsers.add_parser("analyze")
    analyze_parser.add_argument("--input", required=True, help="Path to extraction JSON")

    run_parser = subparsers.add_parser("run")
    run_parser.add_argument("--domain", required=True)

    args = parser.parse_args()

    if args.command == "extract":
        output = run_extraction(args.domain)
    elif args.command == "analyze":
        with open(args.input, "r", encoding="utf-8") as handle:
            extraction = json.load(handle)
        output = run_analysis(extraction)
    else:
        output = run_full(args.domain)

    json.dump(output, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
