"""Command line: tug-sense score recording.csv  |  tug-sense demo"""

from __future__ import annotations

import argparse
import json
import sys

from .analyze import STEADI_CUTOFF_S, analyze
from .io import load_csv, load_phyphox
from .synthetic import simulate_tug


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="tug-sense", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    sc = sub.add_parser("score", help="score a recording")
    sc.add_argument("csv", help="standard CSV (t,ax,ay,az,gx,gy,gz) or phyphox accelerometer CSV")
    sc.add_argument("--gyro", help="phyphox gyroscope CSV (use with a phyphox accelerometer CSV)")
    sc.add_argument("--json", action="store_true", help="print JSON")

    dm = sub.add_parser("demo", help="score a synthetic trial")
    dm.add_argument("--total", type=float, default=10.3, help="simulated TUG time in seconds")

    args = p.parse_args(argv)
    if args.cmd == "score":
        df = load_phyphox(args.csv, args.gyro) if args.gyro else load_csv(args.csv)
        res = analyze(df)
    else:
        scale = args.total / 10.3
        df, truth = simulate_tug(3.0 * scale, 1.8 * scale, 3.0 * scale, 2.5 * scale)
        res = analyze(df)
        print(f"simulated total: {truth['total_s']:.2f} s")
        args.json = False

    if args.json:
        json.dump(res.to_dict(), sys.stdout, indent=2)
        print()
        return 0
    print(f"TUG time: {res.total_s:.2f} s")
    for k, v in res.phases_s.items():
        print(f"  {k:<12}{v:6.2f} s")
    print(f"steps: {res.steps}  cadence: {res.cadence_steps_per_min} steps/min")
    flag = "at or above" if res.at_risk else "below"
    print(f"{flag} the {STEADI_CUTOFF_S:.0f} s STEADI screening cutoff (research use only)")
    for w in res.warnings:
        print(f"warning: {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
