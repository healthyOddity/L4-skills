# Metrics 与 Diagnosis 算法逻辑梳理

本文基于 [tuning_pipeline.py](./tuning_pipeline.py)、[config/threshold_config.yaml](./config/threshold_config.yaml)、[config/tuning_step_config.yaml](./config/tuning_step_config.yaml) 和 [config/current_parameter.yaml](./config/current_parameter.yaml) 对当前实现中的指标计算与诊断逻辑做结构化说明。

## 1. 总体处理链路

`analyze_run()` 的主流程可以概括为：

1. 读取 CSV，并按 [config/signal_config.yaml](./config/signal_config.yaml) 做标准化映射。
2. 裁剪有效控制数据：
   - `controller_enable >= 0.5`
   - `event_takeover < 0.5`
3. 逐行做场景分类，再把连续同类行切成 segment。
4. 对每个 segment 同时计算：
   - 横向 metrics
   - 纵向 metrics
5. 基于 `scenario_type + metrics + thresholds + steps` 做 diagnosis，并生成单场景推荐增量。
6. 汇总所有场景的推荐增量，按优先级融合为本次 run 的最终推荐值。
7. 输出：
   - 单场景 yaml
   - run 汇总 yaml/json
   - 下一轮标定参数

算法主入口见 [tuning_pipeline.py](./tuning_pipeline.py) 中的 `analyze_run()`。

## 2. 场景切分逻辑

### 2.1 信号标准化

`load_run()` 会按 [config/signal_config.yaml](./config/signal_config.yaml) 把原始列映射成统一字段名。

- 如果原始 CSV 中存在对应列，则转成数值并用 `0.0` 填补非法值。
- 如果列不存在，则整列直接补 `0.0`。

这意味着后续算法默认所有标准信号都“存在”，但缺失列会退化成全 0 输入。

### 2.2 单行分类规则

`classify_row()` 的优先级从高到低如下：

| 优先级 | 条件 | 输出场景 |
| --- | --- | --- |
| 1 | `event_lane_change >= 0.5` | `lane_change` |
| 2 | `event_follow_start >= 0.5` 或 `event_stop_start >= 0.5` | `follow_stop_go` |
| 3 | `event_curve_enter >= 0.5` 或 `abs(ref_kappa) >= 0.003` | `constant_curve` |
| 4 | `abs(lateral_error) < 0.15` 且 `abs(ref_kappa) < 0.003` | `straight_hold` |
| 5 | 其他情况 | `unknown` |

其中 `0.003` 来自 [config/threshold_config.yaml](./config/threshold_config.yaml) 的 `scenario.curve_kappa_threshold`。

### 2.3 连续片段切分

`segment_scenarios()` 会把连续相同标签的区间切成一个 `ScenarioSegment`，再做两层过滤：

- `unknown` 场景直接丢弃
- 片段时长小于 `3.0s` 的场景丢弃

`3.0s` 来自 `scenario.min_duration`。

最终 diagnosis 的触发范围由 `scenario_type` 决定，因此这一步对最终调参建议有直接影响。

补充说明：

- 当前 `classify_row()` 实际只会产出 `lane_change`、`follow_stop_go`、`constant_curve`、`straight_hold`、`unknown`
- 但后续 diagnosis / plotting / merge 逻辑还兼容 `curve_follow`、`speed_ramp`、`follow_cruise`
- 这说明当前实现预留了更丰富的场景类型，只是入口分类器尚未完全接上

## 3. 通用基础计算函数

多个 metrics 会复用以下基础函数：

| 函数 | 逻辑 |
| --- | --- |
| `_rms(values)` | `sqrt(mean(values^2))` |
| `_peak_abs(values)` | `max(abs(values))` |
| `_median_dt(frame)` | 用 `timestamp.diff()` 的正值中位数作为采样周期，缺省返回 `0.1s` |
| `_zero_cross_count(values, deadband=0.01)` | 忽略绝对值小于等于 `0.01` 的样本，只统计符号翻转次数 |
| `_steady_bias(values)` | 取序列最后 `20%` 样本的均值 |
| `_acc_switch_count(values, deadband=0.08)` | 忽略绝对值小于等于 `0.08` 的样本，统计加速度输出的正负切换次数 |

## 4. 横向 Metrics 计算逻辑

横向指标由 `lateral_metrics()` 输出，共 12 个。

### 4.1 输入信号

- `lateral_error`
- `heading_error`
- `yaw_rate`
- `steer_out`
- `steer_fb`
- `steer_ff`
- `timestamp`
- `ref_kappa`

### 4.2 指标定义

| 指标 | 计算逻辑 |
| --- | --- |
| `ey_peak` | `max(abs(lateral_error))` |
| `ey_rms` | `RMS(lateral_error)` |
| `epsi_peak` | `max(abs(heading_error))` |
| `yawrate_peak` | `max(abs(yaw_rate))` |
| `steer_rate_peak` | `max(abs(diff(steer_out) / median_dt))` |
| `settling_time_lat` | 峰值出现后，到 `abs(lateral_error)` 持续落入阈值带的时间 |
| `overshoot_ratio_lat` | 以第一个显著误差峰为基准，反向峰值 / 首峰绝对值 |
| `zero_cross_count_ey` | `lateral_error` 的过零次数，死区 `0.01` |
| `yawrate_oscillation_index` | `0.08 * zero_cross_count_ey + 0.75 * RMS(yaw_rate)` |
| `curve_entry_phase_lag` | 入弯时机与前馈/误差建立时机的组合滞后量 |
| `fb_ff_ratio` | `RMS(steer_fb) / max(RMS(steer_ff), 1e-3)` |
| `ff_deficiency_index` | `max(0, RMS(steer_fb) - RMS(steer_ff))` |

### 4.3 关键子逻辑说明

#### `settling_time_lat`

`_settling_time_lat()` 的判定步骤：

1. 找到 `lateral_error` 的绝对值峰值 `peak` 和对应时刻。
2. 若 `peak < 0.05`，直接记为 `0.0`，认为无需讨论收敛时间。
3. 收敛阈值取 `max(0.03, 0.1 * peak)`。
4. 从峰值点开始向后找，找到第一个满足“从该点到片段末尾全部都在阈值带内”的时刻。
5. 指标值为该时刻减去峰值时刻的时间差。
6. 如果直到片段结束都未稳定，则返回“片段末尾时间 - 峰值时间”。

这个定义偏向“最终收敛时间”，不是传统的一次进入带宽时间。

#### `overshoot_ratio_lat`

`_overshoot_ratio_lat()` 的逻辑：

1. 先丢掉 `abs(lateral_error) < 0.03` 的样本。
2. 用保留后的第一个样本作为首峰 `first_peak`。
3. 找所有与 `first_peak` 异号的样本。
4. 若首峰太小或没有反向样本，则超调比记为 `0.0`。
5. 否则取反向样本绝对值最大值，再除以 `abs(first_peak)`。

它更接近“首峰后的反向回摆比例”，适合识别变道/回正后的 rebound。

#### `curve_entry_phase_lag`

`_curve_entry_phase_lag()` 里定义了 3 个关键时刻：

- `t0`: 第一次满足 `abs(ref_kappa) >= curve_kappa_threshold` 的时刻，表示参考轨迹开始入弯
- `t1`: 第一次满足 `abs(lateral_error) >= 0.05` 的时刻，表示误差开始明显建立
- `t2`: 第一次满足 `abs(steer_ff - steer_ff[0]) >= 0.03` 的时刻，表示前馈开始明显动作

最终定义为：

```text
curve_entry_phase_lag = (t2 - t0) + 0.5 * (t1 - t0)
```

解释：

- `t2 - t0` 衡量前馈动作相对入弯参考的快慢
- `0.5 * (t1 - t0)` 用一半权重补偿误差建立速度
- 数值越大，说明入弯前馈越晚、误差建立越慢
- 数值为负，说明前馈动作偏早

若 `t0/t1/t2` 任一缺失，则返回 `0.0`。

## 5. 纵向 Metrics 计算逻辑

纵向指标由 `longitudinal_metrics()` 输出，共 13 个。

### 5.1 输入信号

- `station_error`
- `preview_speed_error`
- `ego_v`
- `ref_v`
- `acc_out`
- `ego_a`
- `timestamp`

### 5.2 指标定义

| 指标 | 计算逻辑 |
| --- | --- |
| `station_err_peak` | `max(abs(station_error))` |
| `station_err_rms` | `RMS(station_error)` |
| `speed_err_peak` | `max(abs(speed_error))` |
| `speed_err_rms` | `RMS(speed_error)` |
| `acc_rms` | `RMS(acc_out)` |
| `jerk_rms` | `RMS(diff(ego_a) / diff(timestamp))` |
| `response_delay_lon` | 参考速度变化到加速度输出显著变化之间的延迟 |
| `overshoot_ratio_stop` | 当前实现固定写死为 `0.0`，未真正计算 |
| `stop_pos_error` | 片段最后一个 `station_error` |
| `acc_switch_count` | `acc_out` 的正负切换次数，死区 `0.08` |
| `steady_bias_station` | `station_error` 最后 20% 样本均值 |
| `steady_bias_speed` | `speed_error` 最后 20% 样本均值 |
| `low_freq_oscillation_index` | `0.5 * RMS(station_error)` |
| `creep_oscillation_index` | `0.7 * RMS(acc_out)` |

### 5.3 关键子逻辑说明

#### `speed_error`

`_speed_error_series()` 不是简单取 `preview_speed_error`，而是逐样本兜底：

- 默认使用 `preview_speed_error`
- 对于绝对值小于等于 `1e-6` 的样本，替换为 `ego_v - ref_v`

因此它容忍日志里 `preview_speed_error` 缺失或被置零的情况。

#### `response_delay_lon`

`_response_delay_lon()` 定义：

1. 找到第一个满足 `abs(diff(ref_v)) >= 0.05` 的时刻，作为参考变化时刻。
2. 找到第一个满足 `abs(acc_out - acc_out[0]) >= 0.15` 的时刻，作为控制响应时刻。
3. 若任一找不到，则记为 `0.0`。
4. 否则返回 `max(0, 响应时刻 - 参考变化时刻)`。

这本质上是一个事件触发式时延指标，不是基于互相关或一阶惯性拟合。

#### `jerk_rms`

`_jerk_rms()` 计算实际加速度的一阶差分：

```text
jerk = diff(ego_a) / diff(timestamp)
```

处理细节：

- `dt = 0` 会替换成 `NaN`
- `inf/-inf` 会丢弃
- 最后对剩余样本做 RMS

#### `steady_bias`

`_steady_bias()` 默认用尾段 `20%` 样本均值评估稳态偏差，适合识别“已经基本稳定但还有静差”的问题。

## 6. Diagnosis 规则逻辑

diagnosis 分为横向和纵向两部分，分别输出：

- `diagnosis`: 诊断标签列表
- `notes`: 文本说明
- `recommendation`: 参数增量建议

最终单场景结果会把横纵向 diagnosis 合并并去重。

### 6.1 横向 diagnosis

横向 diagnosis 在 `diagnose_lateral()` 中实现。

#### 适用于 `lane_change` / `straight_hold`

| 诊断标签 | 触发条件 | 调参建议 |
| --- | --- | --- |
| `lateral_response_soft` | `ey_peak >= 0.18` 且 `overshoot_ratio_lat < 0.15` 且 `yawrate_oscillation_index < 0.30` | `k_lat_resp += 0.05` |
| `lateral_damping_insufficient` | `overshoot_ratio_lat >= 0.25` 且 `zero_cross_count_ey >= 2` 且 `yawrate_oscillation_index >= 0.35` | `k_lat_damp += 0.10` |

解释：

- `lateral_response_soft` 表示误差峰值大，但没有明显振荡，典型是响应带宽偏低。
- `lateral_damping_insufficient` 表示回摆明显、过零多、横摆振荡高，典型是阻尼不足。

#### 适用于 `constant_curve` / `curve_follow`

| 诊断标签 | 触发条件 | 调参建议 |
| --- | --- | --- |
| `feedforward_insufficient` | `curve_entry_phase_lag >= 0.40` 且 `fb_ff_ratio >= 1.5` | `k_lat_ff += 0.03` |
| `feedforward_aggressive` | `curve_entry_phase_lag < -0.05` 且 `fb_ff_ratio <= 0.7` | `k_lat_ff -= 0.03` |

解释：

- `feedforward_insufficient` 表示前馈建立晚，且整体控制更多依赖反馈。
- `feedforward_aggressive` 表示前馈建立过早、占比过高。

### 6.2 纵向 diagnosis

纵向 diagnosis 在 `diagnose_longitudinal()` 中实现。

| 诊断标签 | 触发条件 | 调参建议 |
| --- | --- | --- |
| `speed_loop_slow` | `response_delay_lon >= 0.45` 且 `speed_err_rms >= 0.35` 且 `acc_rms < 0.5` | `k_lon_speed += 0.05` |
| `speed_loop_aggressive` | `acc_switch_count >= 4` 且 `jerk_rms >= 1.80` 且 `abs(steady_bias_station) < 0.3` | `k_lon_speed -= 0.05`，`r_speed_i -= 0.05` |
| `stop_overshoot` | 场景属于 `follow_stop_go/speed_ramp` 且 `stop_pos_error >= 0.35` | `k_lon_station -= 0.05` |
| `low_speed_integral_too_strong` | 在触发 `stop_overshoot` 的前提下，`acc_switch_count >= 3` | `r_station_i -= 0.05` |
| `stop_soft` | 场景属于 `follow_stop_go/speed_ramp` 且 `stop_pos_error <= -0.25` | `k_lon_station += 0.05` |
| `integral_insufficient` | `abs(steady_bias_station) >= 0.30` 或 `abs(steady_bias_speed) >= 0.30`，且 `jerk_rms < 1.80` | `r_speed_i += 0.02` |

解释：

- `speed_loop_slow`：跟速误差明显、响应建立晚，但加速度动作整体又不大，说明速度环偏慢。
- `speed_loop_aggressive`：频繁正负切换且 jerk 高，但静差并不大，说明纵向环路过激。
- `stop_overshoot`：停车终点误差为正且过大，表示站位环偏强。
- `stop_soft`：停车终点误差为负且过大，表示站位环偏软。
- `integral_insufficient`：系统已有稳态偏差，但 jerk 还不高，优先判断为积分不足而不是响应过激。

## 7. 阈值与步长配置

### 7.1 Diagnosis 阈值

当前阈值来自 [config/threshold_config.yaml](./config/threshold_config.yaml)：

| 类别 | 配置项 | 当前值 |
| --- | --- | --- |
| lateral | `overshoot_high` | `0.25` |
| lateral | `yaw_osc_high` | `0.35` |
| lateral | `phase_lag_high` | `0.40` |
| longitudinal | `response_delay_high` | `0.45` |
| longitudinal | `jerk_rms_high` | `1.80` |
| longitudinal | `stop_over_threshold` | `0.35` |
| longitudinal | `stop_soft_threshold` | `-0.25` |
| longitudinal | `speed_bias_threshold` | `0.30` |

其中也存在一些当前没有直接参与 diagnosis 的配置项，例如：

- `lateral.ey_rms_soft`
- `scenario.lane_change_lat_offset_threshold`
- `scenario.stop_speed_threshold`

### 7.2 调参步长

当前步长来自 [config/tuning_step_config.yaml](./config/tuning_step_config.yaml)：

| 参数 | 步长 |
| --- | --- |
| `k_lat_resp` | `0.05` |
| `k_lat_damp` | `0.10` |
| `k_lat_ff` | `0.03` |
| `k_lon_station` | `0.05` |
| `k_lon_speed` | `0.05` |
| `r_station_i` | `0.05` |
| `r_speed_i` | `0.05` |
| `r_speed_i_small` | `0.02` |

注意：

- `integral_insufficient` 使用的是 `r_speed_i_small`
- `v_switch_bias` 虽然在配置中存在，但当前 diagnosis 没有任何规则会修改它

## 8. 单场景结果生成逻辑

对每个 `ScenarioSegment`：

1. 计算横向 metrics
2. 计算纵向 metrics
3. 分别做横向和纵向 diagnosis
4. 把两个 recommendation 逐参数相加
5. 把 diagnosis 合并后去重

质量等级 `quality` 的定义：

- diagnosis 数量 `>= 2` 时为 `warning`
- diagnosis 数量 `= 1` 时为 `attention`
- diagnosis 数量 `= 0` 时为 `ok`

输出里每个场景的 `metrics` 是横向和纵向字典直接拼接后的结果。

## 9. 多场景推荐融合逻辑

`merge_recommendations()` 会把各场景的推荐增量融合成 run 级别建议。

### 9.1 场景优先级

| 场景 | 优先级 |
| --- | --- |
| `follow_stop_go` | `4` |
| `lane_change` | `3` |
| `constant_curve` | `3` |
| `curve_follow` | `3` |
| 其他 | `1` |

### 9.2 融合规则

对每个参数分别统计：

- 正向票数：所有正向增量对应优先级之和
- 负向票数：所有负向增量对应优先级之和
- 正向增量和
- 负向增量和

最终融合值 `merged` 的规则：

1. 正向票数大于负向票数：取所有正向增量之和
2. 负向票数大于正向票数：取所有负向增量之和
3. 票数相等：正负增量直接相加

然后：

```text
next_calibration[param] = current_parameter[param] + merged
```

当前参数基线来自 [config/current_parameter.yaml](./config/current_parameter.yaml)。

## 10. 当前实现的几个特点与限制

### 10.1 当前 diagnosis 是规则驱动，不是学习模型

整套逻辑是“可解释规则 + 固定阈值 + 固定步长”：

- 优点是透明、可控、适合现场标定
- 缺点是对阈值和场景切分比较敏感

### 10.2 横纵向 metrics 是全量都算，但 diagnosis 会按场景挑选规则

例如：

- `lane_change` 场景也会算纵向 metrics
- `follow_stop_go` 场景也会算横向 metrics

但真正触发 diagnosis 的规则，仍然由 `scenario_type` 决定。

### 10.3 部分 metrics 目前只是观测量，还未进入 diagnosis

例如：

- `settling_time_lat`
- `ff_deficiency_index`
- `station_err_peak`
- `low_freq_oscillation_index`
- `creep_oscillation_index`

这些指标会写入报告，但当前不参与规则判定。

### 10.4 存在占位字段

`overshoot_ratio_stop` 当前固定为 `0.0`，说明停车超调比例这个指标在接口上预留了，但还没有真正实现。

### 10.5 场景支持范围存在“前宽后窄”

当前代码存在一个结构特征：

- 下游模块支持的场景类型多于上游 `classify_row()` 的输出类型
- 例如 `curve_follow`、`speed_ramp` 会被 diagnosis 识别，但当前场景切分不会主动生成它们
- `speed_ramp` 也没有进入 `merge_recommendations()` 的显式优先级表，因此若未来接入，会按默认优先级 `1` 处理

## 11. 一句话总结

当前项目里的 `metrics + diagnosis` 算法，本质上是：

“先把有效控制数据切成典型场景，再用一组可解释的横纵向统计指标描述控制表现，最后通过规则库把指标映射成故障标签和离散调参建议，并在 run 维度做优先级融合。”
