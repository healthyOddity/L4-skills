from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import matplotlib
from matplotlib.collections import LineCollection
import numpy as np
import pandas as pd
import yaml

matplotlib.use("Agg")
from matplotlib import pyplot as plt


@dataclass
class ScenarioSegment:
    scenario_id: str
    scenario_type: str
    frame: pd.DataFrame


def _load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def _round(value: float, digits: int = 4) -> float:
    return round(float(value), digits)


def _rms(values: np.ndarray) -> float:
    if values.size == 0:
        return 0.0
    return float(np.sqrt(np.mean(np.square(values))))


def _peak_abs(values: np.ndarray) -> float:
    if values.size == 0:
        return 0.0
    return float(np.max(np.abs(values)))


def _zero_cross_count(values: np.ndarray, deadband: float = 0.01) -> int:
    if values.size < 2:
        return 0
    count = 0
    previous = 0
    for value in values:
        if abs(value) <= deadband:
            continue
        current = 1 if value > 0 else -1
        if previous and current != previous:
            count += 1
        previous = current
    return count


def _median_dt(frame: pd.DataFrame) -> float:
    if len(frame) < 2:
        return 0.1
    dt = frame["timestamp"].diff().dropna()
    dt = dt[dt > 0]
    if dt.empty:
        return 0.1
    return float(dt.median())


def _overshoot_ratio_lat(errors: np.ndarray) -> float:
    if errors.size < 3:
        return 0.0
    filtered = errors[np.abs(errors) >= 0.03]
    if filtered.size == 0:
        return 0.0
    first_peak = filtered[0]
    reverse = filtered[filtered * first_peak < 0]
    if abs(first_peak) < 1e-6 or reverse.size == 0:
        return 0.0
    return float(np.max(np.abs(reverse)) / abs(first_peak))


def _settling_time_lat(frame: pd.DataFrame) -> float:
    errors = frame["lateral_error"].to_numpy(dtype=float)
    if errors.size < 3:
        return 0.0
    peak = _peak_abs(errors)
    if peak < 0.05:
        return 0.0
    threshold = max(0.03, 0.1 * peak)
    peak_index = int(np.argmax(np.abs(errors)))
    times = frame["timestamp"].to_numpy(dtype=float)
    for idx in range(peak_index, len(errors)):
        if np.all(np.abs(errors[idx:]) <= threshold):
            return float(times[idx] - times[peak_index])
    return float(times[-1] - times[peak_index])


def _curve_entry_phase_lag(frame: pd.DataFrame, curve_threshold: float) -> float:
    t0 = frame.loc[frame["ref_kappa"].abs() >= curve_threshold, "timestamp"]
    t1 = frame.loc[frame["lateral_error"].abs() >= 0.05, "timestamp"]
    ff_shift = (frame["steer_ff"] - frame["steer_ff"].iloc[0]).abs()
    t2 = frame.loc[ff_shift >= 0.03, "timestamp"]
    if t0.empty or t1.empty or t2.empty:
        return 0.0
    return float((t2.iloc[0] - t0.iloc[0]) + 0.5 * (t1.iloc[0] - t0.iloc[0]))


def _response_delay_lon(frame: pd.DataFrame) -> float:
    if len(frame) < 3:
        return 0.0
    ref_candidates = frame.loc[frame["ref_v"].diff().abs() >= 0.05, "timestamp"]
    acc_candidates = frame.loc[(frame["acc_out"] - frame["acc_out"].iloc[0]).abs() >= 0.15, "timestamp"]
    if ref_candidates.empty or acc_candidates.empty:
        return 0.0
    return float(max(0.0, acc_candidates.iloc[0] - ref_candidates.iloc[0]))


def _jerk_rms(frame: pd.DataFrame) -> float:
    if len(frame) < 2:
        return 0.0
    dt = frame["timestamp"].diff().replace(0.0, np.nan)
    jerk = (frame["ego_a"].diff() / dt).replace([np.inf, -np.inf], np.nan).dropna()
    return _rms(jerk.to_numpy(dtype=float))


def _steady_bias(values: pd.Series) -> float:
    if values.empty:
        return 0.0
    window = max(1, int(math.ceil(len(values) * 0.2)))
    return float(values.iloc[-window:].mean())


def _acc_switch_count(values: np.ndarray, deadband: float = 0.08) -> int:
    if values.size < 2:
        return 0
    count = 0
    previous = 0
    for value in values:
        if abs(value) <= deadband:
            continue
        current = 1 if value > 0 else -1
        if previous and current != previous:
            count += 1
        previous = current
    return count


def _coerce_scalar(value: Any) -> Any:
    if isinstance(value, (np.floating, float)):
        return float(value)
    if isinstance(value, (np.integer, int)):
        return int(value)
    if isinstance(value, dict):
        return {key: _coerce_scalar(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_coerce_scalar(item) for item in value]
    return value


def _speed_error_series(segment: pd.DataFrame) -> pd.Series:
    speed_error = segment["preview_speed_error"].copy()
    speed_error.loc[speed_error.abs() <= 1e-6] = segment["ego_v"] - segment["ref_v"]
    return speed_error


def _jerk_series(segment: pd.DataFrame) -> pd.Series:
    dt = segment["timestamp"].diff().replace(0.0, np.nan)
    jerk = (segment["ego_a"].diff() / dt).replace([np.inf, -np.inf], np.nan).fillna(0.0)
    return jerk


def load_run(csv_path: Path, signal_map_path: Path) -> pd.DataFrame:
    signal_map = _load_yaml(signal_map_path)
    raw = pd.read_csv(csv_path)
    frame = pd.DataFrame()
    for target, source in signal_map.items():
        if source in raw.columns:
            frame[target] = pd.to_numeric(raw[source], errors="coerce").fillna(0.0)
        else:
            frame[target] = 0.0
    return frame.sort_values("timestamp").reset_index(drop=True)


def classify_row(row: pd.Series, thresholds: dict[str, Any]) -> str:
    if row["event_lane_change"] >= 0.5:
        return "lane_change"
    if row["event_follow_start"] >= 0.5 or row["event_stop_start"] >= 0.5:
        return "follow_stop_go"
    if row["event_curve_enter"] >= 0.5 or abs(row["ref_kappa"]) >= thresholds["scenario"]["curve_kappa_threshold"]:
        return "constant_curve"
    if abs(row["lateral_error"]) < 0.15 and abs(row["ref_kappa"]) < thresholds["scenario"]["curve_kappa_threshold"]:
        return "straight_hold"
    return "unknown"


def segment_scenarios(frame: pd.DataFrame, thresholds: dict[str, Any]) -> list[ScenarioSegment]:
    if frame.empty:
        return []
    labels = frame.apply(classify_row, axis=1, thresholds=thresholds)
    counters: dict[str, int] = {}
    segments: list[ScenarioSegment] = []
    start = 0
    current = labels.iloc[0]

    def add_segment(start_idx: int, end_idx: int, scenario_type: str) -> None:
        if scenario_type == "unknown":
            return
        piece = frame.iloc[start_idx : end_idx + 1].reset_index(drop=True)
        duration = float(piece["timestamp"].iloc[-1] - piece["timestamp"].iloc[0])
        if duration < thresholds["scenario"]["min_duration"]:
            return
        counters[scenario_type] = counters.get(scenario_type, 0) + 1
        segments.append(ScenarioSegment(f"{scenario_type}_{counters[scenario_type]:02d}", scenario_type, piece))

    for idx in range(1, len(frame)):
        label = labels.iloc[idx]
        if label != current:
            add_segment(start, idx - 1, current)
            start = idx
            current = label
    add_segment(start, len(frame) - 1, current)
    return segments


def lateral_metrics(segment: pd.DataFrame, thresholds: dict[str, Any]) -> dict[str, Any]:
    errors = segment["lateral_error"].to_numpy(dtype=float)
    heading_error = segment["heading_error"].to_numpy(dtype=float)
    yaw_rate = segment["yaw_rate"].to_numpy(dtype=float)
    steer_out = segment["steer_out"].to_numpy(dtype=float)
    steer_fb = segment["steer_fb"].to_numpy(dtype=float)
    steer_ff = segment["steer_ff"].to_numpy(dtype=float)
    dt = _median_dt(segment)
    steer_rate = np.diff(steer_out) / dt if len(steer_out) > 1 else np.array([0.0])
    ff_rms = _rms(steer_ff)
    zero_cross = _zero_cross_count(errors)
    return {
        "ey_peak": _round(_peak_abs(errors)),
        "ey_rms": _round(_rms(errors)),
        "epsi_peak": _round(_peak_abs(heading_error)),
        "yawrate_peak": _round(_peak_abs(yaw_rate)),
        "steer_rate_peak": _round(_peak_abs(steer_rate)),
        "settling_time_lat": _round(_settling_time_lat(segment)),
        "overshoot_ratio_lat": _round(_overshoot_ratio_lat(errors)),
        "zero_cross_count_ey": zero_cross,
        "yawrate_oscillation_index": _round(0.08 * zero_cross + 0.75 * _rms(yaw_rate)),
        "curve_entry_phase_lag": _round(_curve_entry_phase_lag(segment, thresholds["scenario"]["curve_kappa_threshold"])),
        "fb_ff_ratio": _round(_rms(steer_fb) / max(ff_rms, 1e-3)),
        "ff_deficiency_index": _round(max(0.0, _rms(steer_fb) - ff_rms)),
    }


def longitudinal_metrics(segment: pd.DataFrame) -> dict[str, Any]:
    station_error = segment["station_error"]
    speed_error = _speed_error_series(segment)
    acc_out = segment["acc_out"]
    station_error_np = station_error.to_numpy(dtype=float)
    speed_error_np = speed_error.to_numpy(dtype=float)
    acc_out_np = acc_out.to_numpy(dtype=float)
    return {
        "station_err_peak": _round(_peak_abs(station_error_np)),
        "station_err_rms": _round(_rms(station_error_np)),
        "speed_err_peak": _round(_peak_abs(speed_error_np)),
        "speed_err_rms": _round(_rms(speed_error_np)),
        "acc_rms": _round(_rms(acc_out_np)),
        "jerk_rms": _round(_jerk_rms(segment)),
        "response_delay_lon": _round(_response_delay_lon(segment)),
        "overshoot_ratio_stop": 0.0,
        "stop_pos_error": _round(float(station_error.iloc[-1])),
        "acc_switch_count": _acc_switch_count(acc_out_np),
        "steady_bias_station": _round(_steady_bias(station_error)),
        "steady_bias_speed": _round(_steady_bias(speed_error)),
        "low_freq_oscillation_index": _round(0.5 * _rms(station_error_np)),
        "creep_oscillation_index": _round(0.7 * _rms(acc_out_np)),
    }


def plot_scenario_figures(segment: pd.DataFrame, scenario_id: str, scenario_type: str, output_dir: Path) -> list[str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    figure_paths: list[str] = []
    time_axis = segment["timestamp"].to_numpy(dtype=float) - float(segment["timestamp"].iloc[0])
    is_lateral = scenario_type in {"lane_change", "constant_curve", "straight_hold", "curve_follow"}
    is_longitudinal = scenario_type in {"follow_stop_go", "speed_ramp", "follow_cruise", "curve_follow"}
    has_trajectory = all(column in segment.columns for column in ("x", "y", "ref_x", "ref_y"))

    if is_lateral:
        fig, axes = plt.subplots(4, 1, figsize=(10, 12), sharex=True)
        axes[0].plot(time_axis, segment["lateral_error"], label="e_y", color="red")
        axes[0].plot(time_axis, segment["heading_error"], label="e_psi", color="blue")
        axes[0].plot(time_axis, segment["yaw_rate"], label="yaw_rate", color="black")
        axes[0].set_ylabel("Tracking")
        axes[0].legend(loc="upper right")
        axes[0].grid(True, alpha=0.25)

        axes[1].plot(time_axis, segment["steer_fb"], label="steer_fb", color="red")
        axes[1].plot(time_axis, segment["steer_ff"], label="steer_ff", color="blue")
        axes[1].plot(time_axis, segment["steer_out"], label="steer_out", color="black")
        axes[1].set_ylabel("Steer")
        axes[1].legend(loc="upper right")
        axes[1].grid(True, alpha=0.25)

        axes[2].plot(time_axis, segment["ref_kappa"], label="ref_kappa", color="red")
        axes[2].plot(time_axis, segment["curvature_far"], label="curvature_far", color="blue")
        axes[2].set_ylabel("Curvature")
        axes[2].legend(loc="upper right")
        axes[2].grid(True, alpha=0.25)

        axes[3].plot(time_axis, segment["lateral_error"].abs(), label="|e_y|", color="red")
        axes[3].plot(time_axis, segment["heading_error"].abs(), label="|e_psi|", color="blue")
        axes[3].set_ylabel("Envelope")
        axes[3].set_xlabel("Time [s]")
        axes[3].legend(loc="upper right")
        axes[3].grid(True, alpha=0.25)
        fig.suptitle(f"{scenario_id} lateral view", fontsize=14)
        fig.tight_layout()
        path = output_dir / f"{scenario_id}_lat.png"
        fig.savefig(path, dpi=140, bbox_inches="tight")
        plt.close(fig)
        figure_paths.append(str(path))

    if is_longitudinal:
        speed_error = _speed_error_series(segment)
        jerk = _jerk_series(segment)
        fig, axes = plt.subplots(4, 1, figsize=(10, 12), sharex=True)
        axes[0].plot(time_axis, segment["station_error"], label="station_error", color="red")
        axes[0].plot(time_axis, speed_error, label="speed_error", color="blue")
        axes[0].set_ylabel("Error")
        axes[0].legend(loc="upper right")
        axes[0].grid(True, alpha=0.25)

        axes[1].plot(time_axis, segment["speed_offset"], label="speed_offset", color="red")
        axes[1].plot(time_axis, segment["acc_closeloop"], label="acc_closeloop", color="blue")
        axes[1].plot(time_axis, segment["acc_out"], label="acc_out", color="black")
        axes[1].set_ylabel("Cmd")
        axes[1].legend(loc="upper right")
        axes[1].grid(True, alpha=0.25)

        axes[2].plot(time_axis, segment["ego_v"], label="ego_v", color="red")
        axes[2].plot(time_axis, segment["ref_v"], label="ref_v", color="blue")
        axes[2].set_ylabel("Speed")
        axes[2].legend(loc="upper right")
        axes[2].grid(True, alpha=0.25)

        axes[3].plot(time_axis, segment["ego_a"], label="ego_a", color="red")
        axes[3].plot(time_axis, segment["ref_a"], label="ref_a", color="blue")
        axes[3].plot(time_axis, jerk, label="jerk", color="black")
        axes[3].set_ylabel("Accel/Jerk")
        axes[3].set_xlabel("Time [s]")
        axes[3].legend(loc="upper right")
        axes[3].grid(True, alpha=0.25)
        fig.suptitle(f"{scenario_id} longitudinal view", fontsize=14)
        fig.tight_layout()
        path = output_dir / f"{scenario_id}_lon.png"
        fig.savefig(path, dpi=140, bbox_inches="tight")
        plt.close(fig)
        figure_paths.append(str(path))

    if has_trajectory:
        fig, ax = plt.subplots(figsize=(8.5, 6.5))
        ref_x = segment["ref_x"].to_numpy(dtype=float)
        ref_y = segment["ref_y"].to_numpy(dtype=float)
        act_x = segment["x"].to_numpy(dtype=float)
        act_y = segment["y"].to_numpy(dtype=float)
        ax.plot(ref_x, ref_y, label="reference", color="black", linewidth=2.0)

        if len(ref_x) > 4:
            arrow_idx = np.linspace(0, len(ref_x) - 2, num=min(5, len(ref_x) - 1), dtype=int)
            dx = ref_x[arrow_idx + 1] - ref_x[arrow_idx]
            dy = ref_y[arrow_idx + 1] - ref_y[arrow_idx]
            ax.quiver(
                ref_x[arrow_idx],
                ref_y[arrow_idx],
                dx,
                dy,
                angles="xy",
                scale_units="xy",
                scale=1.0,
                width=0.0025,
                color="green",
                alpha=0.9,
                label="ref direction",
            )

        actual_points = np.column_stack([act_x, act_y]).reshape(-1, 1, 2)
        actual_segments = np.concatenate([actual_points[:-1], actual_points[1:]], axis=1)
        actual_norm = plt.Normalize(time_axis.min(), time_axis.max() if time_axis.max() > time_axis.min() else time_axis.min() + 1.0)
        line_collection = LineCollection(actual_segments, cmap="viridis", norm=actual_norm, linewidth=2.2)
        line_collection.set_array(time_axis[:-1])
        ax.add_collection(line_collection)
        colorbar = fig.colorbar(line_collection, ax=ax, pad=0.02)
        colorbar.set_label("Time [s]")

        ax.scatter(ref_x[0], ref_y[0], color="red", s=36, marker="o", label="ref start")
        ax.scatter(ref_x[-1], ref_y[-1], color="red", s=36, marker="s", label="ref end")
        ax.scatter(act_x[0], act_y[0], color="blue", s=40, marker="x", label="actual start")
        ax.scatter(act_x[-1], act_y[-1], color="blue", s=40, marker="D", label="actual end")

        if "lateral_error" in segment.columns and not segment["lateral_error"].empty:
            peak_index = int(segment["lateral_error"].abs().idxmax())
            actual_idx = peak_index - int(segment.index.min())
            if 0 <= actual_idx < len(act_x):
                ax.scatter(
                    act_x[actual_idx],
                    act_y[actual_idx],
                    color="orange",
                    s=64,
                    marker="*",
                    edgecolors="black",
                    linewidths=0.8,
                    label="max |e_y|",
                    zorder=5,
                )
                ax.annotate(
                    f"max |e_y|={segment['lateral_error'].abs().iloc[actual_idx]:.3f}",
                    xy=(act_x[actual_idx], act_y[actual_idx]),
                    xytext=(10, 10),
                    textcoords="offset points",
                    fontsize=9,
                    bbox={"boxstyle": "round,pad=0.2", "fc": "white", "ec": "gray", "alpha": 0.9},
                )
        ax.set_title(f"{scenario_id} trajectory comparison")
        ax.set_xlabel("X [m]")
        ax.set_ylabel("Y [m]")
        ax.axis("equal")
        ax.grid(True, alpha=0.25)
        ax.legend(loc="best")
        fig.tight_layout()
        path = output_dir / f"{scenario_id}_trajectory.png"
        fig.savefig(path, dpi=140, bbox_inches="tight")
        plt.close(fig)
        figure_paths.append(str(path))

    return figure_paths


def plot_summary_figure(scenario_reports: list[dict[str, Any]], current_parameter: dict[str, float], next_calibration: dict[str, float], fused_recommendation: dict[str, float], output_dir: Path) -> str:
    output_dir.mkdir(parents=True, exist_ok=True)
    scenario_labels = [report["scenario_id"] for report in scenario_reports]
    lat_values = [report["metrics"]["ey_rms"] for report in scenario_reports]
    lon_values = [report["metrics"]["station_err_rms"] for report in scenario_reports]
    params = list(current_parameter.keys())
    current_values = [current_parameter[name] for name in params]
    next_values = [next_calibration[name] for name in params]
    delta_values = [fused_recommendation[name] for name in params]
    x = np.arange(len(scenario_labels))
    px = np.arange(len(params))

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    axes[0, 0].bar(x, lat_values, color="#d1495b")
    axes[0, 0].set_title("Scenario lateral RMS")
    axes[0, 0].set_xticks(x, scenario_labels, rotation=20, ha="right")
    axes[0, 0].grid(True, axis="y", alpha=0.25)

    axes[0, 1].bar(x, lon_values, color="#1d3557")
    axes[0, 1].set_title("Scenario station RMS")
    axes[0, 1].set_xticks(x, scenario_labels, rotation=20, ha="right")
    axes[0, 1].grid(True, axis="y", alpha=0.25)

    width = 0.38
    axes[1, 0].bar(px - width / 2, current_values, width=width, label="current", color="#6a994e")
    axes[1, 0].bar(px + width / 2, next_values, width=width, label="next", color="#3a86ff")
    axes[1, 0].set_title("Calibration before/after")
    axes[1, 0].set_xticks(px, params, rotation=25, ha="right")
    axes[1, 0].legend(loc="upper right")
    axes[1, 0].grid(True, axis="y", alpha=0.25)

    colors = ["#2a9d8f" if value >= 0 else "#e76f51" for value in delta_values]
    axes[1, 1].bar(px, delta_values, color=colors)
    axes[1, 1].axhline(0.0, color="black", linewidth=0.8)
    axes[1, 1].set_title("Recommendation delta")
    axes[1, 1].set_xticks(px, params, rotation=25, ha="right")
    axes[1, 1].grid(True, axis="y", alpha=0.25)

    fig.suptitle("Run summary", fontsize=15)
    fig.tight_layout()
    path = output_dir / "run_summary.png"
    fig.savefig(path, dpi=140, bbox_inches="tight")
    plt.close(fig)
    return str(path)


def diagnose_lateral(scenario_type: str, metrics: dict[str, Any], thresholds: dict[str, Any], steps: dict[str, Any]) -> tuple[list[str], list[str], dict[str, float]]:
    diagnosis: list[str] = []
    notes: list[str] = []
    recommendation = {"k_lat_resp": 0.0, "k_lat_damp": 0.0, "k_lat_ff": 0.0}
    if scenario_type in {"lane_change", "straight_hold"}:
        if metrics["ey_peak"] >= 0.18 and metrics["overshoot_ratio_lat"] < 0.15 and metrics["yawrate_oscillation_index"] < 0.30:
            diagnosis.append("lateral_response_soft")
            notes.append("Large lateral peak with low oscillation indicates soft lateral response.")
            recommendation["k_lat_resp"] += steps["k_lat_resp"]
        if metrics["overshoot_ratio_lat"] >= thresholds["lateral"]["overshoot_high"] and metrics["zero_cross_count_ey"] >= 2 and metrics["yawrate_oscillation_index"] >= thresholds["lateral"]["yaw_osc_high"]:
            diagnosis.append("lateral_damping_insufficient")
            notes.append("Clear rebound after lane change indicates insufficient lateral damping.")
            recommendation["k_lat_damp"] += steps["k_lat_damp"]
    if scenario_type in {"constant_curve", "curve_follow"}:
        if metrics["curve_entry_phase_lag"] >= thresholds["lateral"]["phase_lag_high"] and metrics["fb_ff_ratio"] >= 1.5:
            diagnosis.append("feedforward_insufficient")
            notes.append("Feedforward builds too late at curve entry and feedback dominates.")
            recommendation["k_lat_ff"] += steps["k_lat_ff"]
        if metrics["curve_entry_phase_lag"] < -0.05 and metrics["fb_ff_ratio"] <= 0.7:
            diagnosis.append("feedforward_aggressive")
            notes.append("Feedforward builds too early and too strongly; reduce it slightly.")
            recommendation["k_lat_ff"] -= steps["k_lat_ff"]
    return diagnosis, notes, recommendation


def diagnose_longitudinal(scenario_type: str, metrics: dict[str, Any], thresholds: dict[str, Any], steps: dict[str, Any]) -> tuple[list[str], list[str], dict[str, float]]:
    diagnosis: list[str] = []
    notes: list[str] = []
    recommendation = {"k_lon_station": 0.0, "k_lon_speed": 0.0, "r_station_i": 0.0, "r_speed_i": 0.0}
    if metrics["response_delay_lon"] >= thresholds["longitudinal"]["response_delay_high"] and metrics["speed_err_rms"] >= 0.35 and metrics["acc_rms"] < 0.5:
        diagnosis.append("speed_loop_slow")
        notes.append("Longitudinal response builds too slowly; speed loop bandwidth is low.")
        recommendation["k_lon_speed"] += steps["k_lon_speed"]
    if metrics["acc_switch_count"] >= 4 and metrics["jerk_rms"] >= thresholds["longitudinal"]["jerk_rms_high"] and abs(metrics["steady_bias_station"]) < 0.3:
        diagnosis.append("speed_loop_aggressive")
        notes.append("Acceleration sign switches frequently and jerk is high; speed loop is too aggressive.")
        recommendation["k_lon_speed"] -= steps["k_lon_speed"]
        recommendation["r_speed_i"] -= steps["r_speed_i"]
    if scenario_type in {"follow_stop_go", "speed_ramp"} and metrics["stop_pos_error"] >= thresholds["longitudinal"]["stop_over_threshold"]:
        diagnosis.append("stop_overshoot")
        notes.append("Stop position overshoots the target; station loop is too strong.")
        recommendation["k_lon_station"] -= steps["k_lon_station"]
        if metrics["acc_switch_count"] >= 3:
            diagnosis.append("low_speed_integral_too_strong")
            notes.append("Low-speed tail still oscillates; reduce station integral slightly.")
            recommendation["r_station_i"] -= steps["r_station_i"]
    if scenario_type in {"follow_stop_go", "speed_ramp"} and metrics["stop_pos_error"] <= thresholds["longitudinal"]["stop_soft_threshold"]:
        diagnosis.append("stop_soft")
        notes.append("Vehicle stops too softly; increase station loop slightly.")
        recommendation["k_lon_station"] += steps["k_lon_station"]
    if (abs(metrics["steady_bias_station"]) >= thresholds["longitudinal"]["speed_bias_threshold"] or abs(metrics["steady_bias_speed"]) >= thresholds["longitudinal"]["speed_bias_threshold"]) and (metrics["jerk_rms"] < thresholds["longitudinal"]["jerk_rms_high"] or metrics["acc_switch_count"] < 2):
        diagnosis.append("integral_insufficient")
        notes.append("Steady-state bias remains; increase speed integral with a small step.")
        recommendation["r_speed_i"] += steps["r_speed_i_small"]
    return diagnosis, notes, recommendation


def merge_recommendations(scenario_reports: list[dict[str, Any]], current_parameter: dict[str, float]) -> tuple[dict[str, float], dict[str, float]]:
    priority_map = {"follow_stop_go": 4, "lane_change": 3, "constant_curve": 3, "curve_follow": 3}
    votes: dict[str, list[tuple[float, int]]] = {key: [] for key in current_parameter}
    for report in scenario_reports:
        priority = priority_map.get(report["scenario_type"], 1)
        for parameter, delta in report["recommendation"].items():
            if abs(delta) > 1e-9:
                votes[parameter].append((float(delta), priority))
    fused: dict[str, float] = {}
    next_calibration: dict[str, float] = {}
    for parameter, current in current_parameter.items():
        positive_score = sum(priority for delta, priority in votes[parameter] if delta > 0)
        negative_score = sum(priority for delta, priority in votes[parameter] if delta < 0)
        positive_delta = sum(delta for delta, _ in votes[parameter] if delta > 0)
        negative_delta = sum(delta for delta, _ in votes[parameter] if delta < 0)
        merged = positive_delta if positive_score > negative_score else negative_delta if negative_score > positive_score else positive_delta + negative_delta
        fused[parameter] = _round(merged)
        next_calibration[parameter] = _round(float(current) + merged)
    return fused, next_calibration


def analyze_run(input_csv: str | Path, output_dir: str | Path, signal_config: str | Path = "config/signal_config.yaml", threshold_config: str | Path = "config/threshold_config.yaml", tuning_step_config: str | Path = "config/tuning_step_config.yaml", current_parameter_config: str | Path = "config/current_parameter.yaml") -> dict[str, Any]:
    input_path = Path(input_csv)
    output_path = Path(output_dir)
    thresholds = _load_yaml(Path(threshold_config))
    steps = _load_yaml(Path(tuning_step_config))
    current_parameter = _load_yaml(Path(current_parameter_config))
    frame = load_run(input_path, Path(signal_config))
    effective = frame[(frame["controller_enable"] >= 0.5) & (frame["event_takeover"] < 0.5)].reset_index(drop=True)
    segments = segment_scenarios(effective, thresholds)
    scenario_reports: list[dict[str, Any]] = []
    figures_dir = output_path / "figures"
    for segment in segments:
        lat = lateral_metrics(segment.frame, thresholds)
        lon = longitudinal_metrics(segment.frame)
        lat_diagnosis, lat_notes, lat_recommendation = diagnose_lateral(segment.scenario_type, lat, thresholds, steps)
        lon_diagnosis, lon_notes, lon_recommendation = diagnose_longitudinal(segment.scenario_type, lon, thresholds, steps)
        recommendation = {parameter: _round(lat_recommendation.get(parameter, 0.0) + lon_recommendation.get(parameter, 0.0)) for parameter in current_parameter}
        diagnosis = list(dict.fromkeys(lat_diagnosis + lon_diagnosis))
        figure_paths = plot_scenario_figures(segment.frame, segment.scenario_id, segment.scenario_type, figures_dir)
        report = {
            "scenario_id": segment.scenario_id,
            "scenario_type": segment.scenario_type,
            "time_range": {"start": _round(segment.frame["timestamp"].iloc[0], 3), "end": _round(segment.frame["timestamp"].iloc[-1], 3)},
            "quality": "warning" if len(diagnosis) >= 2 else ("attention" if diagnosis else "ok"),
            "metrics": {**lat, **lon},
            "diagnosis": diagnosis,
            "recommendation": recommendation,
            "notes": lat_notes + lon_notes,
            "figures": figure_paths,
        }
        scenario_reports.append(_coerce_scalar(report))
    fused_recommendation, next_calibration = merge_recommendations(scenario_reports, current_parameter)
    summary_figure = plot_summary_figure(scenario_reports, current_parameter, next_calibration, fused_recommendation, figures_dir)
    lateral_issues = [item for report in scenario_reports for item in report["diagnosis"] if item.startswith("lateral_") or item.startswith("feedforward_")]
    longitudinal_issues = [item for report in scenario_reports for item in report["diagnosis"] if item.startswith("speed_") or item.startswith("stop_") or item.startswith("integral_") or item.startswith("low_speed_")]
    summary = {
        "run_id": input_path.stem,
        "input_csv": str(input_path.resolve()),
        "scenario_count": len(scenario_reports),
        "scenario_reports": scenario_reports,
        "summary_figure": summary_figure,
        "lateral_summary": {"status": "improve_needed" if lateral_issues else "acceptable", "key_issue": lateral_issues[0] if lateral_issues else "none"},
        "longitudinal_summary": {"status": "improve_needed" if longitudinal_issues else "acceptable", "key_issue": longitudinal_issues[0] if longitudinal_issues else "none"},
        "fused_recommendation": fused_recommendation,
        "next_calibration": next_calibration,
    }
    output_path.mkdir(parents=True, exist_ok=True)
    scenario_output = output_path / "scenario_reports"
    scenario_output.mkdir(parents=True, exist_ok=True)
    for report in scenario_reports:
        with (scenario_output / f"{report['scenario_id']}.yaml").open("w", encoding="utf-8") as handle:
            yaml.safe_dump(_coerce_scalar(report), handle, allow_unicode=True, sort_keys=False)
    with (output_path / "run_summary.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(_coerce_scalar(summary), handle, allow_unicode=True, sort_keys=False)
    with (output_path / "tuning_recommendation.json").open("w", encoding="utf-8") as handle:
        json.dump(_coerce_scalar(summary), handle, ensure_ascii=False, indent=2)
    with (output_path / "next_calibration.yaml").open("w", encoding="utf-8") as handle:
        yaml.safe_dump(_coerce_scalar(next_calibration), handle, allow_unicode=True, sort_keys=False)
    overview = [
        "# 现场整定分析结果",
        "",
        f"* 输入文件: {input_path.resolve()}",
        f"* 识别场景数: {len(scenario_reports)}",
        f"* 横向结论: {summary['lateral_summary']['key_issue']}",
        f"* 纵向结论: {summary['longitudinal_summary']['key_issue']}",
        f"* 汇总图: {Path(summary_figure).name}",
        "",
        "## 融合建议",
        "",
    ]
    nonzero = {key: value for key, value in fused_recommendation.items() if abs(value) > 1e-9}
    if nonzero:
        for parameter, delta in nonzero.items():
            overview.append(f"* {parameter}: {delta:+.2f} -> {next_calibration[parameter]:.2f}")
    else:
        overview.append("* 无需调参")
    (output_path / "result_overview.md").write_text("\n".join(overview), encoding="utf-8")
    return _coerce_scalar(summary)
