"""CLI for dist-hedged-requests."""

from __future__ import annotations

import argparse
import json
import time

from . import __version__
from .core import run_hedged, simulate_batch


def build_parser():
    p = argparse.ArgumentParser(
        prog="dist-hedged-requests",
        description="Simulate hedged-request timing or run a live race.",
    )
    sub = p.add_subparsers(dest="command", required=True)
    sim = sub.add_parser("simulate", help="pure timing simulation (seconds)")
    sim.add_argument("--primary", type=float, default=1.0)
    sim.add_argument("--hedge", type=float, default=0.2)
    sim.add_argument("--hedge-after", type=float, default=0.3)
    live = sub.add_parser("live", help="run a real hedged race (milliseconds)")
    live.add_argument("--primary-ms", type=int, default=300)
    live.add_argument("--hedge-ms", type=int, default=50)
    live.add_argument("--hedge-after-ms", type=int, default=50)
    for cmd in (sim, live):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.command == "simulate":
        report = simulate_batch(
            [{"primary": args.primary, "hedge": args.hedge, "hedge_after": args.hedge_after}]
        )
        print(json.dumps(report, indent=2) if args.json else report["cases"][0])
        return 0

    def delayed(ms, value):
        def fn():
            time.sleep(ms / 1000)
            return value

        return fn

    result = run_hedged(
        delayed(args.primary_ms, "primary"),
        delayed(args.hedge_ms, "hedge"),
        args.hedge_after_ms / 1000,
    )
    print(
        json.dumps(result, indent=2)
        if args.json
        else f"winner={result['winner']} latency={result['latency']:.3f}s"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
