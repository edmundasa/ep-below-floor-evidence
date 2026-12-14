"""Shows that plan_battery() cannot tell a battery below the minimum level from one exactly at it.

Usage:  python repro_planner.py /path/to/Energy-pilot/energy_pilot      (the folder that contains the energy_pilot package)
No Home Assistant needed; only the dependencies of energy_pilot.engine (aiohttp).
"""
import sys
from datetime import datetime, timedelta, timezone

sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else ".")
from energy_pilot.engine import Battery, Hour, plan_battery  # noqa: E402

tz = timezone(timedelta(hours=2))
t0 = datetime(2026, 12, 12, 21, 0, tzinfo=tz)
bat = Battery(capacity_kwh=18.3, max_charge_kw=12, max_discharge_kw=3, min_soc=20.0, efficiency=0.92, grid_charge=True)


def flat_day():
    # flat price all the time, house 1.2 kWh per hour, no sun: what 2026-12-12 afternoon/evening looked like
    return [Hour(t0 + timedelta(hours=i), 0.30, 0.0, 1.2, 0.0, 1.0) for i in range(24)]


def cheap_night():
    out = []
    for i in range(30):
        t = t0 + timedelta(hours=i)
        price = 0.60 if 17 <= t.hour < 22 else (0.22 if 0 <= t.hour < 5 else 0.30)
        out.append(Hour(t, price, 0.0, 1.2, 0.0, 1.0))
    return out


for name, hours in (("flat prices", flat_day()), ("cheap night 00-05", cheap_night())):
    print(f"\n== {name}, battery min_soc = {bat.min_soc:.0f} %, grid charging allowed")
    for soc in (10.0, 20.0):
        p = plan_battery(hours, soc, bat)
        steps = [(s.start.strftime("%H"), s.action, round(s.soc_start), round(s.soc_end)) for s in p.steps[:6]]
        print(f"  battery really at {soc:4.0f} % -> first steps {steps}  cost {p.cost}")
