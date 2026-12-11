"""Run the independent hand checks (PS-06) for all scenarios and write CSV results to calcs/out/.

  short_circuit.csv   3-phase and line-to-ground bolted faults, X/R, duty vs rating
  load_flow.csv       bus voltages and branch loading
  motor_start.csv     voltage dip when the largest across-the-line motor starts
  arc_flash.csv       IEEE 1584-2018 incident energy, arc-flash boundary, clearing device

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import system as S  # noqa: E402
import network as N  # noqa: E402
import devices as D  # noqa: E402

from arcflash.ieee_1584.cubicle import Cubicle  # noqa: E402
from arcflash.ieee_1584.calculation import Calculation  # noqa: E402
from arcflash.ieee_1584.units import kV, kA, mm, sec, cal_per_sq_cm  # noqa: E402

OUT = os.path.join(HERE, "out")
EQ = {b[0]: b for b in S.BUSES}
AF_LOCATIONS = [b[0] for b in S.BUSES] + ["T1-SEC"]
AF_EQ = dict({b[0]: b[2] for b in S.BUSES}, **{"T1-SEC": "LV-SWGR"})
AF_DESC = dict({b[0]: b[4] for b in S.BUSES}, **{"T1-SEC": "MSG-1 main breaker line side (T-1 secondary)"})
UPSTREAM_CLEAR_S = 0.5   # A-14: campus source protection, assumed definite time at the campus bus
CAP_S = 2.0


def w(name, rows, header):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(header)
        cw.writerows(rows)


def short_circuit_all():
    rows = []
    res_all = {}
    for sc in S.SCENARIOS:
        net = N.Net(sc)
        res = N.short_circuit(net)
        res_all[sc] = (net, res)
        for b in [x[0] for x in S.BUSES]:
            if b not in res:
                continue
            r = res[b]
            eq = EQ[b][2]
            rating = EQ[b][3]
            mf = N.asym_factor(r["xr"], eq, r["i3_ka"], r["kv"])
            duty = r["i3_ka"] * mf
            lg = r["ilg_ka"] if r["kv"] < 1 else None
            duty_lg = lg * N.asym_factor(r["xr"], eq, lg, r["kv"]) if lg else None
            worst = max(duty, duty_lg or 0)
            rows.append([sc, b, r["kv"], round(r["i3_ka"], 2), round(lg, 2) if lg else "",
                         round(r["xr"], 2), round(mf, 3), round(worst, 2), rating,
                         round(100 * worst / rating, 1), "FAIL" if worst > rating else "ok"])
    w("short_circuit.csv", rows, ["scenario", "bus", "kv", "i3_sym_ka", "ilg_sym_ka", "xr", "mf",
                                  "duty_ka_adj", "rating_ka", "pct_of_rating", "check"])
    return res_all


def load_flow_all():
    rows, brows = [], []
    for sc in S.SCENARIOS:
        net = N.Net(sc)
        lf = N.load_flow(net)
        for b in [x[0] for x in S.BUSES]:
            if b in lf["V"]:
                v = lf["V"][b]
                rows.append([sc, b, net.kv[b], round(abs(v), 4), round(math.degrees(math.atan2(v.imag, v.real)), 2)])
        for name, fl in lf["flows"].items():
            rating = None
            kind = next(br[5] for br in net.branches if br[0] == name)
            if kind == "cable":
                cab = next(c for c in S.CABLES if c[0] == name)
                rating = S.CABLE_DATA[cab[3]][2] * cab[4]
                load_pct = 100 * fl["amps"] / rating
            elif kind == "xfmr":
                tx = next(t for t in S.TRANSFORMERS if t[0] == name)
                rating = tx[3]
                load_pct = 100 * fl["mva"] * 1000 / rating
            else:
                continue
            brows.append([sc, name, kind, fl["from"], fl["to"], round(fl["amps"], 1), round(fl["mva"] * 1000, 1),
                          round(fl["mw"] * 1000, 1), round(fl["mvar"] * 1000, 1), rating, round(load_pct, 1)])
        src = lf["source_mva"] * 1000
        brows.append([sc, "SOURCE", "source", net.source, "", "", round(abs(src), 1), round(src.real, 1),
                      round(src.imag, 1), "", round(src.real / abs(src), 3)])
    w("load_flow_buses.csv", rows, ["scenario", "bus", "kv", "v_pu", "angle_deg"])
    w("load_flow_branches.csv", brows, ["scenario", "branch", "kind", "from", "to", "amps", "kva", "kw",
                                        "kvar", "rating (A or kVA)", "loading_pct (source: pf)"])


def motor_start():
    """Locked-rotor start of the largest across-the-line motor: P-1 (75 hp) on the utility at minimum fault
    duty (S2), and SEF-1 (50 hp) on the generator (S3, generator behind X'd = 0.25 pu)."""
    rows = []
    cases = [("S2-MIN", "P-1", None), ("S3-GEN", "SEF-1", 0.25)]
    for sc, mname, xdp in cases:
        net = N.Net(sc)
        m = next(x for x in S.MOTORS if x[0] == mname)
        hp, fla = m[2], m[3]
        kv = net.kv[m[1]]
        # before the start: steady state without this motor
        net.motors = [x for x in net.motors if x[0] != mname]
        pre = N.load_flow(net)
        # source Thevenin: utility at its fault level, or generator behind transient reactance
        if sc.startswith("S3"):
            g = S.GENERATOR
            zs = N.zxr(xdp * N.SBASE / (g["kva"] / 1000.0), g["xr"])
        else:
            zs = net.utility_z
        src = net.source
        # internal EMF from the pre-start flow at the source node
        Ssrc = pre["source_mva"] / N.SBASE
        Vs = pre["V"][src]
        I_src = (Ssrc / Vs).conjugate()
        E = Vs + zs * I_src
        # locked-rotor impedance of the starting motor
        s_lr = math.sqrt(3) * kv * fla * S.MOTOR_LRC_MULT / 1000.0 / N.SBASE   # pu MVA at 1.0 pu V
        z_lr = (1.0 / s_lr) * complex(S.MOTOR_LR_PF, math.sin(math.acos(S.MOTOR_LR_PF)))
        # add an internal source node behind zs
        net.kv["EMF"] = net.kv[src]
        net.nodes.append("EMF")
        net.index["EMF"] = len(net.nodes) - 1
        net.branches.append(("ZSRC", "EMF", src, zs, None, "src"))
        post = N.load_flow(net, shunts=[(m[1], z_lr)], slack="EMF", slack_v=abs(E))
        for b in ["MSG-1", "MCC-1", "P-1", "G-1", "EDP-1", "SBP-1", "SEF-1", "LS-1", "OSP-1", "DP-1"]:
            if b in pre["V"]:
                v0, v1 = abs(pre["V"][b]), abs(post["V"][b])
                rows.append([sc, mname, hp, b, round(v0, 4), round(v1, 4), round(100 * (v0 - v1) / v0, 2)])
    w("motor_start.csv", rows, ["scenario", "motor", "hp", "bus", "v_before_pu", "v_during_pu", "dip_pct"])


def arc_flash_all(sc_all, maint=False):
    rows = []
    for sc, (net, res) in sc_all.items():
        dob = D.device_on_branch(net)
        for loc in AF_LOCATIONS:
            if loc not in res:
                continue
            r = res[loc]
            cls = S.AF_CLASS[AF_EQ[loc]]
            ibf = r["i3_ka"]
            cub = Cubicle(V_oc=r["kv"] * kV, EC=cls["ec"], G=cls["gap"] * mm, D=cls["d"] * mm,
                          height=cls["box"][0] * mm, width=cls["box"][1] * mm, depth=cls["box"][2] * mm)
            path = net.path_branches(loc)
            best = []
            for variant in ("full", "reduced"):
                calc = Calculation(cub, ibf * kA, variant)
                calc.calculate_I_arc()
                iarc = calc.I_arc.to(kA).magnitude
                ratio = iarc / ibf
                t, who = math.inf, None
                for br in path:
                    dev = dob.get(br[0])
                    if not dev:
                        continue
                    idev = r["branch_ka"][br[0]] * ratio
                    td = D.trip_time(dev, idev, maint=maint)
                    if td < t:
                        t, who = td, dev[0]
                if who is None:
                    t, who = UPSTREAM_CLEAR_S, "52-M campus main (A-14)"
                if maint:
                    for afr, locs, trips, t_det, t_brk in S.ARC_FLASH_RELAYS:
                        if loc in locs and (t_det + t_brk) < t:
                            t, who = t_det + t_brk, f"{afr} -> {trips}"
                t_used = min(t, CAP_S)
                calc.calculate_E_AFB(t_used * sec)
                e = calc.E.to(cal_per_sq_cm).magnitude
                afb = calc.AFB.to(mm).magnitude
                best.append((e, variant, iarc, t, t_used, who, afb))
            e, variant, iarc, t, t_used, who, afb = max(best)
            rows.append([sc, loc, AF_DESC[loc], r["kv"], round(ibf, 2), round(iarc, 2), variant, who,
                         round(t, 3) if t < 1e6 else "no trip", round(t_used, 3), cls["ec"], cls["gap"], cls["d"],
                         round(e, 2), round(afb / 25.4, 1)])
    name = "arc_flash_maintenance.csv" if maint else "arc_flash.csv"
    w(name, rows, ["scenario", "location", "description", "kv", "ibf_ka", "iarc_ka", "iarc_case", "clearing_device",
                   "t_clear_s", "t_used_s (2 s cap)", "electrodes", "gap_mm", "working_dist_mm", "ie_cal_cm2",
                   "afb_in"])
    return rows


if __name__ == "__main__":
    sc_all = short_circuit_all()
    load_flow_all()
    motor_start()
    arc_flash_all(sc_all)
    arc_flash_all(sc_all, maint=True)
    print("written to", OUT)
