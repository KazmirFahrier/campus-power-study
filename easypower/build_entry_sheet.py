"""EasyPower data-entry sheet: every item of the model listed in EasyPower's item order, generated from
model/system.py so the EasyPower one-line is entered from the same data as the hand checks.
Writes easypower/PS-01_EasyPower_Entry.md.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import system as S  # noqa: E402

L = ["# EasyPower data-entry sheet (PS-01 model)", "",
     "Generated from model/system.py. Enter items in this order; names match the hand-check model so results compare 1:1.",
     "Portfolio study of a fictional system. Not a sealed engineering study.", ""]


def tab(header, rows):
    L.append("| " + " | ".join(header) + " |")
    L.append("|" + "---|" * len(header))
    for r in rows:
        L.append("| " + " | ".join(str(x) for x in r) + " |")
    L.append("")


u = S.UTILITY
L += ["## Utility", ""]
tab(["ID", "Bus", "3-ph MVA (max / min)", "X/R", "Note"],
    [["UTIL", u["bus"], f"{u['mva_max']:.0f} / {u['mva_min']:.0f}", u["xr"], "use the min value in S2-MIN (scenario)"]])
L += ["## Buses", ""]
tab(["Bus", "kV", "Equipment class (AF)", "Rating kA", "Description"], [list(b) for b in S.BUSES] +
    [[b, kv, "internal node", "-", "transformer secondary terminals"] for b, kv in S.INTERNAL_BUSES] +
    [[a[0] + ":N / :E", 0.48, "ATS terminals", "-", f"{a[0]} normal / emergency terminals"] for a in S.ATS])
L += ["## Cables", ""]
tab(["ID", "From", "To", "Size", "Sets", "Length ft", "R ohm/kft", "X ohm/kft", "Note"],
    [[c[0], c[1], c[2], c[3], c[4], c[5], S.CABLE_DATA[c[3]][0], S.CABLE_DATA[c[3]][1], c[6]] for c in S.CABLES])
L += ["## Transformers (delta-wye, secondary solidly grounded)", ""]
tab(["ID", "Pri bus", "Sec bus", "kVA", "kV pri", "kV sec", "%Z", "X/R", "Tap %", "Type"],
    [[t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7], S.TAPS.get(t[0], 0), t[8]] for t in S.TRANSFORMERS])
g = S.GENERATOR
L += ["## Generator", ""]
tab(["ID", "Bus", "kW", "kVA", "kV", "X\"d", "X2", "X0", "X/R", "Grounding"],
    [[g["name"], g["bus"], g["kw"], g["kva"], g["kv"], g["xd2"], g["x2"], g["x0"], g["xr"], g["grounding"]]])
L += ["## Transfer switches", ""]
tab(["ID", "Load bus", "Normal", "Emergency", "Amps", "NEC"], [list(a) for a in S.ATS])
L += ["## Motors", ""]
tab(["ID", "Bus", "hp", "FLA", "Starter", "Contributes", "Load factor", "Service"], [list(m) for m in S.MOTORS])
L += [f"Induction motor data: X\" {S.MOTOR_XD2} pu, X/R {S.MOTOR_XR}, eff {S.MOTOR_EFF}, pf {S.MOTOR_PF}, "
      f"LRC {S.MOTOR_LRC_MULT} x FLA at pf {S.MOTOR_LR_PF}.", ""]
L += ["## Loads", ""]
tab(["ID", "Bus", "kVA", "pf", "Service"], [list(x) for x in S.LOADS])
L += ["## Protective devices (pick the nearest EasyPower library model; record manufacturer and model in PS-00)", ""]
tab(["ID", "Type", "Line", "Load", "Rating A", "Settings"],
    [[d[0], d[1], d[2], d[3], d[4], ", ".join(f"{k}={v}" for k, v in d[5].items() if v is not None)] for d in S.DEVICES])
L += ["## Arc-flash relay (maintenance mode)", ""]
tab(["ID", "Locations", "Trips", "Detection s", "Breaker s"],
    [[a[0], ", ".join(a[1]), a[2], a[3], round(a[4], 3)] for a in S.ARC_FLASH_RELAYS])
L += ["## Scenarios", ""]
tab(["ID", "Description"], [[k, v["desc"]] for k, v in S.SCENARIOS.items()])
L += ["## Arc-flash options", "",
      "IEEE 1584-2018; electrode VCB; gaps, working distances and enclosure sizes per class below; 2 s maximum clearing; "
      "report the worse of full and reduced arcing current; main breakers isolated (A-15).", ""]
tab(["Class", "Electrodes", "Gap mm", "Working distance mm", "Box mm (h, w, d)"],
    [[k, v["ec"], v["gap"], v["d"], v["box"]] for k, v in S.AF_CLASS.items()])
open(os.path.join(HERE, "PS-01_EasyPower_Entry.md"), "w").write("\n".join(L))
print("written", len(L), "lines")
