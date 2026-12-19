# PowerFactory 2024 光储并网算例

[下载 PowerFactory 工程](https://github.com/zhujiayi233/data-center-renewable-energy-systems/raw/refs/heads/main/powerfactory/PV100_BESS50_200_132kV.pfd) · [12 个工况结果](results/cases.csv) · [晴天电量对比](results/sunny_summary.csv) · [复算记录](results/verification.txt)

This 12-bus PowerFactory 2024 model connects 100 MW of solar and a 50 MW / 200 MWh battery to a 132 kV grid. Import the [PFD](PV100_BESS50_200_132kV.pfd), then right-click a study case and select **Activate**. Run **Load Flow Calculation → Execute**. Compare cases 06 and 07 for line loading, 07 and 10 for voltage control, and 11 and 12 for local shunt compensation.

工程含 12 个研究工况及同名运行场景。保存 [中文结果页](report.html) 后用浏览器离线打开，可切换四张单线图并查看晴天移峰曲线。在 GitHub 文件页可使用 **Download raw file** 下载。

![工况 06，A 回退出，B 回电流负载率 127.2%](results/SLD_06.svg)

A 回退出后，光伏满发时 B 回电流负载率为 **127.2%**。光伏保持满发，电池充电 30 MW 后，B 回负载率降至 **87.8%**。投入站级电压控制后，[工况 10 的并网点电压](results/SLD_10.svg) 达到 1.0000 pu。

## 在 PowerFactory 中复算

1. 换用其他数据库时，通过 **File → Import → Data** 选择 PFD，勾选 **Activate project after import** 后执行。
2. 在左侧 **Study Cases** 右键点击工况，选择 **Activate**，确认相同编号的 **Operation Scenarios** 已联动。点击 **Load Flow Calculation → Execute**。切换工况后需重新计算。
3. 先比较 06 和 07，查看右侧线路 B 的电流负载率。再比较 07 和 10，查看 11 号并网点电压与储能无功。最后比较 11 和 12，检查左侧 5 号母线电压。

| 编号 | 试验内容 | 重点 |
|---|---|---|
| 01、02、03 | 储能充电、光伏满发、光伏限发 | 集电侧送出及主变损耗 |
| 04、05 | 晚峰满功率放电、低谷电网充电 | 双向功率和电压变化，独立于全天调度 |
| 06、07、08 | 132 kV 双回线任一回退出 | 另一回线的电流负载率 |
| 09、10 | 正常及 A 回退出时的远方调压 | 11 号母线目标 1.00 pu |
| 11、12 | 4–5 退出，分别断开和投入 10 MVAr 并联电容器 | 并网点达标时的远端欠压 |

## 参数与口径

网络沿用[本仓库的 MATLAB 算例](../README.md)，以 [MATPOWER case9](https://matpower.org/docs/ref/matpower6.0/case9.html) 为基础扩展。100 MVA 基准，50 Hz，平衡正序潮流。前九个节点为 345 kV，九条支路用长度为 1 km 的等值线路复现给定总阻抗及电纳。三个常规电源建为一个平衡节点和两个定电压节点。随净负荷按原比例调整有功，平衡节点承担剩余损耗。

9 号母线经 180 MVA 变压器接 10 号母线，经两回各 30 km、80 MVA 的线路到 11 号并网点，再经 125 MVA 主变接 12 号集电母线。光伏交流侧 100 MW，储能 50 MW / 200 MWh，PCS 55 MVA，无功限制 ±25 MVAr，同时校核视在功率。70 MW 限额用于集电侧，主变高压侧送出为正。储能有功为负时充电。

原始输入和对照数据保存在 `data`。晴天时序仅取 `clear_shift.csv` 的时刻、可用光伏和负荷倍率列。按 5 分钟步长独立计算 SOC 和储能功率，再逐点调用 PowerFactory 潮流。SOC 范围 10% 至 90%，初末均为 10%，充放电单程效率各 96%。18:00 至 22:00 的放电窗口含 48 个时段，末段起点为 21:55。原 MATLAB 输出包含 22:00 起的额外一段，因此两者晚间功率有所不同。PFD 保存静态工况，全天调度见脚本和结果文件。

结果目录中，`cases.csv` 为 12 个工况，`crosscheck.csv` 为与原算例的 9 组同条件绝对误差，`sunny_5min.csv` 和 `sunny_summary.csv` 为三种晴天策略的分时结果及汇总。`Peak132_current_pct` 是 PowerFactory 的电流负载率，`Peak132_MVA_pct` 按两端最大视在功率除以 80 MVA 计算。只筛查所列线路退出，未验证全网 N−1、动态响应、短路容量、保护或并网合规。参数和曲线为教学假设。

## 可选的脚本复现

常规查看或切换工况只需要 PowerFactory。重建模型需有可运行的 PowerFactory 2024 和兼容的 64 位 Python，本次使用 Python 3.12 与 PowerFactory 24.0.2。请将环境变量 `PF_HOME` 设为包含 `PowerFactory.exe` 的安装目录。脚本使用 PowerFactory 的内存模式，退出后不保留该会话的数据库改动。

在工程包的副本中用兼容的 Python 解释器依次运行以下脚本。构建会重新生成当前目录下的 PFD 和结果，使用普通模式运行，保留脚本中的校验。

```text
python build.py
python verify.py
python report.py
```

`model.py` 定义设备，`diagram.py` 绘制单线图，`build.py` 创建工况和时序，`verify.py` 在新内存会话中导入 PFD 并逐项复算，`report.py` 从结果生成离线页面。
