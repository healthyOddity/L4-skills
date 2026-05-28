---
name: onsite-tuning
description: Use when working with the bundled roboVAN_tuneOnSite onsite tuning workflow for record preprocessing, interpolated CSV generation, scenario classification, run-log diagnosis, metric calculation, rule-based calibration recommendations, next_calibration.yaml generation, result visualization, or deployment-oriented tuning review.
---

# Onsite Tuning

## Scope

Use the bundled scripts in this skill for the complete onsite tuning workflow. The executable package lives under `scripts/roboVAN_tuneOnSite`.

This skill covers the full chain:

1. Preprocess record data into `*_interpolated.csv`.
2. Classify and split scenarios.
3. Analyze run logs with `analyze_run.py`.
4. Generate reports, figures, tuning recommendations, and `next_calibration.yaml`.

Do not install packages, deploy calibration values, or treat `next_calibration.yaml` as vehicle-ready without explicit user approval and validation.

## Key Files

- `scripts/roboVAN_tuneOnSite/data_process/pipeline.py`: full preprocessing pipeline for record data.
- `scripts/roboVAN_tuneOnSite/data_process/extract_topic_truck_trq.py`: record topic extraction and interpolated CSV generation.
- `scripts/roboVAN_tuneOnSite/data_process/classify_and_split.py`: scenario and speed-bin splitting for interpolated CSVs.
- `scripts/roboVAN_tuneOnSite/analyze_run.py`: command-line entry for onsite tuning analysis.
- `scripts/roboVAN_tuneOnSite/tuning_pipeline.py`: main analysis, metric, diagnosis, fusion, and output pipeline.
- `scripts/roboVAN_tuneOnSite/run_demo.py`: sample-data generation plus demo analysis.
- `scripts/roboVAN_tuneOnSite/generate_sample_data.py`: synthetic sample data generator.
- `scripts/roboVAN_tuneOnSite/classify_scenario_from_trajectory.py`: trajectory-based scenario classification helper.
- `scripts/roboVAN_tuneOnSite/config/*.yaml`: signal mapping, thresholds, tuning steps, and current calibration.
- `references/`: copied design notes, usage docs, data-process README, explain docs, and improve docs.

Read `references/analysis-workflow.md` before running analysis. Read `references/output-contract.md` before changing output structure or config semantics. Read `references/data_process/README_使用说明.md` when detailed preprocessing options or field tables are needed.

## Working Rules

Run commands from `scripts/roboVAN_tuneOnSite` unless using absolute paths. This preserves the scripts' relative config defaults such as `config/signal_config.yaml`.

First identify the input stage:

- Raw `.record` or record directory: start with `data_process/pipeline.py`.
- `*_interpolated.csv`: start with scenario splitting or direct analysis, depending on user intent.
- Normalized run CSV: start with `analyze_run.py`.
- Existing analysis output: inspect `run_summary.yaml`, scenario reports, figures, and `next_calibration.yaml`.

Treat onsite tuning recommendations as conservative engineering suggestions. Every recommendation should trace back to a scenario, metric, threshold, and current parameter value.

Do not silently change thresholds or tuning steps to make one sample look better. If thresholds are questionable, report the observed metric distribution and propose a scoped change.

## Validation

For skill/package changes, validate statically:

- Confirm preprocessing, scenario classification, analysis, and config files exist in `scripts/roboVAN_tuneOnSite`.
- Confirm output, temporary, cache, old-process, and git directories were not copied.
- Parse copied Python files with `ast.parse` rather than importing modules.
- Confirm references contain Markdown only.

For pipeline or logic changes, run only the smallest command that the user approved. If dependencies are missing, report them instead of installing automatically.
