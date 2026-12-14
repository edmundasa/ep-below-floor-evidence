# Evidence for the Energy Pilot issue: a battery below the minimum level is treated as being at it, and "hold" never refills it (Deye / Solarman)

Collected from a real incident on **2026-12-12** (all times **UTC**). Nothing identifying is included: no addresses,
IDs, serial numbers, tokens, prices (prices are only given relative to the day's median), or location.

## Setup
- Energy Pilot **v1.10.6** (Docker, Home Assistant Container 2026.11.1), profile `solarman` (Deye), Control mode.
  The code involved is identical in v1.16.1 (latest at the time of writing), see the issue for line numbers.
- Inverter: Deye SG01HP3 (3-phase hybrid) through the Solarman integration (ha-solarman), battery: 21.3 kWh nominal LFP with its own BMS (CAN).
  Energy Pilot's learned capacity: 18.3 kWh. `battery_min_soc` = 20 %.
- Inverter side: Shutdown SOC 10 %, Low Batt SOC 10 %, grid charging globally enabled, per-program charging as written by Energy Pilot.

## Files
| File | What |
|---|---|
| `figures/fig1_below_floor_timeline.png` | The whole incident on one page: BMS level vs. program SOC written by Energy Pilot vs. its minimum, battery/grid/house power, number of programs with grid charging enabled. |
| `data/ha_5min_2026-12-12.csv` | Home Assistant history in 5-minute rows: BMS SOC, battery power (**+ = discharging**), battery voltage, grid power, house load, grid relay state, program 1 SOC target (all six are equal), number of programs with grid charging. |
| `data/inverter_setting_changes_2026-12-12.csv` | Every change of the six programs' SOC and charging select and of the grid relay, with time. |
| `data/energy_pilot_decisions_2026-12-12.csv` | Energy Pilot's own decision every 15 minutes (`decision`, `intent`, `target_pct`, SOC, powers; price only as a ratio to the median). Sign here: battery power **negative = discharging**. |
| `data/energy_pilot_settings_excerpt.json` | The relevant settings. |
| `logs/energy_pilot_log_excerpt.txt` | The only Energy Pilot log lines of the period besides routine ones. |
| `repro/repro_planner.py` + `_output_v1.16.1.txt` | `plan_battery()` gives the same plan for a battery at 10 % and at 20 % (min 20 %). |
| `repro/repro_deye_hold_order.py` + `_output_v1.16.1.txt` | What the Deye profile writes for hold/normal/charge when the battery is at 10 % and min_soc is 20 %. |

## Timeline (UTC)
| Time | Event |
|---|---|
| 10:25-10:38 | A manual System test of the battery (hold/charge/normal) changes the programs for a while and restores them. |
| 10:44:21 | Energy Pilot log: `battery: the owner's own settings written down (18)`; control starts. Programs are rewritten from here on. |
| 10:50-11:00 | Energy Pilot charges 15 % -> 24 % at about 12 kW (charge target 34 %), then switches to hold. |
| 11:00-13:45 | Hold: program SOC = current level + 1 (25, 24, 23, 22, 21), grid charging Disabled on all six programs. |
| 13:45 | Last write of the program SOC: **21** (battery 20 %). From here on the value never changes again. |
| 13:45-19:50 | `decision FREE_HOLD`, `intent hold`, `target 20`, in every 15-minute row. The battery's own power is a steady **165 W** (median of 102 five-minute means, p10 165 W, p90 176 W) while the grid carries the whole house. BMS level: 20 % (13:45) -> 19 % (15:07) -> 15 % (16:31) -> 14 % (17:46) -> 11 % (19:18). Energy Pilot never starts a grid charge, although the level is below its own 20 % for almost 5 hours (15:07-19:51). |
| 19:51:06 | The inverter opens its grid relay (island); the battery now has to carry the house (about 2 kW). BMS level 10 %. |
| 19:58:04 | Last sample; BMS level 9 %, Shutdown SOC is 10 %. The inverter shuts down, the house is without power until the grid relay closes again at 20:16. The inverter's alarm log shows `F56 BAT1_VoltLow_Fault` for it (read from its display). |

## What is and is not claimed
- The grid relay opening and the inverter's shutdown at a BMS level of 9-10 % are inverter behaviour (the same shutdown happened on two earlier evenings, with a 10 % floor, when the relay was open and the BMS showed 9-10 %) - **not** claimed to be Energy Pilot's fault.
- What is claimed: Energy Pilot kept this battery at/below its own minimum for hours, did not know it, and with the Deye profile could not have fixed it, because (a) both the planner and the order treat any level below `min_soc` as `min_soc`, and (b) `hold` and `normal` write charging **Disabled** on all six programs.
- The battery power of 165 W while idle is the inverter's own consumption. Counting it, 8.5 h are about 1.4 kWh. The BMS level fell by 15 points (about 2.7 kWh of 18.3 kWh) in the same time, so the two don't match exactly (the BMS level is not linear at the low end), but the direction and the cause (a steady discharge with nothing charging) are clear in both.
