# Tracked File Map

This skill is for the `truck` branch of `train_file/differentiable-control`.

Use only files returned by `git ls-files` unless the user explicitly names an untracked file.

## Controllers

- `sim/controller/lat_truck.py`
- `sim/controller/lon.py`
- `sim/controller/__init__.py`

## Vehicle Models And Plant Factory

- `sim/model/vehicle_factory.py`
- `sim/model/truck_trailer_vehicle.py`
- `sim/model/truck_trailer_dynamics.py`
- `sim/model/generic_hybrid_vehicle.py`
- `sim/model/dynamic_vehicle.py`
- `sim/model/dynamic_vehicle_v2.py`
- `sim/model/hybrid_dynamic_vehicle.py`
- `sim/model/vehicle.py`
- `sim/model/trajectory.py`

## Closed-Loop Simulation And Training

- `sim/sim_loop.py`
- `sim/common.py`
- `sim/config.py`
- `sim/optim/train.py`
- `sim/optim/train_batch.py`
- `sim/optim/validate_batch.py`
- `sim/optim/post_training.py`

## Config And Checkpoints

- `sim/configs/default.yaml`
- `sim/configs/checkpoints/*.pth`
- `sim/configs/tuned/*.yaml` that are tracked by git

## Tests

- `sim/tests/test_lat_truck.py`
- `sim/tests/test_lon.py`
- `sim/tests/test_sim_loop.py`
- `sim/tests/test_train.py`
- `sim/tests/test_train_batch.py`
- `sim/tests/test_truck_trailer_vehicle.py`
- `sim/tests/test_vehicle_factory.py`

## Design References

- `README.md`
- `docs/controller_spec.md`
- `docs/controller_spec_v2.md`
- `docs/controller_reproduction_workflow.md`
- `docs/tunable_params_analysis.md`
- `docs/bptt_gradient_explosion_analysis.md`
- `docs/project_overview_and_ai_workflow.md`
- `docs/truck_vehicle_parameters.md`
