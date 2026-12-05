# tug-sense

Score the Timed Up and Go (TUG) fall-risk test from the motion sensors in an ordinary smartphone.

The TUG test is part of the CDC's STEADI falls-prevention toolkit: a person stands up from a chair, walks 3 meters, turns, walks back and sits down. A time of 12 seconds or more suggests a higher risk of falling. Clinics usually time it with a stopwatch, which gives one number and nothing about how the person moved.

`tug-sense` takes the phone's accelerometer and gyroscope recording and returns:

- the total TUG time
- the time spent walking out, turning, walking back, and turning to sit
- the size and duration of each turn
- step count and cadence
- whether the time is at or above the 12 second STEADI cutoff

> **Research prototype.** This is not a medical device, has not been validated on patients, and must not be used to make clinical decisions.

## How it works

The method does not care how the phone is held, as long as it is worn at the waist or lower back:

1. Gravity, estimated with a slow low-pass filter, gives the vertical axis.
2. Movement is found where the acceleration magnitude and rotation rise above the seated baseline at the start and end of the recording.
3. Turns are runs of rotation about the vertical axis that sweep at least 120 degrees. The first and last are the far turn and the turn to sit.
4. Steps are peaks in vertical acceleration while walking.

## Install

```bash
pip install -e ".[dev]"
```

## Use

Try it on a synthetic trial:

```bash
tug-sense demo
tug-sense score examples/synthetic_trial.csv
```

Score your own recording, as a CSV with columns `t, ax, ay, az, gx, gy, gz` (seconds, m/s² with gravity, rad/s):

```bash
tug-sense score my_trial.csv --json
```

Or straight from the free [phyphox](https://phyphox.org) app's exports:

```bash
tug-sense score "Acceleration with g.csv" --gyro "Gyroscope.csv"
```

From Python:

```python
from tug_sense import load_csv, analyze

result = analyze(load_csv("my_trial.csv"))
print(result.total_s, result.phases_s, result.at_risk)
```

## Recording a trial

1. In phyphox, open a recording that logs both "Acceleration (with g)" and "Gyroscope", or record each and export both.
2. Clip the phone to a belt at the lower back.
3. Start recording, sit still for 2 seconds, do the TUG test, then sit still for 2 seconds more.
4. Stop and export as CSV.

## Tests

```bash
pytest
```

The tests use synthetic recordings with known phase times. They check that the pipeline runs and recovers timing. They do not show accuracy on real people.

## Roadmap

- [ ] Validate against stopwatch timing on recordings from healthy volunteers
- [ ] Benchmark on a public IMU dataset that includes TUG trials
- [ ] Add confidence estimates, so a poor recording is flagged instead of scored
- [ ] Clinical pilot with a physical therapy partner, under IRB approval

## Citation

If you use this software, please cite it using the metadata in [CITATION.cff](CITATION.cff).

## License

Apache License 2.0. See [LICENSE](LICENSE).
