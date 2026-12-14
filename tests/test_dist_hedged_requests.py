import time

from dist_hedged_requests import run_hedged, simulate, simulate_batch
from dist_hedged_requests.cli import main


def test_simulation_paths():
    fast = simulate(0.1, 0.5, 0.3)
    assert fast == {"winner": "primary", "latency": 0.1, "hedge_issued": False, "hedge_at": None}
    hedged = simulate(1.0, 0.2, 0.3)
    assert hedged["winner"] == "hedge"
    assert hedged["latency"] == 0.5
    slow_hedge = simulate(1.0, 2.0, 0.3)
    assert slow_hedge["winner"] == "primary"
    assert slow_hedge["hedge_issued"] is True


def test_batch_means():
    report = simulate_batch(
        [
            {"primary": 1.0, "hedge": 0.2, "hedge_after": 0.3},
            {"primary": 0.1, "hedge": 0.2, "hedge_after": 0.3},
        ]
    )
    assert report["hedges_issued"] == 1
    assert report["mean_latency"] == 0.3


def test_live_race():
    def slow():
        time.sleep(0.3)
        return "primary"

    def fast():
        time.sleep(0.02)
        return "hedge"

    result = run_hedged(slow, fast, hedge_after_seconds=0.05)
    assert result["winner"] == "hedge"
    assert result["result"] == "hedge"
    assert result["hedge_issued"] is True


def test_cli(capsys):
    assert (
        main(["simulate", "--primary", "1", "--hedge", "0.2", "--hedge-after", "0.3", "--json"])
        == 0
    )
    assert '"winner": "hedge"' in capsys.readouterr().out
