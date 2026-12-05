import numpy as np
import pandas as pd
import pytest

from tug_sense import analyze, load_csv, simulate_tug
from tug_sense.analyze import STEADI_CUTOFF_S


@pytest.mark.parametrize("seed", range(5))
def test_total_time_recovered(seed):
    df, truth = simulate_tug(seed=seed)
    res = analyze(df)
    assert abs(res.total_s - truth["total_s"]) < 0.6
    assert len(res.turns) == 2
    assert abs(res.turns[0]["start_s"] - truth["turn1_start_s"]) < 0.6


def test_slow_trial_flagged():
    df, truth = simulate_tug(walk_out=5, turn=2.5, walk_back=5, turn_to_sit=3.5, step_hz=1.4)
    res = analyze(df)
    assert truth["total_s"] >= STEADI_CUTOFF_S
    assert res.at_risk


def test_fast_trial_not_flagged():
    df, _ = simulate_tug()
    assert not analyze(df).at_risk


def test_phases_sum_to_total():
    df, _ = simulate_tug(seed=3)
    res = analyze(df)
    assert abs(sum(res.phases_s.values()) - res.total_s) < 0.05


def test_steps_counted():
    df, _ = simulate_tug()
    res = analyze(df)
    assert 6 <= res.steps <= 14


def test_no_movement_raises():
    t = np.arange(0, 6, 0.01)
    df = pd.DataFrame({"t": t, "ax": 0.0, "ay": 0.0, "az": 9.81, "gx": 0.0, "gy": 0.0, "gz": 0.0})
    df[["ax", "ay", "az"]] += np.random.default_rng(0).normal(0, 0.02, (t.size, 3))
    with pytest.raises(ValueError):
        analyze(df)


def test_load_csv_roundtrip(tmp_path):
    df, _ = simulate_tug()
    path = tmp_path / "trial.csv"
    df.to_csv(path, index=False)
    assert analyze(load_csv(path)).total_s > 0
