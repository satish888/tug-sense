# tug-sense

[![tests](https://github.com/satish888/tug-sense/actions/workflows/tests.yml/badge.svg)](https://github.com/satish888/tug-sense/actions/workflows/tests.yml)
[![PyPI](https://img.shields.io/pypi/v/tug-sense.svg)](https://pypi.org/project/tug-sense/)
[![Python](https://img.shields.io/pypi/pyversions/tug-sense.svg)](https://pypi.org/project/tug-sense/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24860967.svg)](https://doi.org/10.5281/zenodo.24860967)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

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
pip install tug-sense
```

Or from source: `pip install -e ".[dev]"`. Full documentation: [satish888.github.io/tug-sense](https://satish888.github.io/tug-sense/).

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

## Validation status

tug-sense has not yet been validated on recordings from people; see [Validation status](https://satish888.github.io/tug-sense/validation/). A validation study on public, video-annotated datasets is in progress.

## Cite this

If you use tug-sense in research, please cite it:

> Namballa, S. tug-sense: Timed Up and Go scoring from smartphone inertial sensors (version 0.1.1). Zenodo. https://doi.org/10.5281/zenodo.24860967

BibTeX and other formats are in [CITATION.cff](CITATION.cff), or use GitHub's "Cite this repository" button.

## Used by

No projects are listed yet. If you use tug-sense in a study, course, or lab, please [tell us how](https://github.com/satish888/tug-sense/issues/new?template=usage-report.yml) and whether we may list you here.

## Contributing

Issues, questions, and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache License 2.0. See [LICENSE](LICENSE).
