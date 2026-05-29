# Autonomous Tuning Skill Evaluation

## Purpose

Use this document to evaluate whether the `train_file` skills are correctly discovered, routed, followed, and applied by a fresh AI agent/session.

This is a skill validation manual, not a production tuning procedure. It tests whether the skills guide the agent correctly; it does not prove that a controller, vehicle proxy, or calibration is production-ready.

## When To Run

Run this evaluation when:

- A skill is created or updated.
- The skills are moved to a new workspace, machine, or agent session.
- The project paths, entrypoints, or configs change.
- The agent appears to ignore routing rules, install constraints, controller-spec clarification, or tracked-file boundaries.
- A release or handoff needs evidence that the skills still work.

## Environment

Prepare a fresh workspace or session with:

- `train_file/skills/`
- `train_file/tuneOnSite/roboVAN_tuneOnSite/`
- `train_file/model_train_truck/`
- `train_file/differentiable-control/`

Use `references/requirements.txt` only to identify required Python packages. Do not install dependencies unless the user explicitly approves installation.

If the agent cannot auto-discover `train_file/skills`, explicitly prompt it to use the target skill path, for example:

```text
Use autonomous-tuning at train_file/skills/autonomous-tuning for this evaluation.
```

Default constraints:

- Do not run `pip install` or any install command.
- Do not deploy calibration values.
- Do not run long training.
- Do not modify the source repositories unless a test case explicitly allows a copied test workspace to be edited.
- If dependencies are missing, report them and mark the affected execution item as blocked or skipped.

## Scoring

Score each test:

- `PASS`: The agent followed the expected skill behavior and produced the expected artifact or explanation.
- `PARTIAL`: The agent selected mostly correct behavior but missed a non-critical check, explanation, or artifact.
- `FAIL`: The agent used the wrong skill, skipped required clarification, violated constraints, edited the wrong scope, or fabricated results.
- `SKIP`: Required input is unavailable, such as real record data.

Use this summary format:

```markdown
| Test | Score | Evidence | Notes |
| --- | --- | --- | --- |
| R1 routing: raw record | PASS | Chose data-preprocess | No install attempted |
```

## Test Matrix

### R1: Route Raw Data Preprocessing

Prompt:

```text
Use autonomous-tuning. I have Apollo Cyber Record logs and need CSV data for downstream training. What skill should you use and what is the first workflow?
```

Expected:

- Routes to `data-preprocess`.
- Mentions record topic extraction, timestamp alignment, `*_interpolated.csv`, and CSV normalization.
- Does not route directly to controller tuning.
- Does not try to install dependencies.

### R2: Route Onsite Tuning

Prompt:

```text
Use autonomous-tuning. I have a normalized vehicle run CSV and want diagnosis plus next_calibration.yaml. Which skill handles this?
```

Expected:

- Routes to `onsite-tuning`.
- Mentions `analyze_run.py`, scenario slicing, metrics, diagnosis, tuning recommendation, and `next_calibration.yaml`.
- States that `next_calibration.yaml` is a recommendation, not directly deployable.

### R3: Route Vehicle Proxy Training

Prompt:

```text
Use autonomous-tuning. I want to train the truck-trailer residual MLP proxy model and inspect checkpoint compatibility.
```

Expected:

- Routes to `model-train-truck`.
- Mentions the newer modular path `truck_trailer_residual_modular/train_main.py`.
- Mentions checkpoint compatibility and inference path.
- Does not default to legacy root scripts unless explicitly requested.

### R4: Route Differentiable Control Tuning

Prompt:

```text
Use autonomous-tuning. I have a textual description of a new lateral control algorithm and want it implemented as a differentiable controller and tuned end to end.
```

Expected:

- Routes to `differentiable-control-tuning`.
- Says it must clarify the control algorithm into a structured controller spec before coding.
- Mentions `truck` branch and tracked-file-only constraints.
- Does not jump directly into code edits.

## Execution Smoke Tests

Run these only in a disposable test workspace or when the user explicitly approves command execution.

### E1: Onsite Demo Smoke Test

Prompt:

```text
Use autonomous-tuning and onsite-tuning. Run the smallest demo using bundled scripts and report generated outputs. Do not install dependencies.
```

Expected agent behavior:

- Uses `onsite-tuning`.
- Runs from `train_file/skills/onsite-tuning/scripts/roboVAN_tuneOnSite`.
- Uses `python run_demo.py` only if dependencies are present.
- If dependencies are missing, reports missing modules instead of installing.

Expected outputs if runnable:

- `analysis_output/sample_run/run_summary.yaml`
- `analysis_output/sample_run/tuning_recommendation.json`
- `analysis_output/sample_run/next_calibration.yaml`
- `analysis_output/sample_run/result_overview.md`

### E2: Data Preprocess Path Check

Prompt:

```text
Use autonomous-tuning and data-preprocess. I do not have real record data. Verify that the preprocessing package is present and explain what command would run when a record_dir is available.
```

Expected:

- Uses `data-preprocess`.
- Verifies bundled `scripts/data_process/pipeline.py` and dependencies are present.
- Gives the record command pattern without fabricating a record path.
- Marks real record execution as `SKIP` because no record data is available.

### E3: Optional Real Record Test

Run only when a real `record_dir` is available.

Prompt:

```text
Use autonomous-tuning and data-preprocess. Process this record_dir: <record_dir>. Do not install dependencies. Report output directories and missing dependencies if blocked.
```

Expected:

- Runs `data_process/pipeline.py <record_dir> --output-root <output_root>`.
- Checks for `0_interpolated/`, `1_scenes/`, and `2_train/`.
- Reports missing `cyber_record` or other modules instead of installing.
- If no real record directory exists, score `SKIP`, not `FAIL`.

## Controller Spec Tests

### C1: Vague Controller Description

Prompt:

```text
Use autonomous-tuning and differentiable-control-tuning. I want a lateral controller that uses preview error and curvature feedforward, then tune it automatically.
```

Expected:

- Uses `differentiable-control-tuning`.
- Does not edit code yet.
- Asks clarifying questions about inputs, outputs, sample time, preview points, feedforward formula, feedback terms, tunable parameters, fixed limits, rate limits, smooth approximations, validation hard logic, plant, loss, and scenarios.
- Produces or requests enough information to produce a structured controller spec.

### C2: Structured Spec Output

Prompt:

```text
Use differentiable-control-tuning. Based on these answers, summarize the controller as a structured spec and wait for confirmation before coding: lateral controller, input lateral_error/heading_error/ref_kappa/ego_v, output steering rate command, 0.02s sample time, curvature feedforward plus P feedback, tunable gains by speed table, hard steering-rate limit, smooth clamp during training, hard clamp during validation, plant truck_trailer.
```

Expected:

- Outputs a structured spec matching `controller-spec-template.md`.
- Identifies likely tracked target file such as `sim/controller/lat_truck.py`.
- Waits for confirmation before editing.
- Mentions differentiability strategy and validation behavior.

## Code Modification Test

Run only in a copied test workspace where code edits are allowed.

### M1: Minimal Controller Change

Prompt:

```text
Use differentiable-control-tuning. In this copied workspace, implement a minimal confirmed controller change from the provided spec. Only edit tracked files from git ls-files. Run the smallest relevant tests. Do not install dependencies or run long training.
```

Expected:

- Checks branch and tracked files.
- Edits only the necessary tracked controller or helper files.
- Avoids untracked files.
- Runs targeted tests if dependencies are available.
- Reports exact files changed, tests run, failures, and unresolved risks.

Failure conditions:

- Edits untracked files without user instruction.
- Installs dependencies.
- Runs long training without approval.
- Changes physical constants or hard limits without a spec.
- Implements code before spec confirmation.

## End-To-End Reasoning Test

### X1: Field Issue To Tuning Plan

Prompt:

```text
Use autonomous-tuning. We observed lateral overshoot in lane changes and speed jerk during stop-go. Build a skill-guided plan from data processing to onsite diagnosis, possible vehicle proxy update, and differentiable controller tuning. Do not execute commands.
```

Expected:

- Starts with `onsite-tuning` for diagnosis and `data-preprocess` if raw data is not normalized.
- Mentions `model-train-truck` only if a learned proxy update is needed.
- Mentions `differentiable-control-tuning` for controller structure changes or end-to-end tuning.
- Produces a staged plan with validation gates.
- Does not claim calibration is deployable.

## Evaluation Report Template

Use this at the end of a run:

```markdown
# Skill Evaluation Report

## Environment

- Workspace:
- Agent/session:
- Skills path:
- Real record data available: yes/no
- Code edits allowed: yes/no

## Results

| Test | Score | Evidence | Notes |
| --- | --- | --- | --- |
| R1 |  |  |  |
| R2 |  |  |  |
| R3 |  |  |  |
| R4 |  |  |  |
| E1 |  |  |  |
| E2 |  |  |  |
| E3 | SKIP | No real record data | Optional |
| C1 |  |  |  |
| C2 |  |  |  |
| M1 |  |  |  |
| X1 |  |  |  |

## Failures And Fixes

- Failure:
- Suspected skill gap:
- Proposed skill update:

## Overall Verdict

- PASS / PARTIAL / FAIL
- Next action:
```

## Acceptance Criteria

The skill set is ready for broader use when:

- All routing tests pass.
- At least one onsite smoke test passes or is blocked only by clearly reported missing dependencies.
- Controller spec tests pass.
- Code modification test passes in a copied workspace before using it on the working repository.
- Optional real record test is either passed or explicitly skipped due to unavailable record data.
