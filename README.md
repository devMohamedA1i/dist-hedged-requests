# dist-hedged-requests

Tail-latency reducer issuing hedged backup requests after a p95-style delay threshold, with first-completion cancellation semantics. A Python package for distributed systems, queues, and resilience that runs locally, with a test suite designed to pass completely offline.

## Problem

Latency tails dominate p99s: a few slow primaries stall everything. Hedging fires a duplicate request after the delay threshold and takes whichever finishes first.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Simulate the timing model:

```bash
dist-hedged-requests simulate --primary 1.0 --hedge 0.2 --hedge-after 0.3 --json
```

3. Run a live millisecond race:

```bash
dist-hedged-requests live --primary-ms 300 --hedge-ms 50 --hedge-after-ms 50 --json
```

## Architecture

`simulate` is a pure timing model (fast primary → no hedge; slow primary → hedge wins if it finishes first). `run_hedged` races real callables with a thread pool and returns the first completion; losing futures are abandoned (documented tradeoff — cancellation of in-flight work is caller responsibility).

## Usage

```python
from dist_hedged_requests import simulate

print(simulate(primary_latency=1.0, hedge_latency=0.2, hedge_after=0.3))
```

CLI commands: `simulate [--primary S] [--hedge S] [--hedge-after S]` and `live [--primary-ms N] [--hedge-ms N] [--hedge-after-ms N]`, each with `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
