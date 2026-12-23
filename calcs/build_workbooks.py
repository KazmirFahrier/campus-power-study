"""Build PS-00 (data book) and PS-06 (hand-check workbook) as .xlsx from model/system.py and the
check results in calcs/out/. The hand-check sheets use live Excel formulas so a reviewer can follow them.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import math
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import system as S  # noqa: E402

NOTE = "Portfolio study of a fictional system. Not a sealed engineering study."
HEAD = Font(bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="1F4E79")
INPUT = PatternFill("solid", fgColor="FFF2CC")
BOLD = Font(bold=True)



def ep_mom(scenario, bus):
    """EasyPower ANSI momentary symmetrical kA from easypower/results, or None before the EasyPower runs."""
    for part in ("HM", "LM"):
        path = os.path.join(HERE, "..", "easypower", "results", f"mom_{scenario}_{part}.csv")
        if os.path.exists(path):
            for l in list(csv.reader(open(path, encoding="utf-8-sig")))[2:]:
                if l and l[0] == bus:
                    return round(float(l[2]) / 1000, 3)
    return None


def ep_af(scenario, loc):
    path = os.path.join(HERE, "..", "easypower", "arc_flash_easypower.csv")
    if os.path.exists(path):
        for r in csv.DictReader(open(path)):
            if r["scenario"] == scenario and r["location"] == loc:
                return float(r["ie_cal_cm2"])
    return None

def sheet(wb, title, header, rows, widths=None, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = title
    ws.append([NOTE])
    ws["A1"].font = Font(italic=True, color="C00000")
    ws.append([])
    ws.append(header)
    for c in range(1, len(header) + 1):
        cell = ws.cell(row=3, column=c)
        cell.font = HEAD
        cell.fill = FILL
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for r in rows:
        ws.append(list(r))
    for i, wdt in enumerate(widths or [], start=1):
        ws.column_dimensions[get_column_letter(i)].width = wdt
    ws.freeze_panes = "A4"
    return ws


def read_csv(name):
    with open(os.path.join(HERE, "out", name)) as f:
        return list(csv.DictReader(f))


def data_book(path):
    wb = Workbook()
    sheet(wb, "Read me", ["Item", "Content"], [
        ("Document", "PS-00 Data book: every input to the study with its source"),
        ("System", "Fictional four-storey campus science building, upstate New York; campus 13.2 kV to 480Y/277 V and 208Y/120 V"),
        ("Generated from", "model/system.py (single source of truth); regenerate with calcs/build_workbooks.py"),
        ("Codes", "2025 Uniform Code of NYS (site outside NYC) with the NEC edition it references; NFPA 70E-2027; IEEE 1584-2018"),
        ("Status", "Inputs for EasyPower data entry. The Devices sheet identifies library selections still pending."),
    ], [18, 110], first=True)
    sheet(wb, "Assumptions", ["No.", "Assumption"], [(a.split(" ", 1)[0], a.split(" ", 1)[1]) for a in S.ASSUMPTIONS]
          ,
          [8, 140])
    sheet(wb, "Sources", ["Key", "Source"], list(S.SOURCES.items()), [14, 140])
    sheet(wb, "Buses", ["Bus", "kV", "Equipment class", "SC rating (kA)", "Description"],
          [(b[0], b[1], b[2], b[3], b[4]) for b in S.BUSES], [14, 8, 14, 14, 70])
    u = S.UTILITY
    sheet(wb, "Utility", ["Item", "Value", "Source"], [
        ("Bus", u["bus"], ""), ("3-phase fault duty, maximum (MVA)", u["mva_max"], "PLAN"),
        ("3-phase fault duty, minimum (MVA)", u["mva_min"], "PLAN"), ("X/R", u["xr"], "ASSUME (A-2)"),
        ("Equivalent current at 13.2 kV, max (kA)", round(u["mva_max"] / (math.sqrt(3) * 13.2), 2), "calculated"),
        ("Equivalent current at 13.2 kV, min (kA)", round(u["mva_min"] / (math.sqrt(3) * 13.2), 2), "calculated"),
    ], [40, 14, 30])
    rows = []
    for name, f, t, size, sets, L, note in S.CABLES:
        r, x, amp = S.CABLE_DATA[size]
        rows.append((name, f, t, size, sets, L, r, x, amp * sets, round(r * L / 1000 / sets, 5),
                     round(x * L / 1000 / sets, 5), "SW-MV" if size.startswith("MV") else "NEC-T9, NEC-310.16", note))
    sheet(wb, "Cables", ["Cable", "From", "To", "Size (Cu)", "Sets", "Length (ft)", "R (ohm/kft)", "X (ohm/kft)",
                         "Ampacity (A)", "R total (ohm)", "X total (ohm)", "Source", "Note"], rows,
          [9, 13, 11, 9, 6, 9, 10, 10, 10, 11, 11, 18, 36])
    rows = []
    for name, p, s, kva, kvp, kvs, z, xr, typ, src in S.TRANSFORMERS:
        fla_p = kva / (math.sqrt(3) * kvp)
        fla_s = kva / (math.sqrt(3) * kvs)
        rows.append((name, p, s, kva, kvp, kvs, z, xr, S.TAPS.get(name, 0.0), round(fla_p, 1), round(fla_s, 1),
                     round(fla_s / (z / 100) / 1000, 2), "Dyn1, secondary solidly grounded", typ, src))
    sheet(wb, "Transformers", ["Name", "Primary bus", "Secondary bus", "kVA", "kV pri", "kV sec", "Z %", "X/R",
                               "Tap %", "FLA pri (A)", "FLA sec (A)", "Infinite-bus sec fault (kA)", "Connection",
                               "Type", "Source"], rows, [8, 10, 10, 8, 7, 7, 6, 6, 6, 9, 9, 12, 24, 18, 26])
    g = S.GENERATOR
    sheet(wb, "Generator", ["Item", "Value", "Source"], [
        ("Name / bus", f"{g['name']} / {g['bus']}", ""), ("kW / kVA", f"{g['kw']} / {g['kva']}", "PLAN"),
        ("kV", g["kv"], "PLAN"), ("X\"d (pu)", g["xd2"], "GEN-TYP"), ("X2 (pu)", g["x2"], "GEN-TYP"),
        ("X0 (pu)", g["x0"], "GEN-TYP"), ("X/R", g["xr"], "GEN-TYP"), ("X'd for motor starting (pu)", 0.25, "GEN-TYP"),
        ("Grounding", g["grounding"], "ASSUME"),
        ("Rated current (A)", round(g["kva"] / (math.sqrt(3) * g["kv"]), 1), "calculated"),
    ], [30, 16, 16])
    sheet(wb, "Motors", ["Motor", "Bus", "hp", "FLA (A)", "Starter", "Contributes to faults", "Load factor",
                         "Service", "X\" (pu)", "Source"],
          [(m[0], m[1], m[2], m[3], m[4], "yes" if m[5] else "no (VFD)", m[6], m[7],
            S.MOTOR_XD2 if m[5] else "", "NEC-430.250, IEEE141, ASSUME (A-7, A-9)") for m in S.MOTORS],
          [8, 9, 6, 8, 34, 12, 10, 12, 8, 34])
    sheet(wb, "Loads", ["Load", "Bus", "kVA", "pf", "Service"], [l for l in S.LOADS], [10, 10, 8, 6, 10])
    sheet(wb, "Transfer switches", ["ATS", "Load bus", "Normal source", "Emergency source", "Rating (A)", "NEC article"],
          [a for a in S.ATS], [10, 10, 12, 14, 10, 30])
    rows = []
    for name, typ, line, load, frame, st in S.DEVICES:
        rows.append((name, typ, line, load, frame, ", ".join(f"{k}={v}" for k, v in st.items() if v is not None),
                     "to be selected from the EasyPower library"))
    sheet(wb, "Devices", ["Device", "Type", "Line side", "Load side", "Frame/rating (A)", "Hand-check settings",
                          "EasyPower library model"], rows, [11, 7, 13, 11, 10, 70, 40])
    sheet(wb, "Scenarios", ["ID", "Description", "Utility", "Generator", "ATS position", "Motors off"],
          [(k, v["desc"], v["utility"] or "out", "on" if v["gen"] else "off", v["ats"], ", ".join(v["motors_off"]))
           for k, v in S.SCENARIOS.items()], [10, 70, 9, 9, 10, 12])
    sheet(wb, "Arc-flash parameters", ["Equipment class", "Electrodes", "Gap (mm)", "Working distance (mm)",
                                       "Enclosure H x W x D (mm)", "Source"],
          [(k, v["ec"], v["gap"], v["d"], " x ".join(str(x) for x in v["box"]), "IEEE1584-T8")
           for k, v in S.AF_CLASS.items()], [16, 10, 9, 12, 24, 14])
    wb.save(path)


def hand_checks(path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    for r in [[NOTE], [], ["PS-06 Hand-check workbook"],
              ["Purpose: verify EasyPower at three buses by per-unit calculation, plus transformer currents, one voltage-drop check and one arc-flash check."],
              ["Yellow cells are inputs copied from the data book (PS-00). Everything else is a live formula."],
              ["Gate (plan): start coordination and arc flash only when three bus fault currents match within about 5%, or the gap is explained."],
              ["Columns 'EasyPower' come from easypower/results (EasyPower 2026 momentary report); 'Network model' is calcs/network.py (full network with motors)."]]:
        ws.append(r)
    ws["A1"].font = Font(italic=True, color="C00000")
    ws["A3"].font = Font(bold=True, size=14)
    ws.column_dimensions["A"].width = 130

    sc = {(r["scenario"], r["bus"]): r for r in read_csv("short_circuit.csv")}

    # ---------------- per-unit fault at MSG-1, DP-2 and EDP-1 ----------------
    ws = wb.create_sheet("Per-unit faults")
    ws.append([NOTE])
    ws["A1"].font = Font(italic=True, color="C00000")
    ws.append(["Base", "", "value", "unit", "note"])
    rows = [
        ("Sbase", 2.0, "MVA", "T-1 rating used as base"),
        ("Utility max MVA", S.UTILITY["mva_max"], "MVA", "PLAN"),
        ("Utility X/R", S.UTILITY["xr"], "", "A-2"),
        ("C-1 R ohm", S.CABLE_DATA["MV-4/0"][0] * 1.2, "ohm", "0.073 ohm/kft x 1.2 kft"),
        ("C-1 X ohm", S.CABLE_DATA["MV-4/0"][1] * 1.2, "ohm", "0.048 ohm/kft x 1.2 kft"),
        ("T-1 Z %", 5.75, "%", "PLAN"),
        ("T-1 X/R", 8.0, "", "A-5"),
        ("Motor kVA contributing at 480 V (S1)", sum(m[2] for m in S.MOTORS if m[5] and m[7] == "normal"), "kVA", "CH-1, P-1..P-4, CTF-1, CTF-2 (kVA = hp)"),
        ("Motor X\"", S.MOTOR_XD2, "pu", "A-7"),
    ]
    start = 3
    for i, (n, v, u, note) in enumerate(rows):
        ws.cell(row=start + i, column=1, value=n)
        c = ws.cell(row=start + i, column=3, value=v)
        c.fill = INPUT
        ws.cell(row=start + i, column=4, value=u)
        ws.cell(row=start + i, column=5, value=note)
    r0 = start + len(rows) + 1
    ws.cell(row=r0, column=1, value="Fault at MSG-1 (480 V), scenario S1-MAX").font = BOLD
    f = [
        ("Zbase 13.2 kV (ohm)", "=13.2^2/C3"),
        ("Utility Z (pu)", "=C3/C4"),
        ("Utility R (pu)", f"=C{r0+2}/SQRT(1+C5^2)"),
        ("Utility X (pu)", f"=C{r0+3}*C5"),
        ("C-1 R (pu)", f"=C6/C{r0+1}"),
        ("C-1 X (pu)", f"=C7/C{r0+1}"),
        ("T-1 Z (pu on 2 MVA)", "=C8/100"),
        ("T-1 R (pu)", f"=C{r0+7}/SQRT(1+C9^2)"),
        ("T-1 X (pu)", f"=C{r0+8}*C9"),
        ("Total R (pu)", f"=C{r0+3}+C{r0+5}+C{r0+8}"),
        ("Total X (pu)", f"=C{r0+4}+C{r0+6}+C{r0+9}"),
        ("|Z| (pu)", f"=SQRT(C{r0+10}^2+C{r0+11}^2)"),
        ("Ibase 480 V (kA)", "=C3*1000/(SQRT(3)*480)"),
        ("I utility only (kA)", f"=C{r0+13}/C{r0+12}"),
        ("X/R utility path", f"=C{r0+11}/C{r0+10}"),
        ("Motor contribution (kA) = kVA/(sqrt3 x 0.48 kV x X\")/1000", "=C10/(SQRT(3)*0.48*C11)/1000"),
        ("Total with motors (kA)", f"=C{r0+14}+C{r0+16}"),
        ("Network model (kA)", float(sc[("S1-MAX", "MSG-1")]["i3_sym_ka"])),
        ("Difference hand vs network (%)", f"=(C{r0+17}-C{r0+18})/C{r0+18}*100"),
        ("EasyPower (kA)", ep_mom("S1-MAX", "MSG-1")),
        ("Difference hand vs EasyPower (%)", f'=IF(C{r0+20}="","",(C{r0+17}-C{r0+20})/C{r0+20}*100)'),
    ]
    for i, (n, fm) in enumerate(f, start=1):
        ws.cell(row=r0 + i, column=1, value=n)
        ws.cell(row=r0 + i, column=3, value=fm)
    msg_total = r0 + 12  # |Z| row of utility path to MSG-1

    r1 = r0 + len(f) + 2
    ws.cell(row=r1, column=1, value="Fault at DP-2 (208 V), scenario S1-MAX: continue from MSG-1 (utility path, motors ignored)").font = BOLD
    t2 = next(t for t in S.TRANSFORMERS if t[0] == "T-2")
    c_t2 = next(c for c in S.CABLES if c[0] == "C-T2")
    c_dp2 = next(c for c in S.CABLES if c[0] == "C-DP2")
    rT2 = S.CABLE_DATA[c_t2[3]]
    rDP2 = S.CABLE_DATA[c_dp2[3]]
    g = [
        ("Zbase 480 V (ohm)", "=0.48^2/C3"),
        ("C-T2 R (ohm)", rT2[0] * c_t2[5] / 1000 / c_t2[4]),
        ("C-T2 X (ohm)", rT2[1] * c_t2[5] / 1000 / c_t2[4]),
        ("T-2 Z %", t2[6]),
        ("T-2 X/R", t2[7]),
        ("T-2 kVA", t2[3]),
        ("Zbase 208 V (ohm)", "=0.208^2/C3"),
        ("C-DP2 R (ohm)", rDP2[0] * c_dp2[5] / 1000 / c_dp2[4]),
        ("C-DP2 X (ohm)", rDP2[1] * c_dp2[5] / 1000 / c_dp2[4]),
        ("T-2 Z (pu on 2 MVA)", f"=C{r1+4}/100*C3*1000/C{r1+6}"),
        ("Tap: T-2 at -2.5% raises secondary voltage; neglected here", ""),
        ("Total R (pu)", f"=C{r0+10}+C{r1+2}/C{r1+1}+C{r1+10}/SQRT(1+C{r1+5}^2)+C{r1+8}/C{r1+7}"),
        ("Total X (pu)", f"=C{r0+11}+C{r1+3}/C{r1+1}+C{r1+10}/SQRT(1+C{r1+5}^2)*C{r1+5}+C{r1+9}/C{r1+7}"),
        ("|Z| (pu)", f"=SQRT(C{r1+12}^2+C{r1+13}^2)"),
        ("Ibase 208 V (kA)", "=C3*1000/(SQRT(3)*208)"),
        ("I (kA)", f"=C{r1+15}/C{r1+14}"),
        ("Network model, with motors (kA)", float(sc[("S1-MAX", "DP-2")]["i3_sym_ka"])),
        ("Difference hand vs network (%)", f"=(C{r1+16}-C{r1+17})/C{r1+17}*100"),
        ("EasyPower (kA)", ep_mom("S1-MAX", "DP-2")),
        ("Difference hand vs EasyPower (%)", f'=IF(C{r1+19}="","",(C{r1+16}-C{r1+19})/C{r1+19}*100)'),
    ]
    for i, (n, fm) in enumerate(g, start=1):
        ws.cell(row=r1 + i, column=1, value=n)
        c = ws.cell(row=r1 + i, column=3, value=fm)
        if isinstance(fm, float) and i in (2, 3, 4, 5, 6, 8, 9):
            c.fill = INPUT

    r2 = r1 + len(g) + 2
    ws.cell(row=r2, column=1, value="Fault at EDP-1 (480 V), scenario S3-GEN: generator only").font = BOLD
    gen = S.GENERATOR
    c_g = next(c for c in S.CABLES if c[0] == "C-G1")
    rg = S.CABLE_DATA[c_g[3]]
    h = [
        ("G-1 kVA", gen["kva"]),
        ("G-1 X\"d (pu own base)", gen["xd2"]),
        ("G-1 X/R", gen["xr"]),
        ("C-G1 R (ohm)", rg[0] * c_g[5] / 1000 / c_g[4]),
        ("C-G1 X (ohm)", rg[1] * c_g[5] / 1000 / c_g[4]),
        ("G-1 X (pu on 2 MVA)", f"=C{r2+2}*C3*1000/C{r2+1}"),
        ("G-1 R (pu)", f"=C{r2+6}/C{r2+3}"),
        ("Total R (pu)", f"=C{r2+7}+C{r2+4}/C{r1+1}"),
        ("Total X (pu)", f"=C{r2+6}+C{r2+5}/C{r1+1}"),
        ("|Z| (pu)", f"=SQRT(C{r2+8}^2+C{r2+9}^2)"),
        ("I generator (kA), subtransient", f"=C{r0+13}/C{r2+10}"),
        ("SEF-1 motor contribution (kA), 50 kVA, X\" 0.167", "=50/(SQRT(3)*0.48*C11)/1000"),
        ("Total (kA)", f"=C{r2+11}+C{r2+12}"),
        ("Network model (kA)", float(sc[("S3-GEN", "EDP-1")]["i3_sym_ka"])),
        ("Difference hand vs network (%)", f"=(C{r2+13}-C{r2+14})/C{r2+14}*100"),
        ("EasyPower (kA)", ep_mom("S3-GEN", "EDP-1")),
        ("Difference hand vs EasyPower (%)", f'=IF(C{r2+16}="","",(C{r2+13}-C{r2+16})/C{r2+16}*100)'),
    ]
    for i, (n, fm) in enumerate(h, start=1):
        ws.cell(row=r2 + i, column=1, value=n)
        c = ws.cell(row=r2 + i, column=3, value=fm)
        if i <= 5:
            c.fill = INPUT
    ws.column_dimensions["A"].width = 62
    ws.column_dimensions["C"].width = 16
    ws.column_dimensions["E"].width = 40

    # ---------------- transformer full-load currents ----------------
    ws = wb.create_sheet("Transformer FLA")
    ws.append([NOTE])
    ws.append(["Transformer", "kVA", "kV pri", "kV sec", "FLA pri (A) = kVA/(sqrt3 kV)", "FLA sec (A)",
               "Z %", "Infinite-bus secondary fault (kA) = FLA sec / Z"])
    for i, t in enumerate(S.TRANSFORMERS, start=3):
        ws.append([t[0], t[3], t[4], t[5], f"=B{i}/(SQRT(3)*C{i})", f"=B{i}/(SQRT(3)*D{i})", t[6],
                   f"=F{i}/(G{i}/100)/1000"])
    for col, wdt in zip("ABCDEFGH", [12, 8, 8, 8, 26, 12, 8, 40]):
        ws.column_dimensions[col].width = wdt

    # ---------------- voltage drop ----------------
    ws = wb.create_sheet("Voltage drop")
    ws.append([NOTE])
    ws.append(["Feeder C-LP3: DP-1 to LP-3, 4/0 Cu, 200 ft, 480 V, 75 kVA at 0.92 pf"])
    vd = [
        ("Load kVA", 75.0), ("pf", 0.92), ("V (L-L)", 480.0), ("Length (ft)", 200.0),
        ("R (ohm/kft)", S.CABLE_DATA["4/0"][0]), ("X (ohm/kft)", S.CABLE_DATA["4/0"][1]),
        ("I (A)", "=B3*1000/(SQRT(3)*B5)"),
        ("Effective Z = R cos + X sin (ohm/kft)", "=B7*B4+B8*SQRT(1-B4^2)"),
        ("VD (V) = sqrt3 x I x Zeff x L/1000", "=SQRT(3)*B9*B10*B6/1000"),
        ("VD (%)", "=B11/B5*100"),
        ("Network model: V(DP-1) - V(LP-3) (%)", None),
        ("NEC 215.2 informational note: 3% for a feeder, 5% feeder plus branch circuit", ""),
    ]
    lf = {(r["scenario"], r["bus"]): float(r["v_pu"]) for r in read_csv("load_flow_buses.csv")}
    for i, (n, v) in enumerate(vd, start=3):
        ws.cell(row=i, column=1, value=n)
        c = ws.cell(row=i, column=2, value=v)
        if i <= 8:
            c.fill = INPUT
    ws.cell(row=13, column=2, value=round((lf[("S1-MAX", "DP-1")] - lf[("S1-MAX", "LP-3")]) * 100, 3))
    ws.column_dimensions["A"].width = 60
    ws.column_dimensions["B"].width = 14

    # ---------------- arc flash ----------------
    ws = wb.create_sheet("Arc-flash check")
    ws.append([NOTE])
    ws.append(["IEEE 1584-2018 check at MSG-1 (S1-MAX), computed with the open-source arcflash library (MIT licence, "
               "verified by its author against IEEE 1584-2018 Annex D and the IEEE calculator spreadsheets). "
               "EasyPower result below for comparison (EasyPower uses decayed bolted current over the arc)."])
    af = {(r["scenario"], r["location"]): r for r in read_csv("arc_flash.csv")}
    a = af[("S1-MAX", "MSG-1")]
    for k in ["kv", "ibf_ka", "electrodes", "gap_mm", "working_dist_mm", "iarc_ka", "iarc_case", "clearing_device",
              "t_used_s (2 s cap)", "ie_cal_cm2", "afb_in"]:
        v = a[k]
        try:
            v = float(v)
        except ValueError:
            pass
        ws.append([k, v])
    ws.append(["EasyPower incident energy (cal/cm2)", ep_af("S1-MAX", "MSG-1")])
    ws.append(["Difference (%)", '=IF(B14="","",(B12-B14)/B14*100)'])
    ws.column_dimensions["A"].width = 40
    ws.column_dimensions["B"].width = 18

    # ---------------- comparison tables (filled from the CSVs) ----------------
    for name, title in (("short_circuit.csv", "SC results (network)"), ("transfer_switches.csv", "Transfer switches"),
                        ("arc_flash.csv", "AF results (network)"),
                        ("load_flow_branches.csv", "LF loading (network)"), ("motor_start.csv", "Motor start (network)")):
        rows = read_csv(name)
        sheet(wb, title, list(rows[0].keys()), [list(r.values()) for r in rows])
    wb.save(path)


if __name__ == "__main__":
    os.makedirs(os.path.join(HERE, "..", "calcs"), exist_ok=True)
    data_book(os.path.join(HERE, "PS-00_Data_Book.xlsx"))
    hand_checks(os.path.join(HERE, "PS-06_Hand_Checks.xlsx"))
    print("ok")
