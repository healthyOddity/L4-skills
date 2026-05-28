# Differentiable Control Workflow

## Standard Sequence

1. Enter `train_file/differentiable-control/sim`.
2. Inspect `configs/default.yaml` to confirm the selected plant and controller parameters.
3. Run tests or health checks when available.
4. Run baseline demo to generate tracking figures.
5. Run the appropriate training entry:
   - Prefer `optim/train_batch.py` for truck-trailer batched tuning.
   - Use `optim/train.py` only when the scalar path is specifically needed.
6. Run validation or A/B comparison using `optim/validate_batch.py`.
7. Use `optim/post_training.py` outputs to compare baseline and tuned parameters.

## Typical Commands

Run from `train_file/differentiable-control/sim`:

```powershell
python -m pytest tests/ -q
python run_demo.py --plant truck_trailer --save --no-show
python optim/train_batch.py --epochs 6 --plant truck_trailer
python optim/validate_batch.py --plant truck_trailer
```

Only run commands that are appropriate for the current environment. Do not install missing dependencies without asking the user.

## Result Checks

Confirm:

- Tuned YAML is written under `sim/configs/tuned/`.
- Parameter deltas are plausible and respect fixed physical constraints.
- Validation uses the intended hard-limit behavior.
- Improvements hold across scenarios, not only one trajectory.
- Figures and logs agree with the numeric metrics.

## Divergence Checklist

Check:

- Learning rate and gradient clipping.
- Long rollout length versus TBPTT window.
- Smooth approximations versus hard clamps.
- Per-trajectory loss normalization.
- Plant state scale and unit consistency.
- Whether a detached tensor, hard branch, or in-place op broke gradients.
