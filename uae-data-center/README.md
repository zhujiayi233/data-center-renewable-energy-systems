# Data Center Grid System for UAE

**English** · [简体中文](README.zh-CN.md)　|　[Download PowerFactory 2024 project](https://github.com/zhujiayi233/data-center-renewable-energy-systems/raw/refs/heads/main/uae-data-center/Data_Center_Grid_System_for_UAE.pfd) · [Storage calculator and dispatch report](report.html) · [Case results](results/cases.csv)

This is a custom 12-bus system with four buses at 400 kV, two at 132 kV and six at 33 kV. It is not an IEEE benchmark test case.

IEEE test cases provide a common basis for teaching, validating methods and comparing results. A real grid connection study typically uses site-specific network topology, equipment parameters and operating rules. This conceptual model draws on voltage levels used in the UAE and uses assumed system data. It demonstrates the study method and cannot establish whether an actual project meets grid connection requirements.

**Two 1 GW campuses share a 400 kV ring. How much storage can reduce evening imports and still cover a grid outage?** For the assumptions below, the smallest passing candidate by installed energy is **800 MW / 2,400 MWh per campus**, or **1.6 GW / 4.8 GWh** across both. Four equal blocks allow one to be unavailable at each site. The result depends on synchronized gas generation, adequate recharge and the assumed 15-minute diesel handover.

![Grid import and state of charge under three recharge strategies](results/dispatch.svg)

This is a synthetic 50 Hz teaching model. The voltage hierarchy draws on a [Dubai Electricity and Water Authority project at the Mohammed bin Rashid Al Maktoum Solar Park](https://dewa.gov.ae/en/about-us/media-publications/latest-news/2026/7/dewas-transmission-investments). The routes, stations, ratings, weather, demand and operating targets are study assumptions. The model represents two hypothetical campuses and an upstream equivalent. It does not reproduce the UAE national grid or an actual data center.

## First run

1. Download the [PFD](Data_Center_Grid_System_for_UAE.pfd) and use **File → Import → Data** in PowerFactory 2024. Select **Activate project after import → Execute**. Confirm the project title and the **UAE - Dual Campus** diagram.
2. Under **Study Cases**, right-click **01 Noon - PV and charge → Activate**. Look for the matching bold **Operation Scenario**. Run **Calculation → Load Flow → AC Load Flow, balanced, positive sequence** with reactive limits enabled. Recalculate after every change.
3. Read left campus A and right campus B. The upper ring is 400 kV, the long middle bars are 132 kV, and the lower bars are 33 kV. Zoom in on B1–B4 for storage, GT1–GT2 for gas, DG x12 for diesel, and IT / Aux for demand. Negative battery MW means charging. Positive campus import is measured at the high-voltage ends of T1 and T2 together.
4. Compare **04 → 05** for peak reduction, **10 → 12 → 13** for grid loss and diesel support, then **14** for inadequate battery power. A successful numerical solution may violate a rating.
5. To explore storage options without a license, use **Download raw file** for [report.html](report.html) and open it locally. The sliders change energy arithmetic only. The AC trajectories remain the verified simulations.

## Per-campus design assumptions

| Component | Representation |
|---|---|
| Data center | Two 500 MW load blocks. Each has 400 MW IT at 0.99 power factor and 100 MW auxiliaries at 0.95. Total facility demand is 1 GW, equivalent PUE 1.25. |
| Solar | Three independent 300 MW AC sources with 315 MVA inverters, referred to the 132 kV bus. No-export dispatch is assumed. |
| Gas | Two synchronous equivalents scheduled at 250 MW each, each limited to 275 MW and 350 MVA. GT1 regulates 1.015 pu and becomes the island reference. GT2 supplies 80 Mvar when online. |
| Standby diesel | Twelve 50 MW blocks represented by one parallel synchronous fleet. Case 13 delivers 510 MW in total, or 42.5 MW per block. |
| BESS | Four 200 MW / 600 MWh blocks with 220 MVA converters and individual storage objects. The allowed SOC range is 10–90%, with 96% efficiency each way. |
| Transformers | Two 800 MVA grid banks at 400/132 kV, two 900 MVA storage banks and two 600 MVA banks per load block at 132/33 kV. Ratings represent equivalent banks. |
| Upstream equivalent | Two external grids with four synthetic 400 kV lines forming a ring. Line parameters are 0.025 Ω/km, 0.29 Ω/km and 0.012 µF/km with 2.4 kA rating. |

Both gas units are assumed available throughout the storage sizing duty. Generation step-up equipment is included only through terminal equivalents. Generator roles are identified by name, ratings, dispatch and descriptions. The machines use generic synchronous types without manufacturer turbine or fuel-system dynamics.

## Sizing test

The evening import target is at most 250 MW per campus from 18:00 to 22:00. Balanced AC search gives a minimum discharge of approximately **251.5 MW** with three online blocks. A 270 MW schedule leaves import around 231.5 MW. A separate 510 MW bridge covers loss of grid supply until the assumed diesel handover. These requirements are consecutive.

- Required delivered energy equals 270 × 4 + 510 × 0.25 = **1,207.5 MWh**.
- With one block out, 90% retained energy capacity, an 80 percentage-point SOC window and 96% discharge efficiency, available AC energy is 3 × 600 × 0.90 × 0.80 × 0.96 = **1,244.16 MWh**. Available power is 600 MW.
- After four hours the remaining usable energy supports 510 MW for **19.31 minutes**. A 15-minute bridge leaves 36.66 MWh, only 3.0% of the required energy. Below about 87.35% capacity retention, the selected plan fails the same energy test. Power derating and auxiliary consumption inside the battery are omitted.

| Blocks installed | Installed MW / MWh | MW with one out | Available AC MWh | Result |
|---|---:|---:|---:|---|
| 3 × 200 MW / 600 MWh | 600 / 1,800 | 400 | 829.44 | Power and energy shortfall |
| 4 × 200 MW / 500 MWh | 800 / 2,000 | 600 | 1,036.80 | Energy shortfall |
| **4 × 200 MW / 600 MWh** | **800 / 2,400** | **600** | **1,244.16** | Pass with limited margin |
| 5 × 200 MW / 500 MWh | 1,000 / 2,500 | 800 | 1,382.40 | Pass |
| 5 × 200 MW / 600 MWh | 1,000 / 3,000 | 800 | 1,658.88 | Pass |

The [candidate table](results/sizing.csv) compares discrete configurations, without cost optimization. Installed capacities in the PFD are nameplate values. Capacity retention is applied in the energy calculations. Case SOC values are rounded operating snapshots, independent of the time-series integration.

## Fifteen operating cases

| Case | Test | Main result per affected campus |
|---|---|---|
| [01](results/Case01.svg) | 900 MW PV, 500 MW gas, 400 MW charging | 1.54 MW import for losses |
| 02 | Battery at 90%, PV limited to 500 MW | 1.28 MW import |
| 03 | A drops to 150 MW solar, B remains at 900 MW | A discharges 120 MW and imports 231.4 MW |
| 04 | No solar, battery idle | 501.74 MW import |
| [05](results/Case05.svg) | Four-hour peak dispatch | 270 MW discharge reduces import to 231.50 MW |
| 06 | A loses one upstream transformer | Surviving grid bank at about 61.8% |
| 07 | One A load bank unavailable | Highest loading 85.4%, minimum voltage 0.9917 pu |
| 08 | West–A 400 kV line opens | The ring carries the transfer, highest loading 59.7% |
| 09 | A loses GT2 | A discharges 520 MW, GT1 reaches its 210 Mvar limit |
| 10 | Fourth battery block offline at both sites | 90 MW per operating block supplies the peak duty |
| [11](results/Case11.svg) | A islands and B remains grid connected | A imports zero, B imports 231.50 MW |
| [12](results/Case12.svg) | Both sites form separate islands with one battery block out each | Each supplies 510 MW from storage plus 491.70 MW from gas including losses |
| [13](results/Case13.svg) | Diesel synchronized in both islands | Each diesel fleet delivers 510 MW and battery output falls to zero |
| [14](results/Case14.svg) | A islands with only two battery blocks available | GT1 must deliver 351.54 MW against 275 MW, infeasible |
| 15 | Batteries at ceiling, full PV with no curtailment | About 398.43 MW exported per campus, violating the assumed no-export rule |

## Weather and outages

[Four daily profiles](results/day_summary.csv) use [384 quarter-hour AC solutions](results/daily.csv). A clear day uses a half-sine solar profile from 06:00 to 18:00. Haze scales it to 65%. Both campuses start at 20.56% SOC, use three available blocks and preserve the 15-minute bridge. The haze-only run finishes at 18.20% SOC. It is a single-day stress test with no terminal energy reset.

| Scenario | SOC at 18:00 | Maximum evening import | Maximum daily import | Hours above evening target |
|---|---:|---:|---:|---:|
| Clear | 90.0% | 231.5 MW | 501.7 MW | 0 |
| Haze, surplus PV only | 34.5% | 501.7 MW | 501.7 MW | 3.25 |
| Haze, top-up 15:00–18:00 | 90.0% | 231.5 MW | 795.8 MW | 0 |
| Haze, top-up 09:00–17:00 | 90.0% | 231.5 MW | 501.7 MW | 0 |

Both grid-assisted schedules add about 936.94 MWh per campus beyond solar surplus. Earlier charging avoids concentrating the extra demand near sunset. No tariff or forecast uncertainty is included.

A separate [20-branch scan](results/branches.csv) opens each line or transformer once at 270 MW discharge with all four battery blocks available. All 20 solutions stayed within the study screen. The worst branch loading was 85.38%. Bus voltages ranged from 0.9917 to 1.0200 pu. The screen checks voltages at 0.95–1.05 pu, branch loading, battery power and current, gas limits, diesel dispatch and no export. The 250 MW evening target is tracked separately. This scan does not cover every common-mode failure.

## Reproduce and interpret the study

Use a clean working copy, licensed PowerFactory 2024 and matching Windows Python. The run used Python 3.12 and PowerFactory API 24.0.2. Scripts regenerate the PFD and CSV outputs using independent in-memory sessions.

```powershell
$env:PF_HOME = 'C:\Path\To\PowerFactory 2024'
py -3.12 build.py
py -3.12 verify.py
py -3.12 sizing.py
py -3.12 report.py
```

[model.py](model.py) defines equipment. [diagram.py](diagram.py) draws the schematic. [specs.py](specs.py) defines the snapshots. [build.py](build.py) creates the project and evaluates limits. [verify.py](verify.py) reimports the PFD in a fresh session and cross-checks both sites, including intentional violations. [sizing.py](sizing.py) reconstructs the same network for time series and outages. [report.py](report.py) rebuilds the local report. See the [replay record](results/verification.txt).

**Scope.** Island cases are independent steady states. No seamless transition, UPS ride-through, black start, diesel synchronization, frequency response, fault protection, fuel security or local compliance has been demonstrated. Site studies need real load traces, cooling and battery derating, OEM controls, redundancy targets, connection agreements and local utility data.
