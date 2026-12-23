"""Turn the EasyPower arc-flash report exports (easypower/results/af_<scenario>.csv) into
easypower/arc_flash_easypower.csv, with the columns of calcs/out/arc_flash.csv, so the labels and the
report use the EasyPower results (README: "When EasyPower results are exported ...").

Rows: for a bus with a main, the first row EasyPower lists (load side of the main, "Including Main") is the
bus; the line side of the MSG-1 main is the T1-SEC row. The source terminals (system.SOURCE_TERMINALS: transformer
secondaries and the generator terminals) are kept as their own locations. The line-side nodes of the panel mains
(<panel>-LS) are not listed on their own: the source terminals ahead of them are the same circuit, 10 to 20 ft
away, and have the higher energy, which is checked here. Buses with no fault current in a scenario (de-energized)
are left out. Any other EasyPower bus that this script does not know is printed as a warning, so that a location
cannot disappear from the labels unnoticed. EasyPower lists "[Manual Time]" where the arc time is the 2 s cap
(IEEE 1584-2018 6.9.1, Max Times option) or a user time (52-M at CAMPUS-13.2, assumption A-14).

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from model import system as S  # noqa: E402

DESC = {**{b[0]: b[4] for b in S.BUSES}, **{t[0]: t[3] for t in S.SOURCE_TERMINALS}}
LINE_SIDE = {f"{t[4]}-LS": t[0] for t in S.SOURCE_TERMINALS}   # EasyPower line-side node -> its source terminals
COLS = ["scenario", "location", "description", "kv", "ibf_ka", "iarc_ka", "iarc_case", "clearing_device",
        "t_clear_s", "t_used_s (2 s cap)", "electrodes", "gap_mm", "working_dist_mm", "ie_cal_cm2", "afb_in"]


def main():
    out = []
    warnings = []
    for sc in ("S1-MAX", "S2-MIN", "S3-GEN"):
        seen = set()
        line_side = {}
        for r in csv.DictReader(open(os.path.join(HERE, "results", f"af_{sc}.csv"), encoding="utf-8-sig")):
            bus = r["Arc Fault Bus Name"]
            energy = r["Incident Energy (cal/cm2)"]
            if bus in seen or bus not in DESC or not energy:
                if bus in LINE_SIDE and energy:
                    line_side[LINE_SIDE[bus]] = float(energy)
                elif bus not in DESC and energy:
                    warnings.append(f"{sc} {bus} ({energy} cal/cm2) is not in model/system.py and gets no label")
                seen.add(bus)
                continue
            seen.add(bus)
            dev = r["Trip Device Name"]
            if dev == "[Manual Time]":
                dev = "52-M campus main (A-14)" if bus == "CAMPUS-13.2" else "none within 2 s (2 s cap)"
            elif r["Trip Device Function"]:
                dev += f" ({r['Trip Device Function']})"
            t = float(r["Arc Time (sec)"])
            out.append({"scenario": sc, "location": bus, "description": DESC[bus], "kv": r["Arc Fault Bus kV"],
                        "ibf_ka": r["Bus Bolted Fault (kA)"], "iarc_ka": r["Bus Arc Fault (kA)"],
                        "iarc_case": "EasyPower", "clearing_device": dev, "t_clear_s": t,
                        "t_used_s (2 s cap)": min(t, 2.0), "electrodes": r["Electrode Configuration"],
                        "gap_mm": r["Electrode Gap (mm)"],
                        "working_dist_mm": round(float(r["Working Distance (inches)"]) * 25.4, 1),
                        "ie_cal_cm2": energy, "afb_in": r["Est Arc Flash Boundary (inches)"]})
        kept = {r["location"]: float(r["ie_cal_cm2"]) for r in out if r["scenario"] == sc}
        for loc, e in line_side.items():
            if e > kept.get(loc, 0.0):
                warnings.append(f"{sc} line side of the main behind {loc} is {e} cal/cm2, above the {loc} value")
    p = os.path.join(HERE, "arc_flash_easypower.csv")
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    print(len(out), "rows ->", p)
    for msg in warnings:
        print("WARNING:", msg)


if __name__ == "__main__":
    main()
