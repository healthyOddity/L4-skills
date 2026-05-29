# Skill Routing

Use this file to select the concrete skill for a task.

## Data Preprocessing

Use `data-preprocess` when the task mentions:

- Apollo Cyber Record data.
- Record topic extraction.
- `*_interpolated.csv`.
- CSV normalization.
- Timestamp conversion.
- Controller-enable filtering.
- Scenario splitting or speed-bin splitting before model training or tuning.

## Onsite Tuning

Use `onsite-tuning` when the task mentions:

- Onsite calibration or field tuning.
- `analyze_run.py`.
- `tuning_pipeline.py`.
- Scenario diagnosis.
- Metric calculation.
- Rule-based parameter recommendations.
- `next_calibration.yaml`.
- Reviewing whether recommendations are deployable.

## Truck Vehicle Proxy Model

Use `model-train-truck` when the task mentions:

- Truck-trailer residual dynamics model.
- Vehicle proxy model training or inference.
- Residual MLP.
- Checkpoints.
- `truck_trailer_residual_modular`.
- `train_main.py`, `inference_main.py`, or `base_model_demo.py`.
- TruckSim automation.

## Differentiable Control Tuning

Use `differentiable-control-tuning` when the task mentions:

- Differentiable controller implementation.
- Natural-language controller algorithm clarification.
- Controller spec.
- BPTT or TBPTT.
- Closed-loop differentiable tuning.
- Plant selection.
- Gradient stability.
- Tuned YAML interpretation.
- End-to-end controller parameter optimization.

## Ambiguous Tasks

If a task spans several areas, identify the entry point first:

- Raw data first: start with `data-preprocess`.
- Field diagnosis first: start with `onsite-tuning`.
- Learned plant first: start with `model-train-truck`.
- Controller design first: start with `differentiable-control-tuning`.
