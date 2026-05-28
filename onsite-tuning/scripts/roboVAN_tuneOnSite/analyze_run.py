from __future__ import annotations

import argparse
from pathlib import Path

from tuning_pipeline import analyze_run

SCRIPT_DIR = Path(__file__).resolve().parent


def _resolve_config(path: str) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    resolved = SCRIPT_DIR / p
    if not resolved.exists():
        raise FileNotFoundError(f"配置文件不存在: {resolved}")
    return resolved


def main() -> None:
    parser = argparse.ArgumentParser(description="现场整定参数分析工具")
    parser.add_argument("--input", required=True, help="输入 CSV 路径")
    parser.add_argument("--output", default="analysis_output/run", help="分析结果输出目录")
    parser.add_argument("--signal-config", default="config/signal_config.yaml", help="字段映射配置")
    parser.add_argument("--threshold-config", default="config/threshold_config.yaml", help="阈值配置")
    parser.add_argument("--tuning-step-config", default="config/tuning_step_config.yaml", help="调参步长配置")
    parser.add_argument("--current-parameter-config", default="config/current_parameter.yaml", help="当前参数配置")
    args = parser.parse_args()

    summary = analyze_run(
        input_csv=Path(args.input),
        output_dir=Path(args.output),
        signal_config=_resolve_config(args.signal_config),
        threshold_config=_resolve_config(args.threshold_config),
        tuning_step_config=_resolve_config(args.tuning_step_config),
        current_parameter_config=_resolve_config(args.current_parameter_config),
    )
    print(f"分析完成: {summary['scenario_count']} 个场景，结果目录 {Path(args.output).resolve()}")


if __name__ == "__main__":
    main()
