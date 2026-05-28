from __future__ import annotations

import argparse
import csv
import math
from pathlib import Path


FIELDNAMES = [
    "timestamp","vehicle_speed","x","y","yaw","yaw_rate","lateral_error","heading_error",
    "steer_fb","steer_ff","steer_out","curvature_far","controller_enable","station_error",
    "preview_speed_error","speed_offset","acc_closeloop","acc_cmd","acc_out","ego_s","ego_v",
    "ego_a","ref_x","ref_y","ref_yaw","ref_kappa","ref_s","ref_v","ref_a","event_control_enable",
    "event_takeover","event_lane_change","event_curve_enter","event_curve_exit","event_follow_start",
    "event_stop_start","event_stop_end",
]


def generate_rows() -> list[dict[str, float]]:
    rows: list[dict[str, float]] = []
    dt = 0.1
    timestamp = 0.0
    x = 0.0
    y = 0.0
    ego_s = 0.0
    lane_width = 3.5
    curve_ref_yaw = 0.0

    for _ in range(10):
        rows.append({field: 0.0 for field in FIELDNAMES})
        rows[-1]["timestamp"] = round(timestamp, 3)
        timestamp += dt

    for i in range(60):
        u = i * dt
        progress = min(max(u / 4.0, 0.0), 1.0)
        ref_offset = lane_width * (0.5 - 0.5 * math.cos(math.pi * progress))
        tracking_error = 0.42 * math.exp(-0.33 * u) * math.sin(2.7 * u)
        actual_offset = ref_offset + tracking_error
        lateral_error = actual_offset - ref_offset
        heading_error = 0.065 * math.exp(-0.24 * u) * math.sin(2.7 * u + 0.2)
        yaw_rate = 0.52 * math.exp(-0.16 * u) * math.sin(2.7 * u + 0.45)
        steer_fb = 0.24 * math.exp(-0.22 * u) * math.sin(2.7 * u + 0.25)
        steer_ff = 0.04 * math.sin(1.2 * u)
        speed = 14.0
        x += speed * dt
        y = actual_offset
        ego_s += speed * dt
        rows.append({
            "timestamp": round(timestamp, 3), "vehicle_speed": speed, "x": round(x, 4), "y": round(y, 4),
            "yaw": round(heading_error, 4), "yaw_rate": round(yaw_rate, 4), "lateral_error": round(lateral_error, 4),
            "heading_error": round(heading_error, 4), "steer_fb": round(steer_fb, 4), "steer_ff": round(steer_ff, 4),
            "steer_out": round(steer_fb + steer_ff, 4), "curvature_far": 0.0, "controller_enable": 1,
            "station_error": 0.02, "preview_speed_error": 0.0, "speed_offset": 0.0, "acc_closeloop": 0.0,
            "acc_cmd": 0.0, "acc_out": round(0.02 * math.sin(1.5 * u), 4), "ego_s": round(ego_s, 4),
            "ego_v": speed, "ego_a": round(0.03 * math.sin(1.5 * u), 4), "ref_x": round(x, 4),
            "ref_y": round(ref_offset, 4),
            "ref_yaw": 0.0, "ref_kappa": 0.0, "ref_s": round(ego_s, 4), "ref_v": speed, "ref_a": 0.0,
            "event_control_enable": 1, "event_takeover": 0, "event_lane_change": 1, "event_curve_enter": 0,
            "event_curve_exit": 0, "event_follow_start": 0, "event_stop_start": 0, "event_stop_end": 0,
        })
        timestamp += dt

    for i in range(60):
        u = i * dt
        ref_kappa = 0.0 if u < 0.5 else 0.01 + 0.04 * ((u - 0.5) / 1.0) if u < 1.5 else 0.05 if u < 4.8 else max(0.0, 0.05 - 0.10 * (u - 4.8))
        lateral_error = 0.015 if u < 0.7 else 0.015 + 0.14 * ((u - 0.7) / 0.8) if u < 1.5 else 0.155 - 0.03 * math.sin(1.6 * (u - 1.5))
        heading_error = 0.05 + 0.03 * math.sin(1.2 * u)
        yaw_rate = 0.26 + 0.22 * math.sin(1.1 * u)
        steer_ff = 0.0 if u < 0.9 else 0.04 + 0.06 * math.sin(0.8 * (u - 0.9))
        steer_fb = 0.24 + 0.09 * math.sin(1.3 * u)
        speed = 12.0
        curve_ref_yaw += ref_kappa * speed * dt
        x += speed * dt
        ref_curve_y = y + math.tan(curve_ref_yaw) * speed * dt * 0.08
        actual_y = ref_curve_y + lateral_error
        y = actual_y
        ego_s += speed * dt
        rows.append({
            "timestamp": round(timestamp, 3), "vehicle_speed": speed, "x": round(x, 4), "y": round(y, 4),
            "yaw": round(heading_error, 4), "yaw_rate": round(yaw_rate, 4), "lateral_error": round(lateral_error, 4),
            "heading_error": round(heading_error, 4), "steer_fb": round(steer_fb, 4), "steer_ff": round(steer_ff, 4),
            "steer_out": round(steer_fb + steer_ff, 4), "curvature_far": round(ref_kappa, 5), "controller_enable": 1,
            "station_error": 0.04, "preview_speed_error": 0.0, "speed_offset": 0.0, "acc_closeloop": 0.0,
            "acc_cmd": 0.0, "acc_out": round(0.05 * math.sin(0.7 * u), 4), "ego_s": round(ego_s, 4),
            "ego_v": speed, "ego_a": round(0.06 * math.sin(0.7 * u), 4), "ref_x": round(x, 4),
            "ref_y": round(ref_curve_y, 4), "ref_yaw": round(curve_ref_yaw, 4), "ref_kappa": round(ref_kappa, 5), "ref_s": round(ego_s, 4),
            "ref_v": speed, "ref_a": 0.0, "event_control_enable": 1, "event_takeover": 0, "event_lane_change": 0,
            "event_curve_enter": 1 if i == 5 else 0, "event_curve_exit": 1 if i == 55 else 0, "event_follow_start": 0,
            "event_stop_start": 0, "event_stop_end": 0,
        })
        timestamp += dt

    for i in range(60):
        u = i * dt
        ref_v = 8.0 if u < 1.0 else max(0.0, 8.0 - (8.0 / 3.0) * (u - 1.0)) if u < 4.0 else 0.0
        ego_v = 8.0 if u < 1.4 else max(0.0, 8.2 - 2.5 * (u - 1.4) + 0.2 * math.sin(5.0 * (u - 1.4))) if u < 4.1 else max(0.0, 0.5 * math.sin(4.8 * (u - 4.1)))
        acc_out = 0.0 if u < 1.3 else -1.2 + 0.95 * math.sin(5.4 * (u - 1.3))
        ego_a = 0.0 if u < 1.3 else -1.1 + 1.05 * math.sin(5.8 * (u - 1.3))
        station_error = 0.08 + 0.05 * math.sin(4.6 * u) if u < 4.0 else 0.18 + 0.24 * ((u - 4.0) / 1.9) + 0.03 * math.sin(7.0 * (u - 4.0))
        speed = max(0.0, ego_v)
        x += speed * dt
        ego_s += speed * dt
        rows.append({
            "timestamp": round(timestamp, 3), "vehicle_speed": round(speed, 4), "x": round(x, 4), "y": round(y, 4),
            "yaw": 0.0, "yaw_rate": round(0.01 * math.sin(2.0 * u), 4), "lateral_error": 0.01, "heading_error": 0.0,
            "steer_fb": 0.01, "steer_ff": 0.0, "steer_out": 0.01, "curvature_far": 0.0, "controller_enable": 1,
            "station_error": round(station_error, 4), "preview_speed_error": round(ego_v - ref_v, 4),
            "speed_offset": round(0.2 * math.sin(1.1 * u), 4), "acc_closeloop": round(acc_out * 0.6, 4),
            "acc_cmd": round(acc_out, 4), "acc_out": round(acc_out, 4), "ego_s": round(ego_s, 4), "ego_v": round(ego_v, 4),
            "ego_a": round(ego_a, 4), "ref_x": round(x, 4), "ref_y": round(y, 4), "ref_yaw": 0.0, "ref_kappa": 0.0,
            "ref_s": round(ego_s - station_error, 4), "ref_v": round(ref_v, 4), "ref_a": 0.0 if u < 1.0 or u >= 4.0 else -2.6667,
            "event_control_enable": 1, "event_takeover": 0, "event_lane_change": 0, "event_curve_enter": 0,
            "event_curve_exit": 0, "event_follow_start": 1, "event_stop_start": 1 if u >= 1.0 else 0, "event_stop_end": 1 if u >= 5.6 else 0,
        })
        timestamp += 0.1
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="生成现场整定分析测试数据")
    parser.add_argument("--output", default="sample_data/sample_run.csv", help="输出 CSV 路径")
    args = parser.parse_args()
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(generate_rows())
    print(f"示例数据已生成: {output.resolve()}")


if __name__ == "__main__":
    main()
