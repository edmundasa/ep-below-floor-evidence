"""What the Deye (Solarman) profile writes for 'hold' and 'normal' when the battery is at 10 % and min_soc is 20 %.

Usage:  python repro_deye_hold_order.py /path/to/Energy-pilot/energy_pilot
control.py (the order's ctx) uses  soc = round(max(real SOC, min_soc))  - reproduced here as `clamped`.
"""
import sys

sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else ".")
from energy_pilot import adapters  # noqa: E402

entities = ["select.inverter_time_of_use", "switch.inverter_battery_grid_charging"] \
    + [f"number.inverter_program_{n}_soc" for n in range(1, 7)] + [f"select.inverter_program_{n}_charging" for n in range(1, 7)]
real_soc, min_soc = 10, 20
clamped = round(max(real_soc, min_soc))  # control.py: "soc": round(max(f["soc"] or bat.min_soc, bat.min_soc))
ctx = {"min_soc": min_soc, "soc": clamped, "target": 34, "rate": 50, "power_w": 6000, "charge_a": 10, "grid_charge": True}
prof = adapters.PROFILES["solarman"]
print(f"real battery level {real_soc} %, min_soc {min_soc} %, ctx soc after clamp = {clamped}")
for intent in ("hold", "normal", "charge"):
    calls = adapters.resolve(prof[intent], entities, ctx)
    soc = sorted({c["data"].get("value") for c in calls if c["data"]["entity_id"].startswith("number.inverter_program_")})
    chg = sorted({c["data"].get("option") for c in calls if c["data"]["entity_id"].startswith("select.inverter_program_")})
    print(f"  {intent:7s}: program SOC {soc}, program charging {chg}")
