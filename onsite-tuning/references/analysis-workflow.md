# Onsite Tuning Analysis Workflow

Run from the skill's `scripts/roboVAN_tuneOnSite` directory unless paths are absolute.

## Preprocess Records

For raw record data, first generate interpolated CSVs and training-ready segments:

```powershell
python data_process/pipeline.py <record_dir> --output-root <output_root>
```

The preprocessing pipeline creates directories such as `0_interpolated/`, `1_scenes/`, and `2_train/` under the selected output root.

## Analyze A CSV

Analyze a run CSV directly:

```powershell
python analyze_run.py --input <input_csv> --output analysis_output/<run_name>
```

With explicit configs:

```powershell
python analyze_run.py `
  --input <input_csv> `
  --output analysis_output/<run_name> `
  --signal-config config/signal_config.yaml `
  --threshold-config config/threshold_config.yaml `
  --tuning-step-config config/tuning_step_config.yaml `
  --current-parameter-config config/current_parameter.yaml
```

## Demo

For a synthetic sanity check, run:

```powershell
python run_demo.py
```

This generates sample data and analysis output at runtime. These outputs are intentionally not packaged as static skill resources.

## Review Order

1. Confirm preprocessing produced expected `*_interpolated.csv` files when starting from records.
2. Confirm signal mapping matched the input CSV.
3. Confirm valid data crop did not remove the needed scenario.
4. Inspect scenario reports and figures.
5. Inspect metrics that triggered each diagnosis.
6. Compare recommended changes against `config/current_parameter.yaml`.
7. Review `next_calibration.yaml` as a suggestion, not as directly deployable calibration.
