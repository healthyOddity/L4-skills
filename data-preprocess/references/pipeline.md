# Data Preprocess Pipeline

## Standard Sequence

Run from the skill's `scripts/data_process` directory unless paths are absolute. This preserves the bundled scripts' relative imports and config lookup.

1. For record input, extract topics:

```powershell
python extract_topic_truck_trq.py <input_record_or_directory> --output-dir <output_dir>
```

2. Convert extracted CSV into normalized training format:

```powershell
python csvdata_new_truck.py <input_csv> <output_csv>
```

3. For multiple files, use the script's batch mode where appropriate:

```powershell
python csvdata_new_truck.py -m <file1.csv> <file2.csv> -o <output_dir>
```

4. Classify and split scenarios if the task needs scene-specific data:

```powershell
python classify_and_split.py <interpolated_csv_dir> <scenes_output_dir>
```

5. Generate statistics for final sanity checks.

Use `pipeline.py` when the user asks for the full automated preprocessing workflow:

```powershell
python pipeline.py <record_dir> --output-root <output_root>
```

The bundled directory layout must keep:

- `scripts/data_process/*.py`
- `scripts/classify_scenario_from_trajectory.py`
- `scripts/config/signal_config.yaml`
- `scripts/config/threshold_config.yaml`

## Common Failure Points

- Record reader package unavailable.
- Topic name changed upstream.
- Time bases are not aligned.
- Vehicle speed unit is misread.
- Yaw angle wraparound is not handled.
- Controller-enable filtering removes all rows.
- Static or near-static data is treated as dynamic training data.
