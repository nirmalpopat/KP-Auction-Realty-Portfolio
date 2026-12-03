"""
Runs every check_<platform>.py in this folder and prints a summary table.

    python scripts/platform_checks/run_all.py [--city ahmedabad] [--limit 3] [--only baanknet hecta] [--json out.json]
"""
import argparse
import importlib
import json
import sys
from pathlib import Path

from _common import OK, print_result, run_check

HERE = Path(__file__).resolve().parent


def main() -> None:
    ap = argparse.ArgumentParser(description="Run all bank-auction platform checks")
    ap.add_argument("--city", default="ahmedabad")
    ap.add_argument("--limit", type=int, default=3, help="Sample listings per platform")
    ap.add_argument("--only", nargs="+", help="Platform script names without 'check_', e.g. baanknet ibapi")
    ap.add_argument("--json", help="Also write all results to this JSON file")
    ap.add_argument("--quiet", action="store_true", help="Only print the summary table")
    args = ap.parse_args()

    names = sorted(p.stem[len("check_"):] for p in HERE.glob("check_*.py"))
    if args.only:
        unknown = set(args.only) - set(names)
        if unknown:
            sys.exit(f"Unknown platform(s): {', '.join(sorted(unknown))}. Available: {', '.join(names)}")
        names = [n for n in names if n in args.only]

    results = []
    for name in names:
        module = importlib.import_module(f"check_{name}")
        print(f"[{len(results) + 1}/{len(names)}] checking {module.WEBSITE} ...", flush=True)
        result = run_check(module.PLATFORM, module.WEBSITE, module.check, city=args.city.lower(), limit=args.limit,
                           in_daily_job=getattr(module, "IN_DAILY_JOB", False))
        results.append(result)
        if not args.quiet:
            print_result(result)

    print(f"\n{'Platform':32} {'Website':22} {'Status':19} {args.city.title() + ' listings':>18}  In daily job")
    print("-" * 106)
    for r in results:
        found = "-" if r.total_found is None else str(r.total_found)
        print(f"{r.platform[:32]:32} {r.website:22} {r.status:19} {found:>18}  {'yes' if r.in_daily_job else 'no'}")

    if args.json:
        Path(args.json).write_text(json.dumps([r.to_dict() for r in results], ensure_ascii=False, indent=2),
                                   encoding="utf-8")
        print(f"\nResults written to {args.json}")
    sys.exit(0 if all(r.status == OK for r in results) else 1)


if __name__ == "__main__":
    main()
