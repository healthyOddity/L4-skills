# Validation Checklist

## Static Checks

- Target files are tracked by `git ls-files`.
- The branch is `truck`.
- Untracked files were ignored unless explicitly named by the user.
- The controller spec is complete and confirmed.
- Fixed physical constants and safety limits were not made tunable by accident.

## Controller Checks

- Inputs, units, and outputs match the structured spec.
- Tensor operations stay differentiable in the training path.
- Lookup tables use differentiable interpolation for tunable values.
- Hard limits and rate limits have explicit training and validation behavior.
- State variables reset correctly between trajectories.

## Simulation Checks

- Closed-loop rollout runs with the selected plant.
- No NaN or exploding state appears in short scenarios.
- Tracking loss is finite.
- Tunable parameters receive gradients.
- Gradients are not dominated by one trajectory or one metric.

## Training Checks

- Start with a short approved run before long training.
- Prefer `optim/train_batch.py` for truck-trailer batched tuning.
- Track parameter deltas, loss curve, and per-scenario behavior.
- Save tuned YAML and compare it against baseline config.

## Validation Checks

- Run validation or A/B comparison after tuning.
- Confirm improvements hold across scenarios, not just one trajectory.
- Confirm validation uses intended hard-limit behavior.
- Inspect figures, YAML logs, and parameter changes together.
- Report residual risk and any dependency or runtime limitation.
