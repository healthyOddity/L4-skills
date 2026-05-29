---
name: differentiable-control-tuning
description: Use when working on the truck branch of train_file/differentiable-control for tracked-file-only differentiable controller implementation, natural-language controller spec clarification, vehicle proxy integration, BPTT or TBPTT tuning, plant selection, training and validation runs, tuned YAML interpretation, gradient stability diagnosis, or controller parameter optimization.
---

# Differentiable Control Tuning

## Scope

Use this skill for `train_file/differentiable-control` on the `truck` branch. This is a thin workflow skill: call and edit the original repository files directly, and do not copy the repository into this skill.

Use only files returned by `git ls-files` in `train_file/differentiable-control`. Ignore untracked files unless the user explicitly names them.

Do not install packages, run long training, change physical constants, or change hard-limit semantics without explicit user approval.

## Core Workflow

Use this sequence for controller automation:

1. Read the user's natural-language control algorithm description.
2. Ask follow-up questions until the controller structure is explicit.
3. Convert the answers into a structured controller spec.
4. Ask the user to confirm the spec before coding.
5. Implement or modify the differentiable controller in tracked source files.
6. Connect the controller to the selected plant or vehicle proxy model.
7. Run the smallest approved checks: tests, demo, gradient health, short training, then validation.
8. Report tuned parameters, validation behavior, residual risks, and whether validation used hard logic or smooth training approximations.

Never jump directly from a vague algorithm description to controller code. Use `references/controller-spec-template.md` to clarify the spec first.

## Key Tracked Files

- `sim/controller/lat_truck.py`: lateral controller reproduction and tunable lateral parameters.
- `sim/controller/lon.py`: longitudinal cascaded PID and torque or acceleration command logic.
- `sim/model/vehicle_factory.py`: plant selection from config.
- `sim/model/truck_trailer_vehicle.py` and `sim/model/truck_trailer_dynamics.py`: truck-trailer plant path.
- `sim/model/generic_hybrid_vehicle.py`: checkpoint-driven hybrid or proxy plant path.
- `sim/sim_loop.py`: 50 Hz closed-loop rollout.
- `sim/optim/train.py`: scalar training path.
- `sim/optim/train_batch.py`: batched truck-trailer training path.
- `sim/optim/validate_batch.py`: batched validation and A/B comparisons.
- `sim/optim/post_training.py`: post-training figures, parameter comparison, and experiment logs.
- `sim/configs/default.yaml`: baseline controller, plant, and simulation configuration.

Read `references/tracked-file-map.md` before editing. Read `references/workflow.md` for the end-to-end tuning workflow.

## Controller Implementation Rules

Before editing controller code, classify the task:

- Modify existing lateral logic in `sim/controller/lat_truck.py`.
- Modify existing longitudinal logic in `sim/controller/lon.py`.
- Add a new controller module only when the confirmed spec cannot fit the existing tracked modules.
- Modify plant selection or proxy integration in `sim/model/*` only when controller code needs a different plant interface.

Preserve differentiability:

- Replace training-time hard branches with smooth approximations when needed.
- Use straight-through estimators only when hard forward behavior must be preserved.
- Keep validation behavior faithful to intended hard limits where the project distinguishes training and validation modes.
- Avoid detached tensors, in-place ops that break gradients, and non-differentiable table or switch logic unless explicitly handled.

## Vehicle Proxy Integration

When the controller should use a learned vehicle proxy, treat `model-train-truck` as the source of the proxy model workflow and checkpoint semantics. Before wiring a checkpoint into this repo, verify state definition, control input, `dt`, units, feature layout, residual output dimensions, and checkpoint compatibility.

Read `references/vehicle-proxy-integration.md` before connecting a learned vehicle model.

## Validation

Choose the lightest validation that matches the change:

- Spec or documentation only: inspect references and tracked paths.
- Controller logic: run targeted controller tests if available.
- Plant or proxy changes: run factory/model tests and a small demo.
- Training-loop changes: run a short approved training command and validation.
- Result interpretation: inspect tuned YAML, figures, logs, and parameter deltas.

If dependencies, GPU resources, or long runtime are required, stop and ask the user. Do not install dependencies automatically.
