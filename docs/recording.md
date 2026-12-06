# Record a trial

You need a smartphone with an accelerometer and a gyroscope, and the free [phyphox](https://phyphox.org) app.

1. In phyphox, open an experiment that records both **Acceleration (with g)** and **Gyroscope**, or record each one and export both.
2. Clip the phone to a belt at the lower back. Any orientation works.
3. Start recording. Sit still for about 2 seconds.
4. Do the TUG: stand up, walk to a line 3 m away, turn, walk back, and sit down.
5. Sit still for about 2 seconds more, then stop recording.
6. Export the data as CSV.

The still periods at the start and end matter: tug-sense uses them as the seated baseline.

## Safety

Follow your usual safety practice for mobility testing. Someone at risk of falling should be tested with a trained person beside them.

## Data from other devices

Any IMU works if you can export a CSV with these columns:

| Column | Meaning | Unit |
| --- | --- | --- |
| `t` | time | s |
| `ax`, `ay`, `az` | acceleration, gravity included | m/s² |
| `gx`, `gy`, `gz` | angular velocity | rad/s |
