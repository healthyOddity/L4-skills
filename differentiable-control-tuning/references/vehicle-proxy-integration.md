# Vehicle Proxy Integration

Use this when connecting a learned vehicle proxy model to differentiable controller tuning.

## Source Of Proxy Model

Treat the `model-train-truck` skill as the source for truck-trailer residual proxy training, inference workflow, checkpoint semantics, and the preferred modular software.

Do not assume a checkpoint is compatible just because it loads. Check the model contract first.

## Compatibility Checklist

Verify:

- State definition and ordering.
- Control input definition and ordering.
- Sampling period `dt`.
- Units for speed, yaw rate, steering, torque, acceleration, and angles.
- Whether state is tractor reference point, rear-axle center, trailer pose, or relative trailer pose.
- MLP input feature layout.
- Residual output dimension and meaning.
- Normalization statistics stored with the checkpoint.
- Whether no-trailer fallback or trailer mode is active.

## Integration Targets

Likely tracked integration files:

- `sim/model/generic_hybrid_vehicle.py`
- `sim/model/truck_trailer_vehicle.py`
- `sim/model/truck_trailer_dynamics.py`
- `sim/model/vehicle_factory.py`
- `sim/configs/default.yaml`

Prefer adding adapter logic at the plant/model boundary rather than changing controller code to match checkpoint quirks.

## Validation

Before training controller parameters with the proxy:

- Run a forward rollout without optimization.
- Compare state scale and trajectory direction against expected behavior.
- Check for NaN or exploding state values.
- Check gradients can flow from tracking loss through the proxy to controller parameters.
- Validate with hard controller logic after training if training used smooth approximations.
