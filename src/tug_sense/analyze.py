"""Segment a TUG recording and compute its timing.

Assumes the phone is worn at the waist or lower back, in any orientation.
The method is orientation-free: gravity sets the vertical axis, rotation
about that axis is the turning (yaw) rate, and acceleration off gravity is
movement.

Phases reported:
  walk_out   : from the start of movement to the start of the first turn
  turn       : the 180 degree turn at the far marker
  walk_back  : from the end of the first turn to the start of the second turn
  turn_to_sit: from the start of the second turn to the end of movement
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd
from scipy.signal import butter, filtfilt, find_peaks

FS = 100.0  # analysis sample rate, Hz
STEADI_CUTOFF_S = 12.0  # CDC STEADI: a TUG of 12 s or more suggests fall risk


@dataclass
class TugResult:
    total_s: float
    start_s: float
    end_s: float
    phases_s: dict[str, float]
    turns: list[dict[str, float]]
    steps: int
    cadence_steps_per_min: float
    at_risk: bool
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def _lowpass(x: np.ndarray, cutoff: float, fs: float = FS, order: int = 3) -> np.ndarray:
    b, a = butter(order, cutoff / (fs / 2), btype="low")
    return filtfilt(b, a, x, axis=0)


def _resample(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    t0, t1 = df["t"].iloc[0], df["t"].iloc[-1]
    t = np.arange(t0, t1, 1.0 / FS)
    acc = np.column_stack([np.interp(t, df["t"], df[c]) for c in ("ax", "ay", "az")])
    gyr = np.column_stack([np.interp(t, df["t"], df[c]) for c in ("gx", "gy", "gz")])
    return t - t0, acc, gyr


def _segments(mask: np.ndarray) -> list[tuple[int, int]]:
    """Return [start, end) index pairs of runs where mask is True."""
    edges = np.diff(mask.astype(int), prepend=0, append=0)
    return list(zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)))


def analyze(df: pd.DataFrame, rest_s: float = 1.0) -> TugResult:
    """Score one TUG trial.

    The recording should start and end with the person seated and still for
    at least ``rest_s`` seconds; that stillness is used as the baseline.
    """
    warnings: list[str] = []
    t, acc, gyr = _resample(df)
    n_rest = int(rest_s * FS)
    if len(t) < 3 * n_rest:
        raise ValueError("recording is too short; include rest before and after the test")

    # Vertical axis from gravity, estimated with a slow low-pass filter.
    gravity = _lowpass(acc, 0.3)
    g_unit = gravity / np.linalg.norm(gravity, axis=1, keepdims=True)

    # Turning: angular rate about the vertical axis.
    yaw = _lowpass(np.sum(gyr * g_unit, axis=1), 1.5)

    # Movement: a short moving RMS of how far the acceleration magnitude is
    # from its seated value, plus total rotation. Both are orientation-free
    # and do not lean on the slow gravity estimate, so the edges stay sharp.
    acc_norm = np.linalg.norm(acc, axis=1)
    g_rest = np.median(np.concatenate([acc_norm[:n_rest], acc_norm[-n_rest:]]))
    win = np.ones(int(0.25 * FS)) / int(0.25 * FS)
    act = np.sqrt(np.convolve((acc_norm - g_rest) ** 2, win, mode="same"))
    act += 0.5 * np.sqrt(np.convolve(np.sum(gyr**2, axis=1), win, mode="same"))

    # Start and end of movement, against the seated baseline.
    base = np.concatenate([act[:n_rest], act[-n_rest:]])
    thr = max(base.mean() + 6 * base.std(), 0.3)
    active = np.flatnonzero(act > thr)
    if active.size == 0:
        raise ValueError("no movement detected")
    i_start, i_end = active[0], active[-1]

    # Turns: runs of yaw rate above threshold that sweep at least 120 degrees.
    turn_thr = 0.5  # rad/s
    turns = []
    for a, b in _segments(np.abs(yaw) > turn_thr):
        if a < i_start or b > i_end + int(FS):
            continue
        angle = np.degrees(abs(np.trapezoid(yaw[a:b], dx=1.0 / FS)))
        if angle >= 120:
            turns.append({"start_s": t[a], "end_s": t[b - 1], "angle_deg": float(angle)})

    phases: dict[str, float] = {}
    if len(turns) >= 2:
        t1, t2 = turns[0], turns[-1]
        if len(turns) > 2:
            warnings.append(f"{len(turns)} turns found; using the first and last")
        phases = {
            "walk_out": t1["start_s"] - t[i_start],
            "turn": t1["end_s"] - t1["start_s"],
            "walk_back": t2["start_s"] - t1["end_s"],
            "turn_to_sit": t[i_end] - t2["start_s"],
        }
    else:
        warnings.append(f"expected 2 turns, found {len(turns)}; phases not reported")

    # Steps: peaks of vertical acceleration while walking (outside turns).
    vert = _lowpass(np.sum((acc - gravity) * g_unit, axis=1), 3.0)
    walking = np.zeros_like(vert, dtype=bool)
    walking[i_start:i_end] = True
    for tr in turns:
        walking[int(tr["start_s"] * FS): int(tr["end_s"] * FS)] = False
    peaks, _ = find_peaks(np.where(walking, vert, 0.0), height=0.8, distance=int(0.3 * FS))
    walk_time = walking.sum() / FS
    cadence = 60.0 * len(peaks) / walk_time if walk_time > 0 else 0.0

    total = float(t[i_end] - t[i_start])
    return TugResult(
        total_s=round(total, 2),
        start_s=round(float(t[i_start]), 2),
        end_s=round(float(t[i_end]), 2),
        phases_s={k: round(float(v), 2) for k, v in phases.items()},
        turns=[{k: round(float(v), 2) for k, v in tr.items()} for tr in turns],
        steps=int(len(peaks)),
        cadence_steps_per_min=round(cadence, 1),
        at_risk=total >= STEADI_CUTOFF_S,
        warnings=warnings,
    )
