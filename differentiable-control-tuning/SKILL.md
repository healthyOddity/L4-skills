---
name: differentiable-control-tuning
description: Use when working on train_file/differentiable-control for differentiable controller reproduction, BPTT or TBPTT tuning, plant selection, training and validation runs, tuned YAML interpretation, gradient stability diagnosis, or controller parameter optimization.
---

# Differentiable Control Tuning

## Scope

Work in `train_file/differentiable-control` unless the user explicitly asks to touch another directory. Treat this project as a differentiable closed-loop controller tuning framework, not as a generic PyTorch training repo.

Do not install packages or change environment setup without asking the user first.

## Core Model

Use this mental model:

1. Reference trajectory enters a differentiable controller implemented as `nn.Module`.
2. The controller outputs steering and longitudinal commands at 50 Hz.
3. A configured vehicle plant advances the state.
4. Tracking loss is accumulated over time.
5. BPTT or TBPTT backpropagates through the closed-loop rollout to tune selected controller parameters.

Training code may use smooth approximations or straight-through estimators. Validation should preserve the intended hard-limit behavior where the project already distinguishes training and validation modes.

## Key Files

- `sim/controller/lat_truck.py`: lateral controller reproduction and tunable lateral parameters.
- `sim/controller/lon.py`: longitudinal cascaded PID and torque or acceleration command logic.
- `sim/model/vehicle_factory.py`: plant selection from config.
- `sim/model/truck_trailer_vehicle.py` and `sim/model/truck_trailer_dynamics.py`: truck-trailer plant path.
- `sim/model/generic_hybrid_vehicle.py`: checkpoint-driven hybrid plant path.
- `sim/sim_loop.py`: 50 Hz closed-loop rollout.
- `sim/optim/train.py`: scalar training path.
- `sim/optim/train_batch.py`: batched truck-trailer training path.
- `sim/optim/validate_batch.py`: batched validation and A/B comparisons.
- `sim/optim/post_training.py`: post-training figures, parameter comparison, and experiment logs.
- `sim/configs/default.yaml`: baseline controller, plant, and simulation configuration.
- `sim/configs/tuned/`: tuned parameter YAML outputs.

Read `references/workflow.md` for the standard run sequence and validation expectations.

## Working Rules

Before editing, identify whether the task is about controller reproduction, vehicle plant behavior, loss or optimization, config and parameters, or result analysis.

Prefer small changes scoped to the relevant component:

- Controller reproduction changes belong in `sim/controller/*`.
- Plant or state propagation changes belong in `sim/model/*` or `sim/sim_loop.py`.
- Training stability changes belong in `sim/optim/*`.
- Parameter defaults and selected plant belong in `sim/configs/*.yaml`.

Do not rewrite controller formulas, lookup table semantics, hard limits, or physical constants unless the user asks for that exact change or the existing implementation is demonstrably inconsistent with the project spec.

When diagnosing divergence, check gradient path health, clamp or rate-limit behavior, loss normalization, trajectory length, TBPTT truncation, learning rate, and plant differentiability before proposing architectural changes.

## Validation

Choose the lightest validation that matches the change:

- Config or documentation only: inspect the affected YAML or markdown and confirm paths.
- Controller or common differentiable ops: run targeted tests if available.
- Training-loop or plant changes: run a small demo or short training/validation command before claiming success.
- Result interpretation: inspect generated YAML, figures, logs, and parameter deltas.

If a command would require missing dependencies, GPU resources, or package installation, stop and report the exact blocker. Do not install dependencies automatically.
