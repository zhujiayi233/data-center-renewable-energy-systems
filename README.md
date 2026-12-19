# Data Center Power & Renewable Energy Systems

How much battery storage can two **1 GW data centers** use for peak shaving while keeping enough energy for a grid outage? Explore this question in **DIgSILENT PowerFactory** and compare solar PV and battery dispatch in a separate **MATLAB** grid connection study.

## UAE data centers · 400/132/33 kV

**[Data Center Grid System for UAE · English](uae-data-center/README.md) · [阿联酋双园区电网 · 中文](uae-data-center/README.zh-CN.md)**　|　[下载 UAE 工程](https://github.com/zhujiayi233/data-center-renewable-energy-systems/raw/refs/heads/main/uae-data-center/Data_Center_Grid_System_for_UAE.pfd) · [储能选型计算器](uae-data-center/report.html)

In the [simulated evening peak](uae-data-center/results/cases.csv), discharging **270 MW** of battery power per campus cut grid imports from **502 MW to 231 MW** per site. The [daily profiles](uae-data-center/results/day_summary.csv) show why recharging too late can create a new peak.

两座各 1 GW 的模拟园区共用 400 kV 环网。每座配置光伏、燃机、柴油备用机组和四组储能。通过 15 个工况、20 项单支路退出和 4 条全天曲线，比较削峰、失电备用及低光照日补电策略。

![Grid import and battery state of charge under three recharge schedules](uae-data-center/results/dispatch.svg)

## Grid resilience · 132 kV

**[光储并网韧性研究 · 中文](grid-resilience/README.md) · [Grid Resilience · English](grid-resilience/README.en.md)**　|　[下载新版 PowerFactory 工程](https://github.com/zhujiayi233/data-center-renewable-energy-systems/raw/refs/heads/main/grid-resilience/GridResilience_132kV.pfd) · [中英双语交互报告](grid-resilience/report.html)

新版包含 13 个工况、3 组 RMS 动态仿真和 5 种运行方式下的 65 项单支路退出筛查。A 回退出后，充电 30 MW 将 B 回负载率从 127.2% 降到 87.8%。从 80% 电量开始，41 分 40 秒后就需要其他措施。新版对比了只停充、转为光伏限发和控制失效三种结果。

![断线后三秒与电池到达上限后的两小时对比](grid-resilience/results/response.svg)

## 100 MW solar PV and 50 MW / 200 MWh battery storage · 光储并网研究

**[English technical report](STUDY.en.md)** · [Daily results](results/summary.csv) · [N−1 results](results/outages.csv)

**[PowerFactory 2024 工程与复算指南](powerfactory/README.md)** · [下载 PFD](https://github.com/zhujiayi233/data-center-renewable-energy-systems/raw/refs/heads/main/powerfactory/PV100_BESS50_200_132kV.pfd) · [12 个工况结果](powerfactory/results/cases.csv)

The [PowerFactory model](powerfactory/) includes 12 study cases and three 24-hour dispatch runs. With circuit A out of service, charging at 30 MW reduces circuit B's current loading from 127.2% to 87.8%. The [cross-check](powerfactory/results/crosscheck.csv) uses the same MVA-based loading measure as MATLAB for nine matching cases.

This MATLAB study connects a 100 MW solar plant and a 50 MW / 200 MWh battery to a 132 kV grid. With a 70 MW collector export cap, storage recovered 116 MWh of net export on a synthetic clear day. Ten of thirteen single-branch outages passed the screening criteria. The study uses an extended nine-bus test network and synthetic profiles.

在 132 kV 并网点比较四种运行方案，观察弃光、储能荷电状态（SOC）、线路负载率和母线电压。已在 Windows 版 MATLAB R2026b 上运行。只需基础 MATLAB，求解器、算例数据与合成曲线都在本目录内。

## 先看结果

![MATLAB 仿真图，晴天和多云时的光伏出力、储能充放电及荷电状态](figures/dispatch.png)

Download [report.html](report.html) using **Download raw file** and open it locally to explore the interactive report in Chinese. The report works offline.

在 GitHub 下载 [report.html](report.html) 后双击打开，即可离线查看。第一节切换晴天和多云，第二节选择各支路退出情形。图表由 MATLAB 生成，网页显示已经计算好的结果。

## 重新运行

把 MATLAB 的当前文件夹设为本目录，在命令窗口执行

```matlab
out = run_study;
out.daily
out.n1(~out.n1.ScreenOK,:)
```

在 MATLAB 桌面中会显示两张图。默认重写本目录的 `results`、`figures` 下相应文件和 `report.html`。也可直接读入已保存的仿真，不用重新计算。

```matlab
load('results/study.mat','out')
out.series.clear.shift(141:148,{'HourStart','PVavailable_MW','BESS_MW','Collector_MW','POI_MW','SOCend_pct'})
```

## 做一个对比实验

下例保留原来的结果，把集电侧上限从 70 MW 降到 60 MW，输出到当前目录的 `trial60` 文件夹。

```matlab
c = study_config;
c.limitMW = 60;
alt = run_study(c,true,'trial60');
alt.daily(alt.daily.Weather=="clear",{'Mode','Curtailed_MWh','DischargeAC_MWh','MaxSOC_pct'})
```

此时晴天储能会充到 90%，仍有约 19.6 MWh 光伏电量无法利用。再把 `c.bessMWh` 改为 250，用另一个输出目录重新运行，就能观察延长储能时间的效果。第二个参数设为 `false` 可跳过绘图和网页生成。

## 模型与假设

- [MATPOWER 6.0 case9](https://matpower.org/docs/ref/matpower6.0/case9.html) 提供前 9 个节点的基准数据。扩展模型使用 100 MVA 基准，调整发电机电压设定值，在 9 号母线外增加 3 个节点。初始基准潮流与扩展后的运行场景应分开比较。
- 9 号母线（345 kV）经 180 MVA 变压器接 10 号母线，沿两回各 30 km、80 MVA 的 132 kV 线路到 11 号并网点（POI），再经 125 MVA 主变接 12 号集电母线（33 kV）。光伏和储能都接在 12 号母线。
- 100 MW 为交流侧光伏额定功率。每天 288 个 5 分钟时段，以时段中点近似平均值。晴天和多云出力、负荷均为合成曲线。上限 70 MW 作用于 12 号母线净有功，11 号母线的净上网电量扣除了场站主变损耗。
- 储能充、放电单程效率各 96%，SOC 在 10% 到 90% 之间，始末均为 10%。电池只吸收本应限发的光伏，18 时至 22 时均匀放电。策略预先限制充入电量，确保日落后能在指定时窗放完本日充入的可用能量。更换光伏曲线时请把放电窗口设在日落后。
- 双向变流器（PCS）容量 55 MVA，受 ±25 MVAr 与视在功率圆共同限制，有功优先。调压模式下，PCS 在 12 号母线调节无功，目标为 11 号母线 1.00 pu，夜间可调压。光伏按单位功率因数运行。忽略辅助负荷、自放电、无功运行的变流器附加损耗和电池衰减。

| 方案 | 有功策略 | 储能无功 |
|---|---|---|
| `raw` | 光伏按可用出力发电 | 0 |
| `capped` | 光伏超限部分弃光 | 0 |
| `shift` | 优先用超限光伏充电，晚间放电 | 0 |
| `shift_Q` | 与 shift 相同 | 远方电压调节 |

## 如何读结果

晴天仅限发时弃光 126.0 MWh。移峰后电池交流侧充入 126.0 MWh、放出 116.1 MWh，日末 SOC 回到 10%。考虑主变损耗后，全天并网点净上网电量从 589.2 增至 705.2 MWh。这里的增量以相同送出限制且无储能的场景为基准。

在晴天正午、系统负荷 315 MW 时，断开任一回 132 kV 线路，另一回在光伏不限发时达到额定容量的 125.0%。把集电侧出力限制到 70 MW 后，剩余线路负载率为 87.4%。限额控制了过载，储能负责回收原本浪费的电量。

启用移峰和调压后仍有 3 项退出工况未通过。两台串联路径上的变压器任一退出均使电站解列。4–5 线路退出时，5 号母线降至 0.933 pu。单独研究在 5 号母线加装 10 MVAr 并联补偿后，该点升至 0.958 pu。此结果仅覆盖一个退出点和一个轻载点。

## 文件索引

| 文件 | 用途 |
|---|---|
| [study_config.m](study_config.m) / [day_inputs.m](day_inputs.m) | 设备参数、控制目标、天气与负荷曲线 |
| [build_grid.m](build_grid.m) / [ac_flow.m](ac_flow.m) | 建立节点导纳矩阵，用极坐标牛顿法求解交流潮流 |
| [schedule_bess.m](schedule_bess.m) / [regulated_flow.m](regulated_flow.m) | 电池能量平衡和 PCS 无功约束 |
| [simulate_day.m](simulate_day.m) / [grid_studies.m](grid_studies.m) | 逐时段计算、支路退出和参数扫描 |
| [selftest.m](selftest.m) / [checks.json](results/checks.json) | 交叉验证基准潮流、储能边界及拓扑自检 |
| [summary.csv](results/summary.csv) / [clear_shift.csv](results/clear_shift.csv) | 八组汇总与晴天移峰时序示例。BESS_MW 正值放电、负值充电，HourStart 是十进制小时 |
| [branches.csv](results/branches.csv) / [outages.csv](results/outages.csv) | 支路参数、正常及 13 项单支路退出工况，断开部分用 NaN 表示 |
| [voltage_sweep.csv](results/voltage_sweep.csv) / [local_shunt.csv](results/local_shunt.csv) | 静态负荷扫描、5 号母线并联无功补偿 |
| [limit_sweep.csv](results/limit_sweep.csv) / [fault_132kV.csv](results/fault_132kV.csv) | 集电侧上限扫描、并网点三相短路初估 |

## 结论的适用范围

三相平衡正序稳态模型。常规机组按预设比例分担净负荷，平衡机承担剩余网损。机组有功和无功越限会标记，未做最优潮流或自动切换节点类型。支路筛查取两端视在功率较大值，检查场站在线、机组上下限、全网电压 0.95 至 1.05 pu 与支路热限。报告中的 PASS 仅表示程序自检通过。

短路初估采用 1 pu 电压和上级电网正序等值阻抗，忽略逆变器故障电流、负荷和线路充电。算例适合学习与方案初筛。实际接入评审还需现场数据、设备厂商模型、当地电网规范、保护和动态研究。当前结果不能用于断路器选型、保护整定、故障穿越或并网合规判定。
