# 现场整定参数分析工具

该工程基于 [现场整定方案.md](e:/ADS/Diff/roboVAN_tuneOnSite/现场整定方案.md) 实现了一个可直接运行的 Python 版 MVP，用于对实车测试日志做场景切分、指标计算、规则诊断、调参建议和可视化输出。

## 1. 功能概览

- 读取 CSV 格式实车日志
- 按统一字段映射做信号标准化
- 根据事件标记和规则识别场景
- 计算横向、纵向关键指标
- 基于规则输出诊断结论和参数调节方向
- 自动生成场景报告、整轮汇总和可视化图片

当前已覆盖的典型场景：

- `lane_change`
- `constant_curve`
- `follow_stop_go`

## 2. 目录结构

核心文件：

- [analyze\_run.py](e:/ADS/Diff/roboVAN_tuneOnSite/analyze_run.py)
  作用：命令行入口，接收输入 CSV 和配置路径。
- [tuning\_pipeline.py](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py)
  作用：分析主流程，包含加载、切片、指标、诊断、融合和出图。
- [generate\_sample\_data.py](e:/ADS/Diff/roboVAN_tuneOnSite/generate_sample_data.py)
  作用：生成一份可直接用于测试的示例数据。
- [run\_demo.py](e:/ADS/Diff/roboVAN_tuneOnSite/run_demo.py)
  作用：一键生成示例数据并完成分析。

配置文件：

- [config/signal\_config.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/signal_config.yaml)
  作用：输入字段到内部标准字段的映射。
- [config/threshold\_config.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/threshold_config.yaml)
  作用：场景切分和规则诊断阈值。
- [config/tuning\_step\_config.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/tuning_step_config.yaml)
  作用：参数调节步长。
- [config/current\_parameter.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/current_parameter.yaml)
  作用：当前标定参数，用于生成下一轮建议值。

输出目录：

- `analysis_output/<run_name>/run_summary.yaml`
- `analysis_output/<run_name>/tuning_recommendation.json`
- `analysis_output/<run_name>/next_calibration.yaml`
- `analysis_output/<run_name>/scenario_reports/*.yaml`
- `analysis_output/<run_name>/figures/*.png`

## 3. 环境依赖

推荐 Python 3.14+。

当前工程依赖：

- `pandas`
- `numpy`
- `pyyaml`
- `matplotlib`

安装方式：

```bash
python -m pip install pandas numpy pyyaml matplotlib
```

如果本机有多个 Python，使用实际解释器路径执行即可。

## 4. 快速开始

### 4.1 直接跑示例

```bash
python run_demo.py
```

该命令会：

1. 生成测试数据到 `sample_data/sample_run.csv`
2. 运行分析
3. 输出结果到 `analysis_output/sample_run/`

### 4.2 分析自己的 CSV

```bash
python analyze_run.py --input your_log.csv --output analysis_output/your_run
```

可选参数：

- `--signal-config`
- `--threshold-config`
- `--tuning-step-config`
- `--current-parameter-config`

示例：

```bash
python analyze_run.py ^
  --input sample_data/sample_run.csv ^
  --output analysis_output/sample_run ^
  --signal-config config/signal_config.yaml ^
  --threshold-config config/threshold_config.yaml ^
  --tuning-step-config config/tuning_step_config.yaml ^
  --current-parameter-config config/current_parameter.yaml
```

## 5. 输入数据要求

建议输入为单个 CSV 文件，至少应包含以下字段中的大部分：

- 时间和状态：`timestamp`, `controller_enable`
- 横向：`lateral_error`, `heading_error`, `yaw_rate`, `steer_fb`, `steer_ff`, `steer_out`
- 纵向：`station_error`, `preview_speed_error`, `acc_out`, `ego_v`, `ego_a`
- 参考轨迹：`ref_x`, `ref_y`, `ref_kappa`, `ref_v`, `ref_a`
- 实际轨迹：`x`, `y`
- 事件：`event_lane_change`, `event_curve_enter`, `event_follow_start`, `event_stop_start`, `event_takeover`

如果原始 CSV 字段名不同，可通过 [config/signal\_config.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/signal_config.yaml) 做映射。

## 6. 分析逻辑

主流程如下：

1. 日志加载
   使用字段映射，把输入 CSV 转成统一内部信号表。
2. 有效数据裁剪
   保留 `controller_enable == 1` 且未接管的数据。
3. 场景切分
   优先根据事件标记识别 `lane_change`、`constant_curve`、`follow_stop_go`。
4. 指标计算
   计算横向 RMS、超调、过零次数、相位滞后，以及纵向响应延迟、jerk、停车误差等。
5. 规则诊断
   根据阈值和控制规则给出问题类型，例如：
   - `lateral_damping_insufficient`
   - `feedforward_insufficient`
   - `stop_overshoot`
6. 参数融合
   将各场景建议融合成整轮建议，输出 `next_calibration.yaml`。
7. 可视化输出
   生成场景级时序图、独立轨迹图和整轮汇总图。

## 7. 可视化内容

当前会自动生成以下图片：

场景级时序图：

- 横向图 `*_lat.png`
  - `e_y / e_psi / yaw_rate`
  - `steer_fb / steer_ff / steer_out`
  - `ref_kappa / curvature_far`
  - 误差包络
- 纵向图 `*_lon.png`
  - `station_error / speed_error`
  - `speed_offset / acc_closeloop / acc_out`
  - `ego_v / ref_v`
  - `ego_a / ref_a / jerk`

独立轨迹图：

- `*_trajectory.png`
  - 参考轨迹与实际轨迹对比
  - 起点/终点
  - 最大横向偏差点
  - 参考轨迹方向箭头
  - 实际轨迹时间渐变

整轮汇总图：

- `run_summary.png`
  - 各场景横向 RMS
  - 各场景站位 RMS
  - 参数前后对比
  - 推荐增量对比

## 8. 输出结果说明

### 8.1 场景级报告

每个场景一份 YAML，例如：

- `scenario_id`
- `scenario_type`
- `metrics`
- `diagnosis`
- `recommendation`
- `figures`

### 8.2 整轮汇总

[analysis\_output/sample\_run/run\_summary.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/analysis_output/sample_run/run_summary.yaml) 中包含：

- 场景列表
- 横向总结论
- 纵向总结论
- 融合后的调参建议
- 下一轮参数值

### 8.3 概览文件

[analysis\_output/sample\_run/result\_overview.md](e:/ADS/Diff/roboVAN_tuneOnSite/analysis_output/sample_run/result_overview.md) 提供一页式概览，便于现场快速查看。

## 9. 当前限制

- 目前输入格式以 CSV 为主，尚未接 rosbag/parquet。
- 场景识别主要依赖事件标记，纯规则识别还比较轻量。
- 目前未做多轮 run 对比分析。
- 图表标题和说明仍以英文技术字段为主。

## 10. 推荐使用方式

- 先用 [generate\_sample\_data.py](e:/ADS/Diff/roboVAN_tuneOnSite/generate_sample_data.py) 或自己的真实 CSV 验证流程
- 再根据实际平台字段调整 [config/signal\_config.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/signal_config.yaml)
- 根据项目经验修正 [config/threshold\_config.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/threshold_config.yaml)
- 用 [config/current\_parameter.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/current_parameter.yaml) 管理当前标定值

## 11. 一句话总结

这个工程的目标不是做复杂黑盒建模，而是把实车日志快速转换成少量高价值指标，再通过可解释规则输出现场可执行的调参方向。
