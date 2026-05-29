# Skill Boundaries

## Autonomous Tuning

`autonomous-tuning` is a router and orchestrator.

It should contain:

- Routing rules.
- Cross-skill workflow order.
- High-level boundaries and safety constraints.

It should not contain:

- Business scripts.
- Copied project repositories.
- Checkpoints.
- Large reference dumps from concrete skills.
- Nested copies of other skills.

## Concrete Skills

Concrete skills own the execution details:

- `data-preprocess` owns preprocessing scripts and data contracts.
- `onsite-tuning` owns onsite analysis scripts, configs, and output contracts.
- `model-train-truck` owns truck residual model scripts, checkpoints, and modular training workflow.
- `differentiable-control-tuning` owns controller spec clarification, tracked-file-only controller implementation, and differentiable tuning workflow.

## Organization Rule

Keep all skills as sibling directories under `train_file/skills`.

Do not move concrete skills under `autonomous-tuning`. Nested skills may not be discovered as independent skills, and the ownership boundary becomes unclear.

## Execution Rule

When a task requires work, route to the concrete skill first. Use this skill only to decide the order and boundaries.
