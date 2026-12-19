# Grid connection of a 100 MW solar plant and a 50 MW / 200 MWh battery

**[Data Center Grid System for UAE](uae-data-center/README.md)** · [中文](uae-data-center/README.zh-CN.md) · [Storage calculator](uae-data-center/report.html)

This separate PowerFactory study models two 1 GW campuses with solar, gas generation, diesel backup and battery storage. Compare 15 operating cases, 20 single-branch outages and four daily profiles on a synthetic 400/132/33 kV network.

[简体中文](README.md) · **[Grid Resilience in PowerFactory · English](grid-resilience/README.en.md)** · [中文版](grid-resilience/README.md)

The new [PowerFactory study](grid-resilience/) covers 13 cases, three RMS runs and 65 single-branch contingencies. At 80% initial SOC, charging at 30 MW relieves the overload for 41 min 40 s. The study tests PV curtailment at the energy ceiling and a failure to respond.

## Original MATLAB study

**MATLAB feasibility study · 132 kV point of interconnection · Synthetic data**

## Engineering question

Can the plant keep the remaining 132 kV circuit within its rating after a single circuit outage, and how much solar energy can the battery recover under a shared export cap?

**Finding.** A 70 MW limit at the 33 kV collector kept the remaining circuit at 87.4% of its rating in the noon test. Storage recovered 116.0 MWh of net export on the clear day compared with applying the same limit without a battery. A separate upstream voltage problem and two transformer outage cases remain unresolved.

## Study design

The model extends the [MATPOWER 6.0 nine-bus test case](https://matpower.org/docs/ref/matpower6.0/case9.html) at bus 9. An assumed 180 MVA grid transformer feeds two identical 30 km, 80 MVA circuits. Bus 11 is the 132 kV point of interconnection (POI). A 125 MVA transformer connects the POI to the 33 kV collector at bus 12. The extended case uses generator setpoints of 1.03, 1.02 and 1.02 pu.

A polar Newton–Raphson solver computes balanced AC power flow at five-minute intervals. The two daily profiles and four operating strategies give 2,304 operating points. The battery charges only from solar output above the cap. Its state of charge (SOC) starts and ends at 10%, with an upper limit of 90%. Each conversion direction is 96% efficient. Discharge is uniform between 18:00 and 22:00.

![Solar availability, net export, battery power and SOC](figures/dispatch.png)

## Energy balance

The table compares the same 70 MW collector limit with and without storage. The battery operates at zero reactive power for this comparison. The POI meter includes plant transformer losses.

| Daily result | Clear sky | Passing clouds |
|---|---:|---:|
| Available solar energy, MWh | 716.7 | 598.4 |
| Curtailment without storage, MWh | 126.0 | 63.0 |
| Curtailment with storage, MWh | 0.0 | 0.0 |
| Battery AC discharge, MWh | 116.1 | 58.1 |
| Peak SOC | 70.5% | 40.2% |
| Net POI export without storage, MWh | 589.2 | 534.2 |
| Net POI export with storage, MWh | 705.2 | 592.2 |
| **Additional net POI export, MWh** | **116.0** | **58.0** |

On the clear day the battery charged at up to 30 MW and discharged at an average of 29.0 MW for four hours. The 200 MWh nameplate provides 160 MWh of usable stored energy over the assumed SOC range. At 96% discharge efficiency this delivers up to 153.6 MWh AC per full cycle. A separate run with a 60 MW cap reached this limit and still curtailed 19.6 MWh. The two synthetic days cannot establish an economic optimum for battery sizing.

## Single outages and voltage support

The screen uses 315 MW grid demand, 100 MW available solar power and 13 individual branch outages. It checks plant connectivity, generator limits, apparent power at both ends of every in-service branch and bus voltages between 0.95 and 1.05 pu. Surviving conventional generators share net demand in fixed proportions, with the slack unit covering losses.

| Outage | Calculated response | Implication |
|---|---|---|
| Either 132 kV circuit | Remaining circuit loading fell from 125.0% at unrestricted output to 87.4% at the cap. | Capping alone relieved the overload. Storage recovered curtailed energy. |
| Grid branch 9–4 | The 55 MVA battery converter injected its 25 MVAr limit. POI voltage rose from 0.887 to 0.988 pu. | Reactive support brought all online buses inside the screening band in this case. |
| Grid branch 4–5 | Bus 5 fell to 0.933 pu even with the POI regulated at 1.000 pu. | Local compensation merits further study. |
| Either transformer | The plant lost its only path to the grid. | The parallel circuits provide redundancy only between buses 10 and 11. |

With shifting and voltage support, **10 of 13** outage cases passed. A separate sensitivity test added a fixed shunt rated 10 MVAr at 1 pu to bus 5. It raised that bus to 0.958 pu during the 4–5 outage. The highest voltage in a separate 82% load, zero solar case was 1.033 pu. Neither the shunt nor any transformer redundancy is included in the reported pass count.

![Thermal loading, voltage sensitivity and local compensation](figures/network.png)

## Verification and limits

An independent Gauss–Seidel iteration on the original nine-bus network agreed with the Newton solver to within 1.2 × 10⁻¹¹ pu in complex voltage. Maximum active power imbalance across the daily and outage results was below 5 × 10⁻⁹ MW. These checks address numerical consistency. The added plant and grid equipment use assumed data.

The grid-only three-phase fault estimates at nominal voltage were 1.678 kA with both circuits and 1.489 kA with one circuit. This simplified positive-sequence calculation neglects inverter current, loads and line charging. It is unsuitable for equipment duty or relay settings. The load sweep measures static voltage sensitivity. Dynamic stability, fault ride-through and grid-code compliance require dedicated studies with verified utility and vendor models.

To reproduce the results, run `out = run_study;` in MATLAB from this folder. See [summary](results/summary.csv), [outage cases](results/outages.csv), [limit sensitivity](results/limit_sweep.csv) and [numerical checks](results/checks.json).
