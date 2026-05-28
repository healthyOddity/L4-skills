# 指标计算模块信号使用说明

本文档只针对 [tuning_pipeline.py](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py) 中的 `lateral_metrics()` 和 `longitudinal_metrics()` 两个指标计算模块，以及它们直接调用的辅助函数做梳理。

范围说明：

- 统计的是“指标计算”实际读取的信号
- 不包含场景切分、可视化、报告输出等其他模块的信号使用
- 因此本文档里的“未使用”是指“未被这两个指标模块使用”，不代表工程其他部分也未使用

## 1. 横向指标模块使用到的信号

对应函数：

- [lateral_metrics()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L228)
- [_settling_time_lat()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L85)
- [_curve_entry_phase_lag()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L101)
- [_median_dt()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L62)

使用到的信号如下。

| 信号名 | 用途 |
| --- | --- |
| `timestamp` | 用于采样间隔计算、收敛时间计算、入弯相位滞后计算 |
| `lateral_error` | 横向误差峰值、RMS、超调、过零次数、收敛时间、相位滞后 |
| `heading_error` | 航向误差峰值 |
| `yaw_rate` | 横摆角速度峰值、振荡指数 |
| `steer_out` | 转角变化率峰值 |
| `steer_fb` | 反馈占比、前馈不足指标 |
| `steer_ff` | 前馈占比、前馈变化时刻、前馈不足指标 |
| `ref_kappa` | 入弯检测、相位滞后指标 |

横向模块最终会计算这些指标：

- `ey_peak`
- `ey_rms`
- `epsi_peak`
- `yawrate_peak`
- `steer_rate_peak`
- `settling_time_lat`
- `overshoot_ratio_lat`
- `zero_cross_count_ey`
- `yawrate_oscillation_index`
- `curve_entry_phase_lag`
- `fb_ff_ratio`
- `ff_deficiency_index`

## 2. 纵向指标模块使用到的信号

对应函数：

- [longitudinal_metrics()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L255)
- [_speed_error_series()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L163)
- [_jerk_rms()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L121)
- [_response_delay_lon()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L111)
- [_steady_bias()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L129)
- [_acc_switch_count()](e:/ADS/Diff/roboVAN_tuneOnSite/tuning_pipeline.py#L136)

使用到的信号如下。

| 信号名 | 用途 |
| --- | --- |
| `timestamp` | jerk 计算、响应延迟计算 |
| `station_error` | 站位误差峰值、RMS、稳态偏差、停车终点误差 |
| `preview_speed_error` | 速度误差；如果该信号接近 0，则退化使用 `ego_v - ref_v` |
| `ego_v` | 速度误差回退计算 |
| `ref_v` | 速度误差回退计算、参考速度变化检测、响应延迟计算 |
| `acc_out` | 加速度输出 RMS、响应延迟、加减速切换次数、低速振荡指标 |
| `ego_a` | jerk RMS 计算 |

纵向模块最终会计算这些指标：

- `station_err_peak`
- `station_err_rms`
- `speed_err_peak`
- `speed_err_rms`
- `acc_rms`
- `jerk_rms`
- `response_delay_lon`
- `overshoot_ratio_stop`
- `stop_pos_error`
- `acc_switch_count`
- `steady_bias_station`
- `steady_bias_speed`
- `low_freq_oscillation_index`
- `creep_oscillation_index`

## 3. 两个指标模块合并后的实际使用信号集合

如果只看 `lateral_metrics()` 和 `longitudinal_metrics()`，实际使用到的标准信号共有 13 个：

- `timestamp`
- `lateral_error`
- `heading_error`
- `yaw_rate`
- `steer_out`
- `steer_fb`
- `steer_ff`
- `ref_kappa`
- `station_error`
- `preview_speed_error`
- `ego_v`
- `ref_v`
- `acc_out`
- `ego_a`

说明：

- 其中 `timestamp` 同时被横向和纵向模块使用
- `preview_speed_error` 在纵向模块中优先使用，但允许退化为 `ego_v - ref_v`

## 4. signal_config 中未被这两个指标模块使用的信号

以下信号虽然存在于 [config/signal_config.yaml](e:/ADS/Diff/roboVAN_tuneOnSite/config/signal_config.yaml)，但没有被 `lateral_metrics()` 和 `longitudinal_metrics()` 直接使用：

| 信号名 | 备注 |
| --- | --- |
| `vehicle_speed` | 当前指标模块未直接使用 |
| `x` | 指标模块未使用；可视化轨迹图会使用 |
| `y` | 指标模块未使用；可视化轨迹图会使用 |
| `yaw` | 当前指标模块未使用 |
| `curvature_far` | 当前指标模块未使用 |
| `controller_enable` | 指标模块未使用；有效数据裁剪会使用 |
| `speed_offset` | 指标模块未使用；纵向可视化会使用 |
| `acc_closeloop` | 指标模块未使用；纵向可视化会使用 |
| `acc_cmd` | 当前指标模块未使用 |
| `ego_s` | 当前指标模块未使用 |
| `ref_x` | 指标模块未使用；可视化轨迹图会使用 |
| `ref_y` | 指标模块未使用；可视化轨迹图会使用 |
| `ref_yaw` | 当前指标模块未使用 |
| `ref_s` | 当前指标模块未使用 |
| `ref_a` | 指标模块未使用；纵向可视化会使用 |
| `event_control_enable` | 指标模块未使用 |
| `event_takeover` | 指标模块未使用；有效数据裁剪会使用 |
| `event_lane_change` | 指标模块未使用；场景切分会使用 |
| `event_curve_enter` | 指标模块未使用；场景切分会使用 |
| `event_curve_exit` | 当前指标模块未使用 |
| `event_follow_start` | 指标模块未使用；场景切分会使用 |
| `event_stop_start` | 指标模块未使用；场景切分会使用 |
| `event_stop_end` | 当前指标模块未使用 |

## 5. 建议

如果目标只是服务这两个指标计算模块，`signal_config` 最小必需集可以收敛为：

- `timestamp`
- `lateral_error`
- `heading_error`
- `yaw_rate`
- `steer_out`
- `steer_fb`
- `steer_ff`
- `ref_kappa`
- `station_error`
- `preview_speed_error`
- `ego_v`
- `ref_v`
- `acc_out`
- `ego_a`

但如果继续保留当前完整分析能力，建议不要删掉其他字段，因为：

- 场景切分依赖事件类信号
- 可视化依赖 `x/y/ref_x/ref_y/ref_a/speed_offset/acc_closeloop`
- 后续扩展更多规则和指标时，保留完整字段更稳妥
