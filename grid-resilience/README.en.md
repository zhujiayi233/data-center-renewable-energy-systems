# PV and battery grid resilience · 132 kV

[简体中文](README.md) · **English**　|　[Download the PowerFactory 2024 project](https://github.com/zhujiayi233/data-center-renewable-energy-systems/raw/refs/heads/main/grid-resilience/GridResilience_132kV.pfd) · [Offline explorer](report.html) · [Case results](results/cases.csv)

**How long can storage relieve an overload after a circuit outage?** At 100 MW of PV output, losing one export circuit raises the remaining circuit to **127.2%** of rated current. Charging the battery at 30 MW reduces loading to **87.8%**. Starting at 80% state of charge (SOC), the battery has **41 min 40 s** of headroom at that rate. At the 90% operating ceiling, PV curtailment can take over.

![Three-second RMS response and two-hour handoff comparison](results/response.svg)

The left panel shows a three-second RMS simulation. The right panel shows a separate two-hour AC study that starts with circuit A already open. Green indicates corrective dispatch. Orange indicates no response or charging that simply stops. This synthetic network is for teaching and preliminary screening. It does not establish grid-code compliance, protection settings or operating instructions.

## Run your first comparison

1. In PowerFactory 2024 select **File → Import → Data**. Choose the [PFD](GridResilience_132kV.pfd), confirm **Grid Resilience - PV BESS 132kV**, check **Activate project after import** and click **Execute**. If already imported, activate the existing copy.
2. In **Study Cases**, right-click **01 Intact - PV 100 MW** and choose **Activate**. The matching case and operation scenario appear in bold. Double-clicking a case opens its properties.
3. Open **Calculation → Load Flow** or use the double-arrow toolbar icon. Keep **AC Load Flow, balanced, positive sequence** and **Consider reactive power limits** selected. Click **Execute**. Repeat after each change of case. A converged solution can still contain violations.
4. Drag the zoom tool around the two 132 kV circuits at the upper right. The vertical label gives the length, 30 km, and the current loading in percent. The rating corresponds to 100%. Double-click the battery and open **Load Flow** to check dispatch. Negative MW means charging and positive MW means discharging.
5. Run **02 → 03 → 04 → 05**, then compare bus 5 in **07 → 08**. Use the RMS procedure below for cases **11–13**. A load flow alone does not trigger the events.

To use the interactive report without PowerFactory, save [report.html](report.html) via **Download raw file** on GitHub and open it in a browser. Switch languages and dispatch modes to inspect precomputed values. The file works offline.

## What each case tests

| Case | Operating condition | Expected result |
|---|---|---|
| [01](results/SLD_01.svg) | Both circuits in service, 100 MW PV, battery idle | 63.2% per circuit |
| [02](results/SLD_02.svg) | A open, no corrective dispatch | B overloaded at 127.2% |
| [03](results/SLD_03.svg) | A open, full PV, 30 MW charging | B at 87.8%, 69.80 MW at the point of interconnection (POI) |
| 04 | A open, 180 MWh stored, charging stops and PV remains at 100 MW | B returns to 127.2% |
| [05](results/SLD_05.svg) | Same energy ceiling, idle battery, PV capped at 70 MW | B at 87.8% |
| 06 | B open, 30 MW charging | A at 87.8%, confirming symmetry |
| [07](results/SLD_07.svg) | Line 4–5 out, storage regulates the POI, capacitor off | POI at 1.000 pu, bus 5 at 0.933 pu |
| [08](results/SLD_08.svg) | Same outage, 10 Mvar rated shunt capacitor at bus 5 | Bus 5 rises to 0.958 pu |
| 09 | Evening load at 108%, zero PV, 50 MW discharge | 31.5% per circuit, 49.90 MW at the POI |
| 10 | Both circuits in service, 100 MW PV, 30 MW charging | 43.8% per circuit, matching case 01 in the first edition |
| 11 | Delayed charging after loss of A | Peak 127.8%, 88.0% at 3 s |
| 12 | Battery at its ceiling, staged PV reduction after loss of A | PV ends at 70 MW, B at 88.0% |
| 13 | Control unavailable after loss of A | B still at 127.8% at 3 s |

The last three [load-flow rows](results/cases.csv) give **pre-event** conditions. Use the [RMS summary](results/rms_summary.csv) and [sampled trajectories](results/rms.csv) for post-event results. The case numbers are independent of the first edition. Its 06 and 07 correspond to 02 and 03 here.

## Response time and energy limits

**Seconds.** Activate 11. Open **Calculation → Simulation RMS/EMT → Initial Conditions**, choose balanced positive-sequence RMS and execute. Select **Start Simulation**, set the absolute stop time to **3 s** and execute. Initialize again after activating 12 or 13. Inspect **Events** under the same menu. Recorded channels include POI and collector voltage, A current, B loading, PV and battery active power and converter current.

- Both ends of A open at 1.0 s. Cases 11 and 12 use six 5 MW steps from 1.2 to 1.7 s, spaced 0.1 s apart. Case 11 moves battery dispatch from zero to −30 MW. Case 12 lowers PV from 100 to 70 MW. Case 13 only opens A.
- Cases 11 and 12 spend about 0.60 s above rating. In 13 the overload persists through the roughly two seconds of observation after the trip. Duration sums successive sample intervals whose starting value exceeds 100%, with millisecond-scale sampling uncertainty. RMS and static equivalents yield slightly different final values.
- The constant-power RMS models receive scheduled commands. OEM controls, detailed current regulators and relay operation are outside this test. A brief excursion does not establish whether protection would trip.

**Hours.** The [two-hour study](results/energy.csv) starts with A open and 100 MW of available solar generation. The battery holds 200 MWh, operates between 20 and 180 MWh and has 96% efficiency in each direction. At 80% SOC there is 20 MWh of headroom. Storing 28.8 MWh per hour fills it in 2,500 seconds.

| Starting SOC | Uninterrupted charging headroom | Overload if charging simply stops within the 2 h study | PV curtailed with coordinated handoff |
|---|---:|---:|---:|
| 10% | 5 h 33 min 20 s | 0 | 0 MWh |
| 50% | 2 h 46 min 40 s | 0 | 0 MWh |
| 80% | 41 min 40 s | 78 min 20 s | 39.17 MWh |
| 90% | 0 | 120 min | 60 MWh |

At 80% SOC, charging and PV output decrease together from 2,470 to 2,530 s. Collector output stays at 70 MW and SOC reaches exactly 90% at the end of the ramp. At 90% initial SOC, curtailment starts immediately. The [chronology](results/chronology.csv) uses minute intervals with one-second resolution during transfer. Power is averaged over the following interval and SOC refers to its start. Identical dispatch points reuse AC solutions. All four coordinated runs avoid renewed overload assuming perfect command tracking. The 70 MW study target is at the collector. Transformer losses leave about 69.80 MW at the POI.

## Single-branch outages and converter capability

The [full scan](results/screen.csv) contains five intact baselines and 65 single outages. Each run removes one of eleven equivalent lines or two transformers. Reactive power is fixed and the bus 5 capacitor is off. Each row lists all energized bus voltages, branch loadings, source dispatch and battery converter current. Disconnected equipment has blank fields.

| Mode | Load factor | PV / battery MW | Passed | Example constraint |
|---|---:|---:|---:|---|
| Noon | 1.00 | 100 / 0 | 5 / 13 | Loss of A or B overloads the other circuit |
| Charging | 1.00 | 100 / −30 | 7 / 13 | Loss of 9–4 takes minimum voltage to 0.884 pu |
| At SOC ceiling | 1.00 | 70 / 0 | 7 / 13 | Same net injection and voltage risk as charging |
| Evening | 1.08 | 0 / +50 | 5 / 13 | Loss of 9–4 produces low voltage and converter overcurrent |
| Night | 0.82 | 0 / −50 | 8 / 13 | Loss of 8–9 loads 5–6 to 101.3% |

- Base demand is 315 MW and 115 Mvar. The study retains the component serving bus 9. The first surviving source balances losses, and scheduled output is reallocated in proportion to the remaining weights. Redispatch after loss of a source tie is allowed. Either series transformer outage disconnects the plant and fails the screen even when the rest of the grid converges.
- A pass requires plant connectivity, all energized voltages within 0.95–1.05 pu and branch and battery converter currents at or below rating. Scheduled source limits are 10–250, 10–300 and 10–270 MW respectively with ±300 Mvar each. This current-based screen differs from the MVA metric used in the original MATLAB study.
- [Fourteen converter operating points](results/capability.csv) use zero PV, base load and both circuits online. Active power has priority. The algorithm limits reactive output to ±25 Mvar, 55 MVA and rated current using bisection when needed. A −25 Mvar request at 50 MW discharge yields approximately −15.91 Mvar. Satisfying converter limits alone does not guarantee acceptable network voltage. These are static dispatch checks.

## Inputs and reproducibility

The extended nine-bus test system has 12 buses at 345, 132 and 33 kV, operating at 50 Hz. Each export circuit is 30 km and rated 80 MVA. Transformer ratings are 180 and 125 MVA. Upstream lines use 1 km lumped equivalents without geographical meaning. [Impedance and shunt data](data/branches.csv) use a 100 MVA base.

Use Windows, a licensed PowerFactory 2024 installation and matching Python. The verified run used Python 3.12 and PowerFactory API 24.0.2. Importing the PFD alone requires no Python. Run the scripts in a separate working copy because they update exported files and results.

```powershell
$env:PF_HOME = 'C:\Path\To\PowerFactory 2024'
py -3.12 build.py
py -3.12 verify.py
py -3.12 screen.py
py -3.12 chronology.py
py -3.12 plots.py
```

[model.py](model.py) and [diagram.py](diagram.py) create the network and single-line diagram. [build.py](build.py) exports paired cases, scenarios and event sets. [verify.py](verify.py) reimports the export in a fresh in-memory session. [screen.py](screen.py) and [chronology.py](chronology.py) construct independent copies from the same inputs. Manual edits to the PFD do not propagate to these scripts. [plots.py](plots.py) regenerates the figure and offline report. See the [verification record](results/verification.txt).

A site-specific assessment needs actual topology and operating data, equipment ratings and emergency curves, OEM dynamic models, measured delays, protection coordination, short-circuit analysis and fault ride-through tests. Unbalanced faults, island operation, black start and battery degradation are outside the study.
