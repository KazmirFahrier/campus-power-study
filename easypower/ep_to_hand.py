"""Turn the EasyPower arc-flash report exports (easypower/results/af_<scenario>.csv) into
easypower/arc_flash_easypower.csv, with the columns of calcs/out/arc_flash.csv, so the labels and the
report use the EasyPower results (README: "When EasyPower results are exported ...").

Rows: for a bus with a main, the first row EasyPower lists (load side of the main, "Including Main") is the
bus; the line side of the MSG-1 main is the T1-SEC row. Transformer secondary terminal buses that EasyPower
reports (T2-SEC, T3-SEC, TLS-SEC, TOS-SEC) are kept as their own locations. Buses with no fault current in a
scenario (de-energized) are left out. EasyPower lists "[Manual Time]" where the arc time is the 2 s cap
(IEEE 1584-2018 annex B.1.2, Max Times option) or a user time (52-M at CAMPUS-13.2, assumption A-14).

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from model import system as S  # noqa: E402

DESC = {b[0]: b[4] for b in S.BUSES}
DESC.update({"T1-SEC": "T-1 secondary terminals and MSG-1 main line side",
             "T2-SEC": "T-2 secondary terminals (line side of the DP-2 main)",
             "T3-SEC": "T-3 secondary terminals (line side of the LAB-1 main)",
             "TLS-SEC": "TX-LS secondary terminals (line side of the LS-2 main)",
             "TOS-SEC": "TX-OS secondary terminals (line side of the OSP-2 main)"})
COLS = ["scenario", "location", "description", "kv", "ibf_ka", "iarc_ka", "iarc_case", "clearing_device",
        "t_clear_s", "t_used_s (2 s cap)", "electrodes", "gap_mm", "working_dist_mm", "ie_cal_cm2", "afb_in"]


def main():
    out = []
    for sc in ("S1-MAX", "S2-MIN", "S3-GEN"):
        seen = set()
        for r in csv.DictReader(open(os.path.join(HERE, "results", f"af_{sc}.csv"), encoding="utf-8-sig")):
            bus = r["Arc Fault Bus Name"]
            if bus in seen or bus not in DESC or not r["Incident Energy (cal/cm2)"]:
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
                        "ie_cal_cm2": r["Incident Energy (cal/cm2)"], "afb_in": r["Est Arc Flash Boundary (inches)"]})
    p = os.path.join(HERE, "arc_flash_easypower.csv")
    with open(p, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    print(len(out), "rows ->", p)


if __name__ == "__main__":
    main()
