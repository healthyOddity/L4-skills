# Controller Spec Template

Do not implement a new or modified controller from a vague natural-language description. First ask enough questions to complete this spec.

## Clarification Questions

Ask only the missing questions that materially affect implementation:

- Is the controller lateral, longitudinal, or combined lateral-longitudinal?
- What are the input signals and units?
- What are the output commands and units?
- What is the sampling period?
- What state variables or memory does the controller keep?
- What is the control structure: PID, feedforward plus feedback, multi-point preview, state feedback, lookup table, or switch logic?
- Which parameters are tunable and which are fixed physical or safety constraints?
- What lookup tables exist, and how should interpolation work?
- What hard limits, dead zones, clamps, rate limits, or saturation rules are required?
- During training, may hard logic be replaced with smooth approximations or straight-through estimators?
- During validation, should hard production logic be restored?
- Which plant should be used: `truck_trailer`, `generic_hybrid`, or a learned vehicle proxy checkpoint?
- What loss terms and scenario classes define success?

## Structured Spec

Use this structure when summarizing the user's answers:

```yaml
controller:
  name:
  type: lateral | longitudinal | combined
  target_file:
  sample_time_s:
inputs:
  - name:
    unit:
    source:
outputs:
  - name:
    unit:
    consumer:
state:
  - name:
    init:
    update_rule:
control_law:
  structure:
  equations:
  lookup_tables:
  switch_logic:
tunable_parameters:
  - name:
    initial_value:
    bounds:
    transform:
fixed_parameters:
  - name:
    value:
    reason:
limits:
  clamps:
  rate_limits:
  dead_zones:
differentiability:
  smooth_approximations:
  straight_through_estimators:
  train_mode_behavior:
  validation_mode_behavior:
plant:
  name:
  checkpoint:
  state_definition:
  control_definition:
loss:
  terms:
  weights:
  normalization:
validation:
  scenarios:
  metrics:
  acceptance_criteria:
```

Ask the user to confirm this spec before editing tracked source files.
