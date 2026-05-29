---
name: autonomous-tuning
description: Use as the train_file project-level orchestration skill for autonomous tuning workflows across data preprocessing, onsite calibration diagnosis, truck vehicle proxy model training, and differentiable controller implementation or parameter tuning. Use when a task spans multiple train_file skills or when routing is needed between data-preprocess, onsite-tuning, model-train-truck, and differentiable-control-tuning.
---

# Autonomous Tuning

## Scope

Use this as the project-level routing and orchestration skill for `train_file`.

This skill does not carry business scripts and does not replace the concrete skills. Use it to decide which concrete skill to load and how to sequence multi-step workflows.

Concrete skills:

- `data-preprocess`: record and CSV preprocessing.
- `onsite-tuning`: onsite log diagnosis and calibration recommendation.
- `model-train-truck`: truck-trailer residual vehicle proxy model training and inference.
- `differentiable-control-tuning`: differentiable controller implementation and end-to-end parameter tuning.

Do not install dependencies, run long jobs, deploy calibration values, or edit business repositories from this routing skill alone.

## Routing

Use `references/routing.md` to route single-step tasks:

- Data preprocessing, record files, topics, `*_interpolated.csv`, CSV normalization, segmentation, or speed-bin splitting: use `data-preprocess`.
- Onsite tuning, `analyze_run.py`, scenario diagnosis, rule-based parameter suggestions, `next_calibration.yaml`, or calibration review: use `onsite-tuning`.
- Truck vehicle proxy model, residual MLP, checkpoint, `train_main.py`, `inference_main.py`, or TruckSim automation: use `model-train-truck`.
- Differentiable controller, controller algorithm text, controller spec clarification, BPTT, TBPTT, plant selection, gradient diagnosis, or end-to-end controller parameter tuning: use `differentiable-control-tuning`.

For multi-step tasks, split the work into the smallest sequence of concrete skills. Do not copy detailed instructions from concrete skills into this skill.

## End-To-End Workflows

Read `references/end-to-end-workflows.md` when the user asks for a complete tuning pipeline.

Common chains:

- Raw data to onsite recommendation: `data-preprocess` -> `onsite-tuning`.
- Raw data to vehicle proxy: `data-preprocess` -> `model-train-truck`.
- Controller algorithm to automatic tuning: `differentiable-control-tuning` -> `model-train-truck` if a proxy model is needed -> `differentiable-control-tuning`.
- Field issue to controller update: `onsite-tuning` -> `data-preprocess` as needed -> `model-train-truck` as needed -> `differentiable-control-tuning`.

## Boundaries

Read `references/skill-boundaries.md` before changing skill organization.

Keep the four concrete skills as sibling skill directories. Do not nest them under this skill. Do not add `scripts/` or copied business code to this skill unless the user explicitly redesigns the skill architecture.

## Evaluation

Read `references/evaluation.md` when validating that these skills work in a fresh session, after creating or updating a skill, after moving skills to another workspace, or when agent behavior suggests routing or constraints are not being followed.

Read `references/requirements.txt` when inspecting environment dependencies. Do not install from it unless the user explicitly approves dependency installation.
