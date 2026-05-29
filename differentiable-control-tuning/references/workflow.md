# Differentiable Control Workflow

## Standard Sequence

Run from `train_file/differentiable-control` unless noted.

1. Confirm the branch is `truck`.
2. Use `git ls-files` to identify tracked files; ignore untracked files unless the user names them.
3. If the user provides a natural-language controller algorithm, clarify it into a structured spec before editing.
4. Implement or modify the controller in tracked files.
5. Enter `sim` and inspect `configs/default.yaml` for plant and controller settings.
6. Run targeted tests or health checks when available.
7. Run a baseline demo.
8. Run the appropriate training entry.
9. Run validation or A/B comparison.
10. Use post-training outputs to compare baseline and tuned parameters.

## Controller Spec To Tuning Sequence

1. Ask the clarification questions in `controller-spec-template.md`.
2. Produce a structured spec and confirm it with the user.
3. Follow `controller-implementation-workflow.md` to implement differentiable logic.
4. If a learned proxy model is required, follow `vehicle-proxy-integration.md`.
5. Follow `validation-checklist.md` before claiming the controller is ready for tuning.

## Typical Commands

Run from `train_file/differentiable-control/sim`:

```powershell
python -m pytest tests/ -q
python run_demo.py --plant truck_trailer --save --no-show
python optim/train_batch.py --epochs 6 --plant truck_trailer
python optim/validate_batch.py --plant truck_trailer
```

Prefer `optim/train_batch.py` for truck-trailer batched tuning. Use `optim/train.py` only when the scalar path is specifically needed.

Only run commands that are appropriate for the current environment. Do not install missing dependencies without asking the user.

## Result Checks

Confirm:

- Tuned YAML is written under `sim/configs/tuned/`.
- Parameter deltas are plausible and respect fixed physical constraints.
- Validation uses the intended hard-limit behavior.
- Improvements hold across scenarios, not only one trajectory.
- Figures and logs agree with the numeric metrics.
