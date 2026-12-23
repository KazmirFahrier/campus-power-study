"""Compare EasyPower 2026 arc-flash report exports (one CSV per scenario) with the hand model.

Inputs: easypower/results/af_<scenario>.csv (EasyPower: Arc Flash Hazard Report > Export Report to CSV)
and calcs/out/short_circuit.csv, calcs/out/arc_flash.csv. Output: easypower/comparison.csv.
The bus fault compared is EasyPower's ANSI momentary (1/2 cycle) symmetrical current
(easypower/results/mom_<scenario>_HM.csv and _LM.csv, exported with the short circuit), the hand model's basis.
ezp_af_ibf_ka is the bolted current the arc-flash calculation used ("Integrated" option: motor and generator
contributions decay over the arc time), so it is lower than the 1/2 cycle value where clearing is slow.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def pct(a, b):
    return round(100 * (a - b) / b, 1) if a is not None and b not in (None, 0) else ""


def main():
    hand_sc = {(r["scenario"], r["bus"]): r for r in csv.DictReader(open(os.path.join(ROOT, "calcs/out/short_circuit.csv")))}
    hand_af = {(r["scenario"], r["location"]): r for r in csv.DictReader(open(os.path.join(ROOT, "calcs/out/arc_flash.csv")))}
    rows = []
    mom = {}   # EasyPower ANSI momentary (1/2 cycle) symmetrical bus fault, kA: the hand model's basis
    for sc in ("S1-MAX", "S2-MIN", "S3-GEN"):
        for part in ("HM", "LM"):
            p = os.path.join(HERE, "results", f"mom_{sc}_{part}.csv")
            if os.path.exists(p):
                lines = list(csv.reader(open(p, encoding="utf-8-sig")))[2:]
                for l in lines:
                    if len(l) > 2 and num(l[2]):
                        mom[(sc, l[0])] = round(num(l[2]) / 1000, 3)
    for sc in ("S1-MAX", "S2-MIN", "S3-GEN"):
        p = os.path.join(HERE, "results", f"af_{sc}.csv")
        if not os.path.exists(p):
            continue
        seen = set()
        for r in csv.DictReader(open(p, encoding="utf-8-sig")):
            bus = key_bus = r["Arc Fault Bus Name"]
            # with the "Both (Incl & Excl Main)" output, a bus with a main lists the load side of the main
            # first and the line side (main excluded) second
            line_side = bus in seen
            seen.add(bus)
            hs = hand_sc.get((sc, key_bus), {})
            ha = hand_af.get((sc, "T1-SEC" if (line_side and key_bus == "MSG-1") else key_bus), {}) if not (
                line_side and key_bus != "MSG-1") else {}
            e_ibf, e_ie, e_t = num(r["Bus Bolted Fault (kA)"]), num(r["Incident Energy (cal/cm2)"]), num(r["Arc Time (sec)"])
            h_ibf, h_ie, h_t = num(hs.get("i3_sym_ka") or ha.get("ibf_ka")), num(ha.get("ie_cal_cm2")), num(ha.get("t_used_s (2 s cap)"))
            e_mom = mom.get((sc, key_bus))
            rows.append({"scenario": sc, "bus": bus, "side": "line side of main" if line_side else "", "kv": r["Arc Fault Bus kV"],
                         "ezp_ibf_ka": e_mom, "hand_ibf_ka": h_ibf, "ibf_diff_pct": pct(e_mom, h_ibf),
                         "ezp_af_ibf_ka": e_ibf,
                         "ezp_device": r["Trip Device Name"], "hand_device": ha.get("clearing_device", ""),
                         "ezp_arc_time_s": e_t, "hand_time_s": h_t,
                         "ezp_ie_cal_cm2": e_ie, "hand_ie_cal_cm2": h_ie, "ie_diff_pct": pct(e_ie, h_ie),
                         "ezp_wd_in": r["Working Distance (inches)"], "ezp_afb_in": r["Est Arc Flash Boundary (inches)"],
                         "hand_afb_in": ha.get("afb_in", "")})
    out = os.path.join(HERE, "comparison.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
