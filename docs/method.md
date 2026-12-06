# How it works

This page describes the method in the current release (0.1.x).

The recording should start and end with the person seated and still. The method does not depend on how the device is oriented, as long as it is worn at the waist or lower back.

1. **Resample** accelerometer and gyroscope to a common 100 Hz clock.
2. **Find vertical.** A slow low-pass filter (0.3 Hz) on the accelerometer estimates the gravity direction.
3. **Turning rate.** The gyroscope is projected onto the gravity direction, giving the rate of rotation about the vertical axis.
4. **Start and end of movement.** A short moving average of how far the acceleration magnitude departs from its seated value, plus total rotation, is compared with the seated baseline at both ends.
5. **Turns.** Runs where the vertical turning rate exceeds 0.5 rad/s and sweep at least 120 degrees are turns. The first is the far turn; the last is the turn to sit.
6. **Phases.** Walk out runs from the start of movement to the first turn; walk back runs between the turns; turn to sit runs from the second turn to the end of movement.
7. **Steps.** Peaks in vertical acceleration during walking, outside turns.

## Known limitations

- Sit-to-stand and stand-to-sit are not reported separately. They are included in walk out and turn to sit.
- Fixed thresholds can miss very slow or interrupted turns, which are common in Parkinson's disease.
- The method needs still, seated periods at both ends of the recording.
- It has been tested only on synthetic recordings so far.

These limitations are being addressed in ongoing work, which will be documented here when it is released.
