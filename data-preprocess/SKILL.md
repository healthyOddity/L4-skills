---
name: data-preprocess
description: Use when processing train_file/tuneOnSite/roboVAN_tuneOnSite/data_process data or the bundled data-preprocess skill scripts, including Apollo Cyber Record extraction, topic field extraction, timestamp conversion, CSV normalization, controller-enable segmentation, scene classification, speed-bin splitting, and training-data statistics generation.
---

# Data Preprocess

## Scope

Use the bundled scripts in this skill for raw record or CSV conversion into usable training or tuning datasets. The scripts are copied from `train_file/tuneOnSite/roboVAN_tuneOnSite/data_process` with the helper and config files needed to run as a self-contained preprocessing package.

Do not install packages or change environment setup without asking the user first.

## Pipeline Model

Use this flow:

1. Extract target topics from Apollo Cyber Record files.
2. Align signals by timestamp, using control debug time as the main reference where implemented.
3. Convert and normalize raw CSV fields into training-friendly columns.
4. Filter and split effective controller-enabled dynamic segments.
5. Classify and split scenes or speed bins when requested.
6. Generate statistics to verify the processed dataset.

## Key Files

- `scripts/data_process/pipeline.py`: end-to-end preprocessing pipeline.
- `scripts/data_process/extract_topic_truck_trq.py`: main record extraction entry for target topics and derived vehicle signals.
- `scripts/data_process/csvdata_new_truck.py`: raw CSV conversion, column renaming, unit normalization, and segment output.
- `scripts/data_process/classify_and_split.py`: scenario classification and file splitting.
- `scripts/data_process/convert_timestamp.py`: timestamp conversion utility.
- `scripts/data_process/generate_statistics.py`: processed-data statistics report generation.
- `scripts/data_process/requirements.txt`: dependency list for the copied preprocessing tools.
- `scripts/classify_scenario_from_trajectory.py`: trajectory classifier required by `classify_and_split.py`.
- `scripts/config/signal_config.yaml`: field mapping used by `classify_and_split.py`.
- `scripts/config/threshold_config.yaml`: scenario threshold config used by `classify_and_split.py`.
- `references/README_使用说明.md`: copied human-facing usage details and field tables.

Read `references/pipeline.md` before running or modifying the pipeline. Read `references/data-contract.md` before changing field mappings, units, segmentation rules, or output columns. Read `references/README_使用说明.md` when detailed script options or field tables are needed.

## Working Rules

First identify the input stage:

- `.record` or record directory: start from extraction.
- Raw extracted CSV: start from CSV conversion.
- Normalized segment CSV: start from classification, splitting, or statistics.

Run commands from `scripts/data_process` unless using absolute paths. This preserves the copied scripts' relative-path assumptions: `classify_and_split.py` expects `scripts/classify_scenario_from_trajectory.py` and `scripts/config/*.yaml` to exist one directory above it.

Preserve data contracts unless the user asks to change them:

- Keep timestamps monotonic.
- Keep units explicit, especially km/h versus m/s and degrees versus radians.
- Keep controller-enable filtering behavior intentional.
- Keep generated trainable segments independent; do not silently merge unrelated runs.

When adding or changing columns, update the mapping and downstream consumers together. Avoid ad hoc column-name fixes in only one script.

## Validation

After preprocessing changes, verify:

- Output files are created in the expected directory.
- Required columns exist.
- Timestamps are monotonic and start conventions are consistent.
- Effective segments are non-empty.
- Controller-disabled or takeover data is not accidentally included when the flow expects enabled-control data.
- Statistics can be generated from the processed output.

If Apollo Cyber dependencies or record readers are unavailable, do not install them automatically. Report the missing dependency and validate with existing CSV samples if possible.
