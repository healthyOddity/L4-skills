# Controller Implementation Workflow

## Before Editing

1. Confirm the branch is `truck`.
2. Confirm the target file is tracked by `git ls-files`.
3. Confirm the controller spec is complete and user-approved.
4. Read the existing controller and tests before making changes.

## Implementation Rules

- Use existing local patterns from `sim/controller/lat_truck.py` and `sim/controller/lon.py`.
- Keep controller modules as PyTorch-compatible differentiable code.
- Do not introduce a new abstraction unless the confirmed spec requires it.
- Keep fixed physical and safety constants out of tunable parameters.
- Preserve production-like validation behavior where the repository already separates training approximations from hard logic.

## Differentiability Rules

- Use smooth clamp or soft transitions for training-time branches when gradients are needed.
- Use straight-through estimators for hard forward operations that should pass gradients.
- Avoid Python scalar extraction from tensors in differentiable paths.
- Avoid detached tensors and in-place mutation that may break autograd.
- Keep lookup table interpolation differentiable with respect to tunable table values.

## File Placement

- Existing lateral truck control changes usually belong in `sim/controller/lat_truck.py`.
- Existing longitudinal truck control changes usually belong in `sim/controller/lon.py`.
- Shared differentiable primitives usually belong in `sim/common.py`.
- Plant-facing interface changes usually belong in `sim/sim_loop.py` or `sim/model/vehicle_factory.py`.

## After Editing

Run the smallest approved checks:

- Targeted controller tests.
- Simulation loop smoke test.
- Gradient health check if parameters should learn.
- Short training run only with user approval.
- Validation/A-B comparison only after the smoke checks pass.
