"""tug-sense: score the Timed Up and Go (TUG) test from a smartphone's IMU.

Research prototype. Not a medical device and not validated for clinical use.
"""

from .io import load_csv, load_phyphox
from .analyze import TugResult, analyze
from .synthetic import simulate_tug

__all__ = ["load_csv", "load_phyphox", "analyze", "TugResult", "simulate_tug"]
__version__ = "0.1.0"
