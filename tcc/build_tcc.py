"""PS-03 hand-model time-current plots, settings table and selective-coordination check.

The plots use the simplified device models in calcs/devices.py and the hand-check fault currents in
calcs/out/short_circuit.csv. They are the reviewer's check of the EasyPower coordination study, which uses
the manufacturers' library curves; the EasyPower plots govern where the two differ.

Benchmarks drawn on each plot (SUCF 26-2):
  transformer through-fault damage curve (IEEE C57.12.59 dry type, simplified) and magnetizing inrush point
  cable damage curve (ICEA P-32-382 short-circuit heating, copper)
  motor starting curve (locked-rotor current for the acceleration time)
  maximum available fault current at the downstream bus

Portfolio study of a fictional system. Not a sealed engineering study.

Run:  python tcc/build_tcc.py   (writes tcc/PS-03_TCC_Hand_Model.pdf, tcc/settings.csv, tcc/coordination.csv and
tcc/coordination_ground_fault.csv)
"""
import csv
import math
import os
import sys
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "calcs"))
sys.path.insert(0, os.path.join(ROOT, "model"))
import system as S  # noqa: E402
import devices as D  # noqa: E402
import network as N  # noqa: E402

NOTE = "Portfolio study of a fictional system. Not a sealed engineering study."
DEV = {d[0]: d for d in S.DEVICES}
KV = {b[0]: b[1] for b in S.BUSES}
KV.update({b: kv for b, kv in S.INTERNAL_BUSES})
for a in S.ATS:
    KV[a[0] + ":N"] = KV[a[0] + ":E"] = 0.48
XF = {t[0]: t for t in S.TRANSFORMERS}
MOT = {m[0]: m for m in S.MOTORS}
CAB = {c[0]: c for c in S.CABLES}

# fault currents (kA, symmetrical) by scenario and bus from the hand checks
SC = {}
with open(os.path.join(ROOT, "calcs", "out", "short_circuit.csv")) as f:
    for r in csv.DictReader(f):
        SC.setdefault(r["bus"], {})[r["scenario"]] = (float(r["i3_sym_ka"]),
                                                     float(r["ilg_sym_ka"]) if r["ilg_sym_ka"] else None)

# current through each device for a fault at each bus: a motor on the faulted bus adds to the bus fault but its
# current does not pass through the devices upstream
THROUGH = {}
for _sc in S.SCENARIOS:
    _net = N.Net(_sc)
    _branch = {dev[0]: br for br, dev in D.device_on_branch(_net).items()}
    _from = {b[0]: b[1] for b in _net.branches}
    for _bus, _r in N.short_circuit(_net).items():
        for _dev, _br in _branch.items():
            THROUGH[_sc, _dev, _bus] = _r["branch_ka"][_br] * _net.kv[_from[_br]] / _r["kv"]   # kA at the bus voltage

KCMIL = {"14": 4.11, "12": 6.53, "10": 10.38, "8": 16.51, "6": 26.24, "4": 41.74, "3": 52.62, "2": 66.36,
         "1": 83.69, "1/0": 105.6, "2/0": 133.1, "3/0": 167.8, "4/0": 211.6, "250": 250, "300": 300, "350": 350,
         "500": 500, "600": 600, "MV-4/0": 211.6}

I_GRID = np.logspace(0, 5.3, 1200)   # amperes, at the plot's reference voltage


def dev_kv(name):
    return KV[DEV[name][2]]


def dev_curve(name, kv_ref, maint=False):
    """Total-clearing time of a device vs current at the plot's reference voltage."""
    k = dev_kv(name)
    t = np.array([D.trip_time(DEV[name], I * kv_ref / k / 1000.0, maint) for I in I_GRID])
    t[t > 1000] = np.nan
    return t


def fuse_melt(name, kv_ref):
    k = dev_kv(name)
    t = np.array([D.fuse_melt_time(I * kv_ref / k, DEV[name][5]) for I in I_GRID])
    t[(t > 1000) | (t < 0.01)] = np.nan
    return t


def gf_curve(name, kv_ref):
    st = DEV[name][5]
    k = dev_kv(name)
    I = I_GRID * kv_ref / k
    t = np.where(I >= st["gf_pu"], st["gf_d"] + D.STD_MARGIN, np.nan)
    return t


def xfmr_damage(name, kv_ref, source_mva=None):
    """Dry-type through-fault damage curve (IEEE C57.12.59, simplified): thermal I^2 t = 1250 (pu, s) from
    3.5 pu to the maximum through-fault current; Category II units (501 to 5,000 kVA three-phase) add the
    frequent-fault mechanical curve I^2 t = 2 Isc^2 from 70% of the maximum through-fault current."""
    _, _, _, kva, kvp, kvs, z, *_ = XF[name]
    fla = kva / (math.sqrt(3) * kv_ref)
    zt = z / 100.0
    zs = (kva / 1000.0) / source_mva if source_mva else 0.0
    isc = 1.0 / (zt + zs)
    pu = np.linspace(3.5, isc, 300)
    t = 1250.0 / pu ** 2
    cat = "I" if kva <= 500 else "II"
    if cat == "II":
        t = np.where(pu >= 0.7 * isc, 2.0 * isc ** 2 / pu ** 2, t)
    return pu * fla, t, cat, fla


def fuse_above_damage(fuse, xfmr, shift=1.0):
    """Highest current (A at the fuse) at which the fuse curve is still above the transformer's damage curve, or None.
    shift=0.58 is the damage curve moved for a secondary line-to-ground fault on a delta-wye unit."""
    I, t, _, _ = xfmr_damage(xfmr, dev_kv(fuse), S.UTILITY["mva_max"])
    bad = [i for i in range(int(I[0] * shift), int(I[-1] * shift))
           if D.fuse_time(i, DEV[fuse][5]) > np.interp(i, I * shift, t) and D.fuse_time(i, DEV[fuse][5]) < math.inf]
    return bad[-1] if bad else None


def inrush_point(name, kv_ref):
    kva = XF[name][3]
    fla = kva / (math.sqrt(3) * kv_ref)
    return 12.0 * fla, 0.1


def cable_damage(name, kv_ref, t1=75.0, t2=150.0):
    """ICEA P-32-382: (I/A)^2 t = 0.0297 log10((T2+234)/(T1+234)), A in circular mils, copper."""
    c = CAB[name]
    size, sets = c[3], c[4]
    if size.startswith("MV"):
        t1, t2 = 105.0, 250.0
    A = KCMIL[size] * 1000.0
    kv_c = KV[c[1]] if c[1] in KV else 0.48
    t = np.logspace(-2, 2, 100)
    I = sets * A * np.sqrt(0.0297 * math.log10((t2 + 234.0) / (t1 + 234.0)) / t)
    return I * kv_c / kv_ref, t, f"{sets} x {size}" + (" Cu" if not size.startswith("MV") else " Cu 15 kV")


def motor_start(name, kv_ref, mult=None, t_acc=None):
    m = MOT[name]
    fla = m[3] * KV.get(m[1], 0.48) / kv_ref
    mult = mult or S.MOTOR_LRC_MULT
    t_acc = t_acc or 5.0
    xs = [fla, fla, mult * fla, mult * fla, 1.5 * mult * fla, 1.5 * mult * fla]
    ys = [1000, t_acc, t_acc, 0.1, 0.1, 0.01]
    return xs, ys, fla


def fault_lines(ax, bus, kv_ref, scen=("S1-MAX", "S3-GEN"), color="0.35", through=None):
    """Mark the bus fault current, or with through=<device> only the part of it that passes that device."""
    for sc in scen:
        v = SC.get(bus, {}).get(sc)
        if v:
            ka = THROUGH[sc, through, bus] if through else v[0]
            I = ka * 1000.0 * KV[bus] / kv_ref
            ax.axvline(I, color=color, lw=0.8, ls=(0, (1, 2)))
            ax.text(I, 700, f" {bus} {sc} {ka:.1f} kA" + (f" through {through}" if through else ""), rotation=90,
                    va="top", ha="right", fontsize=6, color=color)


COLORS = ["#1f4e79", "#c0504d", "#4f8a10", "#8064a2", "#d18f00", "#2a9d8f", "#6b4226"]


def new_plot(title, kv_ref, subtitle):
    fig, ax = plt.subplots(figsize=(11, 8.5))
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(10, 2e5)
    ax.set_ylim(0.01, 1000)
    ax.grid(True, which="both", lw=0.3, color="0.85")
    ax.set_xlabel(f"Current in amperes at {kv_ref * 1000:.0f} V" if kv_ref < 1 else f"Current in amperes at {kv_ref} kV")
    ax.set_ylabel("Time in seconds (total clearing)")
    lines = textwrap.wrap(subtitle, 150)
    ax.set_title(title, fontsize=12, loc="left", fontweight="bold", pad=8 + 12 * len(lines))
    ax.text(0, 1.012, "\n".join(lines), transform=ax.transAxes, fontsize=8, color="0.3", va="bottom")
    fig.text(0.5, 0.015, NOTE + "  Hand-model curves (calcs/devices.py); the EasyPower library curves govern.",
             ha="center", fontsize=7, color="0.35")
    return fig, ax


def label(dev):
    d = DEV[dev]
    st = d[5]
    if d[1] == "relay":
        return f"{dev} 50/51, CT {st['ct']}:5, pickup {st['pickup_a']} A, {st['curve']} TD {st['td']}, inst {st['inst_a']} A"
    if d[1] == "fuse":
        return f"{dev} {st['e']}E fuse, total clearing"
    if d[1] == "lvpcb":
        s = f"{dev} {d[4]} A LVPCB, LTPU {st['ltpu']}, LTD {st['ltd']}, STPU {st['stpu']}x, STD {st['std']} s"
        return s + (f", INST {st['inst']}x" if st.get("inst") else ", INST off")
    if d[1] == "mccb":
        return f"{dev} {d[4]} A MCCB, thermal-magnetic, inst {st['inst_x']}x"
    if d[1] == "mcp":
        return f"{dev} {d[4]} A MCP, inst {st['inst_a']} A"
    return dev


def draw_devices(ax, devs, kv_ref, maint=()):
    for i, dv in enumerate(devs):
        c = COLORS[i % len(COLORS)]
        ax.plot(I_GRID, dev_curve(dv, kv_ref), color=c, lw=1.6, label=label(dv))
        if DEV[dv][1] == "fuse":
            ax.plot(I_GRID, fuse_melt(dv, kv_ref), color=c, lw=0.9, ls="--", label=f"{dv} minimum melt")
        if dv in maint:
            ax.plot(I_GRID, dev_curve(dv, kv_ref, maint=True), color=c, lw=1.0, ls="-.",
                    label=f"{dv} maintenance mode (ERMS {DEV[dv][5]['ermx']}x)")


def draw_xfmr(ax, name, kv_ref, source_mva=None, shifted=False):
    I, t, cat, fla = xfmr_damage(name, kv_ref, source_mva)
    ax.plot(I, t, color="k", lw=1.2, label=f"{name} damage curve, dry type Category {cat} (FLA {fla:.0f} A)")
    if shifted:
        ax.plot(I * 0.58, t, color="k", lw=0.8, ls="--", label=f"{name} damage curve x 0.58 (secondary L-G fault, delta-wye)")
    x, y = inrush_point(name, kv_ref)
    ax.plot([x], [y], marker="x", color="k", ms=8, ls="none", label=f"{name} inrush 12 x FLA at 0.1 s")


def draw_cable(ax, name, kv_ref):
    I, t, txt = cable_damage(name, kv_ref)
    ax.plot(I, t, color="#7f7f7f", lw=1.0, ls=(0, (5, 2)), label=f"{name} cable damage ({txt}, ICEA)")


def draw_motor(ax, name, kv_ref, mult=None, t_acc=None, txt=""):
    xs, ys, fla = motor_start(name, kv_ref, mult, t_acc)
    ax.plot(xs, ys, color="#2a9d8f", lw=1.0, label=f"{name} starting curve {txt}(FLA {fla:.0f} A)")


def finish(pdf, fig, ax):
    ax.legend(loc="upper right", fontsize=6.5, framealpha=0.95)
    pdf.savefig(fig)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------
# Selective coordination check (pairs in series). For each pair, the downstream device must clear
# faster than the upstream one at every current up to the maximum that passes through the downstream device for a
# fault at its load bus. An upstream fuse counts from its minimum melt. An upstream relay counts from the moment it
# decides: once it has sent the trip signal its breaker opens, so the breaker's opening time is not margin. With
# simplified single-line curves this is a screen, not a proof: an overlap in the instantaneous region of two
# molded-case breakers can still be selective by the manufacturer's tested selectivity tables, which a real study
# cites.
# ------------------------------------------------------------------------------------------------
PAIRS = [
    # upstream, downstream, fault bus for the check, scenarios, requirement
    ("52-F", "F-T1", "T1-PRI", ("S1-MAX", "S2-MIN"), "good practice"),
    ("F-T1", "MAIN-1", "MSG-1", ("S1-MAX", "S2-MIN"), "good practice"),
    ("MAIN-1", "CB-DP1", "DP-1", ("S1-MAX", "S2-MIN"), "good practice"),
    ("MAIN-1", "CB-MCC1", "MCC-1", ("S1-MAX", "S2-MIN"), "good practice"),
    ("MAIN-1", "CB-CH1", "CH-1", ("S1-MAX", "S2-MIN"), "good practice"),
    ("CB-MCC1", "CB-P1", "P-1", ("S1-MAX", "S2-MIN"), "good practice"),
    ("CB-DP1", "CB-LP3", "LP-3", ("S1-MAX", "S2-MIN"), "good practice"),
    ("CB-T2", "MAIN-DP2", "DP-2", ("S1-MAX", "S2-MIN"), "good practice"),
    ("MAIN-DP2", "CB-RP1", "RP-1", ("S1-MAX", "S2-MIN"), "good practice"),
    ("MAIN-1", "CB-LSN", "LS-1", ("S1-MAX", "S2-MIN"), "NEC 700.32"),
    ("CB-LSN", "CB-TLS", "TLS-PRI", ("S1-MAX", "S2-MIN"), "NEC 700.32"),
    ("CB-TLS", "MAIN-LS2", "LS-2", ("S1-MAX", "S2-MIN"), "NEC 700.32"),
    ("CB-G1", "CB-LSE", "LS-1", ("S3-GEN",), "NEC 700.32"),
    ("CB-LSE", "CB-TLS", "TLS-PRI", ("S3-GEN",), "NEC 700.32"),
    ("MAIN-1", "CB-SBN", "SBP-1", ("S1-MAX", "S2-MIN"), "NEC 701.32"),
    ("CB-SBN", "CB-EV1", "EV-1", ("S1-MAX", "S2-MIN"), "NEC 701.32, 620.62"),
    ("CB-SBN", "CB-SEF1", "SEF-1", ("S1-MAX", "S2-MIN"), "NEC 701.32"),
    ("CB-G1", "CB-SBE", "SBP-1", ("S3-GEN",), "NEC 701.32"),
    ("CB-SBE", "CB-EV1", "EV-1", ("S3-GEN",), "NEC 701.32, 620.62"),
    ("CB-SBE", "CB-SEF1", "SEF-1", ("S3-GEN",), "NEC 701.32"),
    ("CB-G1", "CB-OSE", "OSP-1", ("S3-GEN",), "none (Art. 702)"),
    ("CB-OSE", "CB-TOS", "TOS-PRI", ("S3-GEN",), "none (Art. 702)"),
]


# Ground-fault pairs on the 480 V system: the ground-fault element of the upstream breaker against everything the
# downstream breaker has (its phase elements, and its own ground-fault element if it has one). The delta windings of
# T-2, T-3, TX-LS and TX-OS stop a 208 V ground fault from reaching these elements. The generator side is left out:
# CB-G1 has ground-fault indication only.
GF_PAIRS = [
    ("MAIN-1", "CB-DP1", "DP-1", "good practice"),
    ("MAIN-1", "CB-MCC1", "MCC-1", "good practice"),
    ("MAIN-1", "CB-P1", "P-1", "good practice"),
    ("MAIN-1", "CB-CH1", "CH-1", "good practice"),
    ("MAIN-1", "CB-T2", "T2-PRI", "good practice"),
    ("MAIN-1", "CB-LSN", "LS-1", "NEC 700.32"),
    ("MAIN-1", "CB-TLS", "TLS-PRI", "NEC 700.32"),
    ("MAIN-1", "CB-SBN", "SBP-1", "NEC 701.32"),
    ("MAIN-1", "CB-EV1", "EV-1", "NEC 701.32, 620.62"),
    ("MAIN-1", "CB-SEF1", "SEF-1", "NEC 701.32"),
    ("MAIN-1", "CB-OSN", "OSP-1", "none (Art. 702)"),
    ("MAIN-1", "CB-TOS", "TOS-PRI", "none (Art. 702)"),
    ("CB-DP1", "CB-LP3", "LP-3", "good practice"),
    ("CB-DP1", "CB-T3", "T3-PRI", "good practice"),
]


def gf_time(name, I):
    st = DEV[name][5]
    return st["gf_d"] + D.STD_MARGIN if st.get("gf_pu") and I >= st["gf_pu"] else math.inf


def ground_fault_check():
    """Range of line-to-ground current in which the upstream ground-fault element opens first."""
    rows = []
    for up, dn, bus, req in GF_PAIRS:
        imax = max(SC[bus][s][1] for s in ("S1-MAX", "S2-MIN")) * 1000.0
        st = DEV[up][5]
        bad = [I for I in range(st["gf_pu"], int(imax) + 1, 10)
               if gf_time(up, I) <= min(gf_time(dn, I), D.trip_time(DEV[dn], I / 1000.0))]
        rows.append([up, dn, bus, req, st["gf_pu"], round(st["gf_d"] + D.STD_MARGIN, 2),
                     "yes" if DEV[dn][5].get("gf_pu") else "no", round(imax / 1000.0, 2),
                     round(bad[0] / 1000.0, 2) if bad else "", round(bad[-1] / 1000.0, 2) if bad else "",
                     f"NOT selective: {up} opens first" if bad else "selective (hand model)"])
    return rows


def coord_check():
    rows = []
    for up, dn, bus, scen, req in PAIRS:
        imax = max(THROUGH[s, dn, bus] for s in scen) * 1000.0  # A at bus kV
        kvb = KV[bus]
        Is = np.logspace(1, math.log10(imax), 600)
        worst = None
        first_bad = None
        for I in Is:
            iu = I * kvb / dev_kv(up)
            if DEV[up][1] == "fuse":
                tu = D.fuse_melt_time(iu, DEV[up][5])
            else:
                tu = D.trip_time(DEV[up], iu / 1000.0)
                if DEV[up][1] == "relay":
                    tu -= DEV[up][5]["breaker_cycles"] / 60.0
            td = D.trip_time(DEV[dn], I * kvb / dev_kv(dn) / 1000.0)
            if math.isinf(td):
                continue
            margin = tu - td
            if worst is None or margin < worst[0]:
                worst = (margin, I, tu, td)
            if first_bad is None and tu <= td:
                first_bad = I
        if first_bad is None:
            res = "selective (hand model)"
        elif DEV[up][1] == "relay" and first_bad >= DEV[up][5]["inst_a"]:
            res = f"overlap above {DEV[up][5]['inst_a'] / 1000.0:g} kA: {up}'s instantaneous element trips before {dn} clears"
        else:
            both_inst = (worst[2] <= D.PCB_INST_CLEAR + 1e-9) and (worst[3] <= D.PCB_INST_CLEAR + 1e-9)
            res = ("overlap in the instantaneous region: needs the manufacturer's selectivity table"
                   if both_inst else "NOT selective")
        rows.append([up, dn, bus, "/".join(scen), req, round(imax / 1000.0, 2),
                     round(first_bad / 1000.0, 2) if first_bad else "", round(worst[0], 3) if worst else "", res])
    return rows


def settings_rows():
    rows = []
    for d in S.DEVICES:
        name, typ, line, load, frame, st = d
        s = ", ".join(f"{k}={v}" for k, v in st.items() if v is not None)
        rows.append([name, typ, line, load, frame, s])
    return rows


def main():
    out_pdf = os.path.join(HERE, "PS-03_TCC_Hand_Model.pdf")
    gf_rows = ground_fault_check()
    with PdfPages(out_pdf) as pdf:
        # 1. Medium voltage: relay, fuse, transformer
        kv = 13.2
        lo, lo_lg = fuse_above_damage("F-T1", "T-1"), fuse_above_damage("F-T1", "T-1", 0.58)
        fig, ax = new_plot("TCC-01  13.2 kV: 52-F relay, F-T1 fuse, T-1 and MAIN-1", kv,
                           "Campus feeder 52-F (50/51) / LIS-1 150E fuses / T-1 2,000 kVA 5.75% / MSG-1 main referred to 13.2 kV. "
                           f"F-T1 is below T-1's damage curve above {lo:,} A ({lo_lg:,} A for the x 0.58 curve). The fuse curve from "
                           "396 to 691 A is a straight line between two known points and slower than the real fuse (C-20).")
        draw_devices(ax, ["52-F", "F-T1", "MAIN-1"], kv)
        draw_xfmr(ax, "T-1", kv, S.UTILITY["mva_max"], shifted=True)
        draw_cable(ax, "C-1", kv)
        fault_lines(ax, "T1-PRI", kv, ("S1-MAX", "S2-MIN"))
        fault_lines(ax, "MSG-1", kv, ("S1-MAX",), color="#c0504d", through="MAIN-1")
        finish(pdf, fig, ax)

        # 2. 480 V main and feeders
        kv = 0.48
        fig, ax = new_plot("TCC-02  480 V: MSG-1 main and feeders", kv,
                           "MAIN-1 3,000 A LSI with maintenance mode (NEC 240.87) / CB-CH1 / CB-MCC1 / CB-DP1 / F-T1 referred to 480 V")
        draw_devices(ax, ["F-T1", "MAIN-1", "CB-DP1", "CB-MCC1", "CB-CH1"], kv, maint=("MAIN-1",))
        draw_xfmr(ax, "T-1", kv, S.UTILITY["mva_max"])
        draw_cable(ax, "C-DP1", kv)
        fault_lines(ax, "MSG-1", kv, ("S1-MAX", "S2-MIN"))
        finish(pdf, fig, ax)

        # 3. Motor branch
        fig, ax = new_plot("TCC-03  Motor branch: MCC-1 feeder and 75 hp pump P-1", kv,
                           "CB-MCC1 800 A LSI / CB-P1 150 A MCP / P-1 75 hp across the line, 5 s acceleration (assumed)")
        draw_devices(ax, ["CB-MCC1", "CB-P1"], kv)
        draw_motor(ax, "P-1", kv, txt="6 x FLA for 5 s, 1.5 x asymmetry ")
        fla = MOT["P-1"][3]
        Iol = np.logspace(math.log10(1.15 * fla), math.log10(20 * fla), 100)
        ax.plot(Iol, 10.0 * (36 - 1.15 ** 2) / ((Iol / fla) ** 2 - 1.15 ** 2), color="#d18f00", lw=1.2,
                label="P-1 overload relay, Class 10 at 115% FLA (typical)")
        draw_cable(ax, "C-P1", kv)
        fault_lines(ax, "P-1", kv, ("S1-MAX", "S2-MIN"))
        finish(pdf, fig, ax)

        # 4. Chiller
        fig, ax = new_plot("TCC-04  Chiller CH-1 feeder", kv,
                           "CB-CH1 600 A LSI / CH-1 300 hp with soft starter, 3.5 x FLA for 15 s (assumed) / C-CH1 2 sets 4/0")
        draw_devices(ax, ["MAIN-1", "CB-CH1"], kv)
        draw_motor(ax, "CH-1", kv, mult=3.5, t_acc=15.0, txt="soft start 3.5 x FLA for 15 s ")
        draw_cable(ax, "C-CH1", kv)
        fault_lines(ax, "CH-1", kv, ("S1-MAX", "S2-MIN"))
        finish(pdf, fig, ax)

        # 5. 208 V branch through T-2
        kv = 0.208
        fig, ax = new_plot("TCC-05  208 V branch: T-2 and DP-2", kv,
                           "CB-T2 500 A (480 V side, referred to 208 V) / T-2 300 kVA / MAIN-DP2 1,000 A / CB-RP1 225 A")
        draw_devices(ax, ["CB-T2", "MAIN-DP2", "CB-RP1"], kv)
        draw_xfmr(ax, "T-2", kv, shifted=True)
        draw_cable(ax, "C-RP1", kv)
        fault_lines(ax, "DP-2", kv, ("S1-MAX", "S2-MIN"))
        fault_lines(ax, "RP-1", kv, ("S1-MAX",), color="#c0504d")
        finish(pdf, fig, ax)

        # 6. DP-1 and lab transformer
        kv = 0.48
        fig, ax = new_plot("TCC-06  DP-1 feeders: lighting panel and T-3", kv,
                           "CB-DP1 1,200 A LSI (maintenance mode) / CB-LP3 225 A / CB-T3 175 A / T-3 112.5 kVA / MAIN-LAB1 referred to 480 V")
        draw_devices(ax, ["CB-DP1", "CB-LP3", "CB-T3", "MAIN-LAB1"], kv, maint=("CB-DP1",))
        draw_xfmr(ax, "T-3", kv)
        draw_cable(ax, "C-LP3", kv)
        fault_lines(ax, "DP-1", kv, ("S1-MAX",))
        fault_lines(ax, "T3-PRI", kv, ("S1-MAX",), color="#c0504d")
        finish(pdf, fig, ax)

        # 7. Generator path
        fig, ax = new_plot("TCC-07  Generator path: G-1, EDP-1, ATS-SB and SEF-1", kv,
                           "CB-G1 800 A LSI / CB-SBE 400 A / CB-SEF1 150 A / SEF-1 50 hp across the line on the generator (8 s, assumed)")
        draw_devices(ax, ["CB-G1", "CB-SBE", "CB-SEF1", "CB-EV1"], kv)
        draw_motor(ax, "SEF-1", kv, t_acc=8.0, txt="6 x FLA for 8 s ")
        g = S.GENERATOR
        gfla = g["kva"] / (math.sqrt(3) * g["kv"])
        ax.axvline(gfla, color="#6b4226", lw=0.8, ls="--")
        ax.text(gfla, 0.012, f" G-1 FLA {gfla:.0f} A", rotation=90, fontsize=6, color="#6b4226", va="bottom")
        ax.plot([3 * gfla], [10.0], marker="o", color="#6b4226", ls="none",
                label="G-1 sustained short circuit with excitation support, 300% for 10 s (typical PMG)")
        # generator decrement (SUCF benchmark): typical constants, X"d 0.15, X'd 0.25, T"d 0.015 s, T'd 0.5 s,
        # sustained 300% with PMG excitation support; a real study uses the vendor's decrement curve
        tt = np.logspace(-2, 1, 200)
        i2, i1, iss = 1 / 0.15, 1 / 0.25, 3.0
        idec = ((i2 - i1) * np.exp(-tt / 0.015) + (i1 - iss) * np.exp(-tt / 0.5) + iss) * gfla
        ax.plot(idec, tt, color="#6b4226", lw=1.2, ls="-.",
                label="G-1 decrement curve, 3-phase fault at terminals (typical constants, A-6)")
        draw_cable(ax, "C-G1", kv)
        fault_lines(ax, "G-1", kv, ("S3-GEN",))
        fault_lines(ax, "SBP-1", kv, ("S3-GEN",), color="#c0504d")
        finish(pdf, fig, ax)

        # 8. Emergency (Article 700) path
        fig, ax = new_plot("TCC-08  Emergency system (NEC 700.32): ATS-LS normal and emergency feeders", kv,
                           "MAIN-1 / CB-LSN 150 A (normal) / CB-G1 / CB-LSE 150 A (emergency) / CB-TLS 45 A / MAIN-LS2 100 A (referred to 480 V)")
        draw_devices(ax, ["MAIN-1", "CB-G1", "CB-LSN", "CB-LSE", "CB-TLS", "MAIN-LS2"], kv)
        draw_xfmr(ax, "TX-LS", kv)
        fault_lines(ax, "LS-1", kv, ("S1-MAX", "S3-GEN"))
        finish(pdf, fig, ax)

        # 9. Optional standby
        fig, ax = new_plot("TCC-09  Optional standby (Art. 702): ATS-OS and the lab-freezer panel", kv,
                           "CB-G1 / CB-OSE 400 A / CB-TOS 125 A / TX-OS 75 kVA / MAIN-OSP2 225 A (referred to 480 V)")
        draw_devices(ax, ["CB-G1", "CB-OSE", "CB-TOS", "MAIN-OSP2"], kv)
        draw_xfmr(ax, "TX-OS", kv)
        fault_lines(ax, "OSP-1", kv, ("S3-GEN",))
        finish(pdf, fig, ax)

        # 10. Ground fault
        fig, ax = new_plot("TCC-10  480 V ground fault: MAIN-1, CB-DP1 and a feeder without ground-fault protection", kv,
                           "MAIN-1 GF 1,200 A at 0.3 s (NEC 230.95: 1,200 A max, 1 s at 3,000 A) / CB-DP1 GF (not required by NEC 215.10 Ex. 2; added so a DP-1 ground fault does not open the main) / largest feeder MCCB phase element")
        ax.plot(I_GRID, gf_curve("MAIN-1", kv), color=COLORS[0], lw=1.6, label="MAIN-1 ground fault, 1,200 A, 0.30 s band")
        if DEV["CB-DP1"][5].get("gf_pu"):
            ax.plot(I_GRID, gf_curve("CB-DP1", kv), color=COLORS[1], lw=1.6,
                    label=f"CB-DP1 ground fault, {DEV['CB-DP1'][5]['gf_pu']} A, {DEV['CB-DP1'][5]['gf_d']:.2f} s band")
        ax.plot(I_GRID, dev_curve("CB-LP3", kv), color=COLORS[2], lw=1.2, label=label("CB-LP3") + " (phase element)")
        ax.plot(I_GRID, dev_curve("CB-SBN", kv), color=COLORS[3], lw=1.2, label=label("CB-SBN") + " (phase element)")
        sbn = next(r for r in gf_rows if r[1] == "CB-SBN")
        ax.axvspan(sbn[8] * 1000, sbn[9] * 1000, color="#c0504d", alpha=0.12, lw=0,
                   label=f"MAIN-1 opens before CB-SBN: ground faults of {sbn[8]:.1f} to {sbn[9]:.1f} kA (review comment C-16)")
        ax.plot([1200, 3000, 3000], [1000, 1.0, 0.01], color="r", lw=0.8, ls="--",
                label="NEC 230.95(A) limit: 1,200 A max setting, 1 s max at 3,000 A")
        fault_lines(ax, "MSG-1", kv, ("S1-MAX", "S2-MIN"))
        finish(pdf, fig, ax)

    with open(os.path.join(HERE, "settings.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["device", "type", "line_bus", "load_bus", "rating_a", "settings (hand model)"])
        cw.writerows(settings_rows())
    rows = coord_check()
    with open(os.path.join(HERE, "coordination.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["upstream", "downstream", "fault_bus", "scenarios", "requirement", "max_through_ka",
                     "first_overlap_ka", "min_margin_s", "result"])
        cw.writerows(rows)
    with open(os.path.join(HERE, "coordination_ground_fault.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["upstream", "downstream", "fault_bus", "requirement", "upstream_gf_pickup_a", "upstream_gf_clear_s",
                     "downstream_has_gf", "max_lg_fault_ka", "overlap_from_ka", "overlap_to_ka", "result"])
        cw.writerows(gf_rows)
    for r in rows + gf_rows:
        print(*r, sep=", ")


if __name__ == "__main__":
    main()
