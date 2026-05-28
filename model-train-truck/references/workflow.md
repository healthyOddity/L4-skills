# Model Train Truck Workflow

## Default Software Version

Use the newer modular software by default:

```powershell
python truck_trailer_residual_modular/train_main.py
python truck_trailer_residual_modular/inference_main.py
python truck_trailer_residual_modular/base_model_demo.py
```

Run these from `scripts/model_train_truck` unless paths are absolute.

The legacy root scripts are copied for compatibility only:

- `train_truck_trailer_residual.py`
- `ditui_truck_trailer_residual.py`
- `truck_trailer_base_model.py`

Use them only when explicitly reproducing the old single-file workflow.

## Recommended Reading Order

1. `references/README.md`
2. `references/truck_trailer_residual_modular/README.md`
3. `references/truck_trailer_residual_modular/TRAINING_PROCESS.md`
4. `references/truck_trailer_residual_modular/EXPERIMENT_REPRODUCTION.md`
5. `references/truck_trailer_residual_modular/DIFFERENTIABLE_DYNAMICS_PROXY_MODULE.md`

## Main Tasks

- Training: use `truck_trailer_residual_modular/train_main.py`.
- Open-loop inference: use `truck_trailer_residual_modular/inference_main.py`.
- Nominal base-model check: use `truck_trailer_residual_modular/base_model_demo.py`.
- Recursive or single-step diagnostics: use the specific diagnostic scripts under `truck_trailer_residual_modular/`.
- TruckSim batch automation: use `trucksim_automation.py` only when the user explicitly asks for automation.

## Cautions

- Do not run long training or TruckSim automation without explicit approval.
- Do not install dependencies automatically.
- Checkpoint compatibility depends on input/output feature layout and state semantics.
- Existing `.pth` files are copied as model resources, but retraining may be required when code or feature definitions change.
