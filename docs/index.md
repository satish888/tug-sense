# tug-sense

tug-sense times the **Timed Up and Go (TUG)** mobility test from an accelerometer and gyroscope recording, such as a smartphone clipped to a belt at the lower back.

The TUG asks a person to stand up from a chair, walk 3 meters, turn, walk back, and sit down. A stopwatch gives one number. tug-sense also reports how that time was spent:

- total TUG time
- time walking out, turning, walking back, and turning to sit
- the size and duration of each turn
- step count and cadence
- whether the total is at or above the 12 s cutoff in the CDC STEADI falls toolkit

!!! warning "Research prototype"
    tug-sense is not a medical device. It has not yet been validated against reference measurements in people, and it must not be used to make clinical decisions. See [Validation status](validation.md).

## Quick start

```bash
pip install tug-sense
tug-sense demo
```

Then [record a trial](recording.md) with the free phyphox app and [score it](usage.md).

## Get involved

- Found a problem or have a question? [Open an issue](https://github.com/satish888/tug-sense/issues).
- Using tug-sense in a study, a class, or a clinic pilot? [Tell us how](https://github.com/satish888/tug-sense/issues/new?template=usage-report.yml). Real use cases guide what gets built next.
- Want to contribute code or data loaders? See [Contributing](contributing.md).
