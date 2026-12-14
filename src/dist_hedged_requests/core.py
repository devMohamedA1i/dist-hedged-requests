"""Hedged requests: tail-latency reduction by racing a backup attempt."""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor, wait


def simulate(primary_latency, hedge_latency, hedge_after):
    """Pure timing model for one hedged request (all values in seconds)."""
    if primary_latency <= hedge_after:
        return {
            "winner": "primary",
            "latency": primary_latency,
            "hedge_issued": False,
            "hedge_at": None,
        }
    hedge_finish = hedge_after + hedge_latency
    if hedge_finish < primary_latency:
        return {
            "winner": "hedge",
            "latency": hedge_finish,
            "hedge_issued": True,
            "hedge_at": hedge_after,
        }
    return {
        "winner": "primary",
        "latency": primary_latency,
        "hedge_issued": True,
        "hedge_at": hedge_after,
    }


def simulate_batch(cases):
    rows = [simulate(c["primary"], c["hedge"], c["hedge_after"]) for c in cases]
    hedged = sum(1 for r in rows if r["hedge_issued"])
    return {
        "cases": rows,
        "hedges_issued": hedged,
        "mean_latency": round(sum(r["latency"] for r in rows) / len(rows), 6) if rows else 0.0,
        "mean_primary_latency": round(sum(c["primary"] for c in cases) / len(cases), 6)
        if cases
        else 0.0,
    }


def run_hedged(primary_fn, hedge_fn, hedge_after_seconds):
    """Execute for real: start hedge if primary exceeds the delay budget."""
    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        primary_future = pool.submit(primary_fn)
        done, _ = wait([primary_future], timeout=hedge_after_seconds)
        if done:
            return {
                "winner": "primary",
                "latency": round(time.monotonic() - start, 6),
                "result": primary_future.result(),
                "hedge_issued": False,
            }
        hedge_future = pool.submit(hedge_fn)
        winner, _ = wait([primary_future, hedge_future], return_when="FIRST_COMPLETED")
        finished = next(iter(winner))
        return {
            "winner": "primary" if finished is primary_future else "hedge",
            "latency": round(time.monotonic() - start, 6),
            "result": finished.result(),
            "hedge_issued": True,
        }
