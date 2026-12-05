"""Synthetic TUG recordings with known phase times, for tests and demos.

These signals are simplified. They check that the pipeline runs and
recovers timing; they say nothing about accuracy on real people.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation

G = 9.81


def _bump(t: np.ndarray, t0: float, dur: float) -> np.ndarray:
    """A smooth pulse of unit area over [t0, t0 + dur]."""
    x = np.clip((t - t0) / dur, 0, 1)
    return np.where((t >= t0) & (t <= t0 + dur), (1 - np.cos(2 * np.pi * x)) / dur, 0.0)


def simulate_tug(
    walk_out: float = 3.0,
    turn: float = 1.8,
    walk_back: float = 3.0,
    turn_to_sit: float = 2.5,
    rest: float = 2.0,
    step_hz: float = 1.8,
    fs: float = 100.0,
    noise: float = 0.05,
    seed: int | None = 0,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Return (recording, ground truth) for one simulated TUG trial."""
    rng = np.random.default_rng(seed)
    total = walk_out + turn + walk_back + turn_to_sit
    t = np.arange(0, total + 2 * rest, 1.0 / fs)
    s = rest  # movement start
    t_turn1 = s + walk_out
    t_back = t_turn1 + turn
    t_turn2 = t_back + walk_back
    e = t_turn2 + turn_to_sit

    # Body frame: z up, x forward.
    acc = np.zeros((t.size, 3))
    gyr = np.zeros((t.size, 3))

    # Sit-to-stand and stand-to-sit: vertical pushes at the ends.
    acc[:, 2] += 2.5 * _bump(t, s, 0.8) * 0.8
    acc[:, 2] -= 2.5 * _bump(t, e - 0.8, 0.8) * 0.8
    acc[:, 0] += 1.2 * _bump(t, s, 0.8) * 0.8

    # Walking: vertical bounce and forward sway at the step rate.
    walk = ((t >= s + 0.6) & (t < t_turn1)) | ((t >= t_back) & (t < t_turn2))
    acc[walk, 2] += 1.8 * np.sin(2 * np.pi * step_hz * t[walk])
    acc[walk, 0] += 0.8 * np.sin(2 * np.pi * step_hz * t[walk] + 0.6)

    # Turns: 180 degrees each about the vertical axis.
    gyr[:, 2] += np.pi * _bump(t, t_turn1, turn)
    gyr[:, 2] += np.pi * _bump(t, t_turn2, turn_to_sit * 0.7)
    turning = ((t >= t_turn1) & (t < t_back)) | ((t >= t_turn2) & (t < t_turn2 + 0.7 * turn_to_sit))
    acc[turning, 2] += 0.9 * np.sin(2 * np.pi * step_hz * t[turning])

    acc[:, 2] += G
    acc += rng.normal(0, noise, acc.shape)
    gyr += rng.normal(0, noise / 5, gyr.shape)

    # Phone in an arbitrary orientation.
    rot = Rotation.from_euler("xyz", rng.uniform(-np.pi, np.pi, 3)).as_matrix()
    acc, gyr = acc @ rot.T, gyr @ rot.T

    df = pd.DataFrame(
        {"t": t, "ax": acc[:, 0], "ay": acc[:, 1], "az": acc[:, 2],
         "gx": gyr[:, 0], "gy": gyr[:, 1], "gz": gyr[:, 2]}
    )
    truth = {"start_s": s, "end_s": e, "total_s": total,
             "turn1_start_s": t_turn1, "turn2_start_s": t_turn2}
    return df, truth
