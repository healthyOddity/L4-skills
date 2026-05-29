# End-To-End Workflows

## Raw Data To Onsite Recommendation

Use this chain when the user starts from record data or raw CSV and wants field calibration advice:

1. Use `data-preprocess` to extract topics, align timestamps, generate `*_interpolated.csv`, and normalize data.
2. Use `onsite-tuning` to slice scenarios, calculate metrics, diagnose issues, and generate `next_calibration.yaml`.
3. Treat the output as an engineering recommendation, not directly deployable calibration.

## Raw Data To Vehicle Proxy

Use this chain when the user wants a learned truck vehicle proxy:

1. Use `data-preprocess` to create training-ready CSV segments.
2. Use `model-train-truck` to train or inspect the modular truck-trailer residual model.
3. Preserve checkpoint compatibility notes for downstream differentiable control.

## Controller Algorithm To Automatic Tuning

Use this chain when the user provides a controller algorithm description and wants automatic tuning:

1. Use `differentiable-control-tuning` to ask clarifying questions and build a structured controller spec.
2. Implement or modify the controller only after the spec is confirmed.
3. If a learned plant is needed, use `model-train-truck` to understand or produce the proxy checkpoint.
4. Return to `differentiable-control-tuning` for closed-loop training, validation, and tuned YAML interpretation.

## Field Issue To Controller Update

Use this chain when the user starts from a field issue:

1. Use `onsite-tuning` to diagnose the issue and identify affected metrics or parameters.
2. Use `data-preprocess` if the raw input still needs conversion or scenario splitting.
3. Use `model-train-truck` if the issue requires a better learned vehicle proxy.
4. Use `differentiable-control-tuning` if the issue requires controller structure changes or differentiable parameter tuning.
5. Validate the result before presenting any calibration or controller change as usable.
