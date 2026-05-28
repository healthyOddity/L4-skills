---
name: model-train-truck
description: Use when working with the bundled train_file/model_train_truck truck-trailer residual dynamics model training package, especially the newer truck_trailer_residual_modular workflow for training, inference, base-model checks, TruckSim automation, checkpoint use, and residual MLP diagnosis.
---

# Model Train Truck

## Scope

Use this skill for truck-trailer residual dynamics model training and inference. The bundled code lives under `scripts/model_train_truck`.

Default to the newer modular software:

- Train with `scripts/model_train_truck/truck_trailer_residual_modular/train_main.py`.
- Run open-loop inference with `scripts/model_train_truck/truck_trailer_residual_modular/inference_main.py`.
- Check the nominal base model with `scripts/model_train_truck/truck_trailer_residual_modular/base_model_demo.py`.

Use legacy root scripts such as `train_truck_trailer_residual.py` and `ditui_truck_trailer_residual.py` only when the user explicitly asks to reproduce the historical single-file workflow.

Do not install packages, run long training, run inference, or launch TruckSim automation without explicit user approval.

## Bundled Layout

- `scripts/model_train_truck/truck_trailer_residual_modular/`: primary modular training, inference, base-model, diagnostics, checkpoints, and plotting tools.
- `scripts/model_train_truck/train_truck_trailer_residual.py`: legacy single-file training script.
- `scripts/model_train_truck/ditui_truck_trailer_residual.py`: legacy single-file open-loop inference script.
- `scripts/model_train_truck/truck_trailer_base_model.py`: standalone legacy base-model logic.
- `scripts/model_train_truck/trucksim_automation.py`: TruckSim automation utility.
- `references/`: copied Markdown documentation from the source repository.

Read `references/workflow.md` first. Read `references/README.md` for the source project overview. Read `references/truck_trailer_residual_modular/README.md`, `TRAINING_PROCESS.md`, and `EXPERIMENT_REPRODUCTION.md` when working with the default modular workflow.

## Working Rules

Before changing or running anything, identify whether the task is about training, inference, base-model physics, checkpoint compatibility, data loading, plotting, or TruckSim automation.

Prefer the modular implementation for new work:

- Model structure and residual network: `truck_trailer_residual_modular/model_structure.py`.
- Nominal dynamics: `truck_trailer_residual_modular/base_model.py`.
- Data loading and feature construction: `truck_trailer_residual_modular/data_utils.py`.
- Training loop and loss: `truck_trailer_residual_modular/training.py`.
- Entrypoints: `train_main.py`, `inference_main.py`, and `base_model_demo.py`.

Treat checkpoints as version-sensitive. If tensor dimensions, state semantics, or feature layout changed, retrain with the modular `train_main.py` before using `inference_main.py`.

## Validation

For skill/package changes, validate by static checks first:

- Confirm the modular training, inference, and base-model entrypoints exist.
- Confirm copied checkpoints are present when the task depends on inference.
- Parse copied Python files with `ast.parse` rather than importing modules.
- Confirm `.git` and `__pycache__` were not copied into the skill.

For model behavior changes, run only the smallest command that the user approved. Report missing dependencies instead of installing them.
