"""Write one EasyPower .dez per operating scenario in model/system.py (S1-MAX, S2-MIN, S3-GEN).

The scenarios are kept as separate one-line files instead of Scenario Manager entries: the switching and
source changes are few, and a file per case can be checked and rerun by script. Each file also gets the
utility X/R from system.py (the import leaves EasyPower's typical 150). Usage:
    python easypower/make_scenarios.py base.dez out_dir
Open each file in EasyPower and save it once, so EasyPower recomputes the per-unit values.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))

from dez import Dez, fhex  # noqa: E402
from model import system as S  # noqa: E402

BASE_MVA = 10.0


def utility(d, mva, xr, on):
    u = d.of_type("Utility")[0]
    z = BASE_MVA / mva
    r = z / math.sqrt(1 + xr * xr)
    for k, v in dict(r_3phase_mva=mva, r_slg_mva=mva, r_3phase_x_r_ratio=xr, r_slg_x_r_ratio=xr,
                     r_r1_pu=r, r_x1_pu=r * xr, r_r0_pu=r, r_x0_pu=r * xr).items():
        d.set(u, k, fhex(v))
    d.set(u, "c_status", "1" if on else "0")


def arc_flash_basis(d):
    """Match the hand calculation's basis: working distance by equipment class (system.AF_CLASS), and at the
    campus 13.2 kV bus the 0.5 s clearing of the campus main 52-M (assumption A-14), which is not modelled."""
    for name, kv, eq, rating, desc in S.BUSES:
        try:
            b = d.find("Bus", name)
        except KeyError:
            continue
        d.set(b, "c_afh_wk_user", "1")
        d.set(b, "r_afh_wk_user", fhex(round(S.AF_CLASS[eq]["d"] / 25.4, 1)))
    b = d.find("Bus", "CAMPUS-13.2")
    d.set(b, "c_afh_time_opt", "1")                  # user-defined time
    d.set(b, "s_afh_dev1", "52-M (A-14)")
    d.set(b, "r_afh_time1", fhex(0.5))


def main(src, out_dir):
    u = S.UTILITY
    for name, sc in S.SCENARIOS.items():
        d = Dez(src)
        mva = u["mva_min"] if sc["utility"] == "min" else u["mva_max"]
        utility(d, mva, u["xr"], sc["utility"] is not None)
        g = d.of_type("Generator")[0]
        d.set(g, "c_status", "1" if sc["gen"] else "0")
        # Type SYN-SPA (salient pole with amortisseur, code 65): a standby genset has damper windings, so ANSI
        # momentary uses X"d. The import's SYN-SP (69) made EasyPower use 0.75 X'd instead (review comment C-15).
        d.set(g, "c_type", "65")
        for m in d.of_type("Motor"):
            d.set(m, "c_status", "0" if m["name"].removeprefix("M-") in sc["motors_off"] else "1")
        for ats, *_ in S.ATS:
            d.set(d.find("Switch", ats + "-N"), "c_normal_state", "1" if sc["ats"] == "N" else "0")
            d.set(d.find("Switch", ats + "-E"), "c_normal_state", "1" if sc["ats"] == "E" else "0")
        arc_flash_basis(d)
        path = os.path.join(out_dir, f"campus_{name}.dez")
        d.save(path)
        print(name, "->", path, "|", sc["desc"])


if __name__ == "__main__":
    main(*sys.argv[1:3])
