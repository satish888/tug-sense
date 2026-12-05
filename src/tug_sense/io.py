"""Loading IMU recordings into a standard frame.

The standard frame has columns: t (seconds), ax, ay, az (m/s^2, gravity
included), gx, gy, gz (rad/s).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

STANDARD_COLUMNS = ["t", "ax", "ay", "az", "gx", "gy", "gz"]


def _check(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in STANDARD_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"missing columns: {missing}")
    df = df[STANDARD_COLUMNS].astype(float).dropna()
    df = df.sort_values("t").drop_duplicates("t").reset_index(drop=True)
    if len(df) < 50:
        raise ValueError("recording is too short to analyze")
    return df


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load a CSV that already uses the standard column names."""
    return _check(pd.read_csv(path))


def load_phyphox(accel_csv: str | Path, gyro_csv: str | Path) -> pd.DataFrame:
    """Load the 'Acceleration with g' and 'Gyroscope' CSV exports from phyphox.

    phyphox writes one file per sensor, each with a time column followed by
    x, y, z columns. The two streams are merged onto the accelerometer clock
    by linear interpolation.
    """
    acc = pd.read_csv(accel_csv)
    gyr = pd.read_csv(gyro_csv)
    if acc.shape[1] < 4 or gyr.shape[1] < 4:
        raise ValueError("expected a time column and three axis columns in each file")
    t = acc.iloc[:, 0].to_numpy(float)
    tg = gyr.iloc[:, 0].to_numpy(float)
    out = {"t": t}
    for i, name in enumerate(["ax", "ay", "az"], start=1):
        out[name] = acc.iloc[:, i].to_numpy(float)
    for i, name in enumerate(["gx", "gy", "gz"], start=1):
        out[name] = np.interp(t, tg, gyr.iloc[:, i].to_numpy(float))
    return _check(pd.DataFrame(out))
