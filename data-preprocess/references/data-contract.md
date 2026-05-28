# Data Contract

## Important Inputs

Typical record topics include localization pose, vehicle info, control debug, planner reference line, and algorithm state.

Important signal groups:

- Time and state: timestamp, controller enable, takeover or ADS state.
- Lateral: lateral error, heading error, yaw rate, steering feedback, steering target.
- Longitudinal: station error, speed error, acceleration, speed, torque.
- Reference trajectory: reference x, y, theta, kappa, velocity, acceleration.
- Actual trajectory: ENU position, yaw, vehicle-frame velocity.

## Output Expectations

Processed CSVs should be usable by downstream training or tuning scripts without additional manual column repair.

For detailed script-specific column tables, read `references/README_使用说明.md`.

Keep units consistent:

- Time in seconds or milliseconds as named by the column.
- Speed in m/s for model-facing features.
- Angles in degrees where existing scripts expect degrees.
- Torque in Nm.

## Segmentation Expectations

Effective dynamic segments should generally satisfy:

- Controller is enabled.
- Vehicle is not static unless static data is explicitly requested.
- Timestamps remain ordered.
- Segments are long enough to support downstream metrics or training.
