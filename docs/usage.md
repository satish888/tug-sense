# Usage

## Command line

Score a standard CSV:

```bash
tug-sense score my_trial.csv
```

Score phyphox exports (one file per sensor):

```bash
tug-sense score "Acceleration with g.csv" --gyro "Gyroscope.csv"
```

Print the full result as JSON:

```bash
tug-sense score my_trial.csv --json
```

Example output on the bundled synthetic trial:

```text
TUG time: 10.31 s
  walk_out      3.23 s
  turn          1.36 s
  walk_back     3.43 s
  turn_to_sit   2.29 s
steps: 13  cadence: 102.4 steps/min
below the 12 s STEADI screening cutoff (research use only)
```

## Python

```python
from tug_sense import load_csv, analyze

result = analyze(load_csv("my_trial.csv"))
print(result.total_s)       # total TUG time, s
print(result.phases_s)      # dict of phase durations, s
print(result.turns)         # start, end, and angle of each turn
print(result.at_risk)       # True if total >= 12 s
print(result.warnings)      # anything unusual about the recording
```

`result.to_dict()` returns everything as a plain dictionary.

## Synthetic trials

`simulate_tug()` makes a recording with known phase times, for testing your own pipeline:

```python
from tug_sense import simulate_tug, analyze

df, truth = simulate_tug(walk_out=4.0, turn=2.0, walk_back=4.0, turn_to_sit=3.0)
print(truth["total_s"], analyze(df).total_s)
```

Synthetic signals are simplified. They show that the code runs and recovers timing; they say nothing about accuracy on real people.
