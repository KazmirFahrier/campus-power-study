"""Write EasyPower 2026 CSV import files (File > Import > Import Data, individual EasyPower CSV) from model/system.py.

Column names follow the EasyPower 2026 help topics "<type> Import Fields". Library-backed fields (breaker,
trip and fuse names) use entries from the EasyPower 2026 device library (Stdlib.mdb), checked by query.
Relays and CTs cannot be imported (help: Import Limitations), so relay 52-F is added in the program.

Topology choices (match the hand model in calcs/network.py):
  - Feeder breakers are device-only items on the source bus; each feeder cable starts "through" its breaker.
  - Mains are bus-to-bus breakers: the cable lands on a line-side node (<panel>-LS), the main joins it to the panel.
    T-1 secondary lands on T1-SEC and MAIN-1 joins T1-SEC to MSG-1 (line side is its own arc-flash location).
  - The generator lands on G1-TERM; CB-G1 joins G1-TERM to G-1.
  - Each transfer switch is two switches: <ATS>-N (normal side, closed) and <ATS>-E (emergency side, open).
    A scenario flips them. Both are device-only switches on the load bus, each at
    the load end of its source cable (To Device), because EasyPower allows one bus-to-bus device per bus.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from model import system as S  # noqa: E402

OUT = os.path.join(HERE, "import")

# ---------------------------------------------------------------------------------------------
# Library choices (EasyPower 2026 Stdlib.mdb). Cutler-Hammer Magnum DS / Digitrip 1150i for the power breakers,
# Series C molded-case breakers. Ratings checked against BreakerPCBStyles / BreakerMCCBStyles.
# ---------------------------------------------------------------------------------------------
PCB_STYLE = {3000: "MDS-630", 1200: "MDS-612", 800: "MDS-608", 600: "MDS-608"}   # Magnum DS, 65 kA at 480 V
PCB_FRAME = {3000: 3000, 1200: 1200, 800: 800, 600: 800}
# Molded case (Cutler-Hammer Series C): thermal-magnetic with adjustable magnetic trip (LOW 5x to HIGH 10x)
# for HJD/HKD/HLD; HFD has a fixed magnetic trip; the 1,000 A 208 V main uses an ND frame with DT RMS 310.
MCCB_STYLE = [(225, "HFD", 225, "225A ({a}AT)"), (400, "HKD", 400, "400A(100-400AT)"), (600, "HLD", 600, "600A(300-600AT)")]
MCP_FRAME = "150U4"   # HMCP150, 150 A, inst 750-2500 A in 250 A steps (dial A-H)
MV_FUSE = {"Fuse Mfr": "S&C", "Fuse Type": "SM", "Fuse Style": "SM-5S", "Model": "Std Speed", "TCC kV": 15.5}


def mccb_row(name, kind, rating, st):
    """Eaton (Cutler Hammer) molded-case breakers from Stdlib.mdb.
    The import matches Frame (A) to the library frame size; where a style lists several frames of one size
    (HFD trip ratings, HLD, HMCP150) it cannot pick one, so fix_dez.py sets the frame, trip and
    instantaneous setting in the saved .dez afterwards (TM_FRAMES below is shared with it)."""
    if kind == "mcp":
        return {"Class": "MCCB", "Breaker Mfr": "Cutler Hammer", "Breaker Type": "MCP", "Breaker Style": "HMCP150",
                "Frame (A)": 150, "Trip": "TMGN"}
    if rating > 600:
        # N-frame with Digitrip RMS 310 LSI: the "instantaneous" of the hand model is the short-time pickup
        # with the Inst delay band (library: fixed 14 kA override, ST pickup 2-8x, bands Inst/0.1/0.2/0.3 s)
        return {"Class": "MCCB", "Breaker Mfr": "Cutler Hammer", "Breaker Type": "Series C", "Breaker Style": "ND",
                "Frame (A)": 1200, "Trip": "SST", "Trip Mfr": "Cutler-Hammer", "Trip Type": "DT RMS 310",
                "Trip Style": "N Frame LSI/G", "Sensor Frame": 1200, "Plug/Tap/Trip": rating, "LTPU Setting": 1,
                "STPU Setting": st["inst_x"], "STPU Band": "Inst"}
    style, frame, _ = tm_frame(rating)
    r = {"Class": "MCCB", "Breaker Mfr": "Cutler Hammer", "Breaker Type": "Series C", "Breaker Style": style,
         "Frame (A)": frame, "Trip": "TMGN", "Trip (A)": rating}
    if style != "HFD":
        r["Inst Setting"] = st["inst_x"]
    return r


def tm_frame(rating):
    """(style, frame size, library frame description) for a thermal-magnetic Series C feeder breaker."""
    for top, style, frame, desc in MCCB_STYLE:
        if rating <= top:
            return style, frame, desc.format(a=rating)
    raise ValueError(rating)


def pcb_row(name, rating, st):
    r = {"Class": "LVPCB", "Breaker Mfr": "Cutler-Hammer", "Breaker Type": "Magnum DS",
         "Breaker Style": PCB_STYLE[rating], "Frame (A)": PCB_FRAME[rating], "Trip": "SST",
         "Trip Mfr": "Cutler-Hammer", "Trip Type": "Digitrip 1150 i", "Trip Style": "Magnum Std LSIG",
         "Sensor Frame": rating, "Plug/Tap/Trip": rating, "LTPU Setting": st["ltpu"], "LTD Band": st["ltd"],
         "LT Curve": "I^2T", "STPU Setting": st["stpu"], "STPU Band": st["std"], "STPU I2T": "Out"}
    if st.get("inst"):
        r["Inst Setting"] = st["inst"]   # blank = instantaneous off (LSIG trip unit with I off)
    if st.get("gf_pu"):
        r.update({"Gnd Sensor": rating, "Gnd Pickup": round(st["gf_pu"] / rating, 2), "Gnd Delay": st["gf_d"], "Gnd I2T": "Out"})
    return r
EQ_NAME = {
    "MV-SWGR": "Switchgear", "MV-SWITCH": "Switchgear", "LV-SWGR": "Switchgear", "LV-SWBD": "Switchboard",
    "LV-MCC": "MCC", "LV-PANEL": "Panelboard", "LV-DISC": "Other",
}
BUS_AMPS = {
    "CAMPUS-13.2": 1200, "LIS-1": 600, "T1-PRI": 600, "MSG-1": 3000, "CH-1": 600, "MCC-1": 800, "P-1": 200,
    "DP-1": 1200, "LP-1": 225, "LP-2": 225, "LP-3": 225, "T2-PRI": 400, "DP-2": 1000, "RP-1": 225, "RP-2": 225,
    "RP-3": 225, "RP-4": 225, "T3-PRI": 200, "LAB-1": 400, "G-1": 800, "EDP-1": 800, "LS-1": 225, "TLS-PRI": 60,
    "LS-2": 100, "SBP-1": 400, "EV-1": 100, "EV-2": 100, "SEF-1": 100, "OSP-1": 400, "TOS-PRI": 125, "OSP-2": 225,
}

MAIN_AT = {}   # panel -> main device name, for panels whose main sits on a line-side node
for name, kind, line, load, rating, st in S.DEVICES:
    if name.startswith("MAIN-") and name != "MAIN-1":
        MAIN_AT[load] = name


def ls_node(bus):
    return f"{bus}-LS"


def kv_of(bus):
    for b in S.BUSES:
        if b[0] == bus:
            return b[1]
    for b, kv in S.INTERNAL_BUSES:
        if b == bus:
            return kv
    return 0.48


def rows():
    R = {k: [] for k in ["Bus", "Cable", "2W Transformer", "Utility", "Generator", "Motor", "Load",
                         "LV Breaker", "HV Breaker", "Fuse", "Switch", "CT"]}
    bus_rows = R["Bus"]

    def bus(name, kv, eq="Other", amps="", ka="", desc=""):
        bus_rows.append({"ID Name": name, "AC/DC": "AC", "Status": "On", "Base kV": kv, "No of Phases": 3,
                         "Service": "3PH-4W" if kv < 1 else "3PH-3W", "Bus Rating (A)": amps,
                         "Bus Bracing (kA)": ka, "Equipment": eq, "Location Description": desc[:32]})

    for name, kv, eq, ka, desc in S.BUSES:
        bus(name, kv, EQ_NAME[eq], BUS_AMPS.get(name, ""), ka, desc)
    for name, kv in S.INTERNAL_BUSES:
        bus(name, kv, "Transformer Terminal", "", "", "transformer secondary terminals")
    bus("T1-SEC", 0.48, "Switchgear", 3000, 65, "MSG-1 main line side")
    bus("G1-TERM", 0.48, "Other", 800, 65, "G-1 terminals")
    for panel in MAIN_AT:
        bus(ls_node(panel), kv_of(panel), "Panelboard", BUS_AMPS.get(panel, ""), "", f"{panel} main line side")

    # devices ------------------------------------------------------------------------------------------
    feeder_dev = {}   # load-side target -> (device id, device type)
    for name, kind, line, load, rating, st in S.DEVICES:
        tgt = load.replace(":N", "-NT").replace(":E", "-ET")
        if kind == "relay":
            R["HV Breaker"].append({"ID Name": name, "Status": "On", "No of Phases": 3, "On Bus ID": line,
                                    "Normal State": "Closed", "Cont Current (A)": rating, "Cycles": st["breaker_cycles"]})
            feeder_dev[tgt] = (name, "HV Breaker")
            # the relay itself cannot be imported (EasyPower 2026 import limitation): its CT can; the relay is
            # added in the one-line and set as in PS-04
            R["CT"].append({"ID Name": f"CT-{name}", "Status": "On", "No of Phases": 3, "Connected Equipment ID": name,
                            "Connected Equipment Type": "HV Breaker", "Conn Side": "To", "CT Function": "Single Ratio",
                            "Connected": "Wye", "No. of CTs": 3, "Full CT Ratio": f"{st['ct']}/5", "Set CT Ratio": f"{st['ct']}/5"})
        elif kind == "fuse":
            R["Fuse"].append({"ID Name": name, "AC/DC": "AC", "Status": "On", "No of Phases": 3,
                                      "On Bus ID": line, "To Bus ID": load, "Normal State": "Closed",
                                      "Options": "Fused Switch", **MV_FUSE, "Size": f"{st['e']}E"})
        else:
            row = {"ID Name": name, "AC/DC": "AC", "Status": "On", "No of Phases": 3, "Normal State": "Closed"}
            if name == "MAIN-1":
                row.update({"On Bus ID": "T1-SEC", "To Bus ID": "MSG-1"})
            elif name == "CB-G1":
                row.update({"On Bus ID": "G1-TERM", "To Bus ID": "G-1"})
            elif name in MAIN_AT.values():
                row.update({"On Bus ID": ls_node(load), "To Bus ID": load})
            else:
                row.update({"On Bus ID": line})
                feeder_dev[tgt] = (name, "LV Breaker")
            row["Options"] = "Breaker Only"
            row.update(pcb_row(name, rating, st) if kind == "lvpcb" else mccb_row(name, kind, rating, st))
            R["LV Breaker"].append(row)

    ats_load = {}
    for name, load, nsrc, esrc, amps, art in S.ATS:
        ats_load[name] = load
        for leg, state in (("N", "Closed"), ("E", "Open")):
            R["Switch"].append({"ID Name": f"{name}-{leg}", "Status": "On", "No of Phases": 3, "On Bus ID": load,
                                "Normal State": state, "Cont Current (A)": amps})

    # cables ------------------------------------------------------------------------------------------
    for name, f, t, size, sets, L, note in S.CABLES:
        t2 = t.replace(":N", "-NT").replace(":E", "-ET")
        to_dev = None
        if ":" in t:   # a transfer-switch leg: the cable lands on the load bus through that leg's switch
            a, leg = t.split(":")
            t2, to_dev = ats_load[a], f"{a}-{leg}"
        elif t2 in MAIN_AT:
            t2 = ls_node(t2)
        dev = feeder_dev.get(t.replace(":N", "-NT").replace(":E", "-ET"))
        mv = size.startswith("MV-")
        row = {"ID Name": name, "AC/DC": "AC", "Status": "On", "No of Phases": 3, "From Bus ID": f,
               "From Bus Type": "Bus", "To Bus ID": t2, "To Bus Type": "Bus", "Unit": "U.S.", "No/Ph": sets,
               "Type": "1/C", "Size": size.replace("MV-", ""), "Length": L,
               "Insulation": "MV-105" if mv else "THHN", "Material": "Copper",
               "Raceway Type": "Conduit", "Raceway Mtl": "PVC", "Comment": note}
        if dev:
            row.update({"From Device ID": dev[0], "From Device Type": dev[1]})
        if to_dev:
            row.update({"To Device ID": to_dev, "To Device Type": "Switch"})
        R["Cable"].append(row)

    # transformers ------------------------------------------------------------------------------------
    for name, p, s, kva, kvp, kvs, z, xr, typ, src in S.TRANSFORMERS:
        if name == "T-1":
            s = "T1-SEC"
        tap = S.TAPS.get(name, 0.0)
        R["2W Transformer"].append({
            "ID Name": name, "Status": "On", "No of Phases": 3, "From Bus ID": p, "From Bus Type": "Bus",
            "From Conn": "D", "To Bus ID": s, "To Bus Type": "Bus", "To Conn": "YG", "Standard": "ANSI",
            "Type": "VP-Dry" if name == "T-1" else "Dry", "Temp": 150, "Form": "Core",
            "From Nom kV": kvp, "From Tap kV": round(kvp * (1 + tap / 100.0), 4), "To Nom kV": kvs, "To Tap kV": kvs,
            "Rating Unit": "kVA", "Rating": kva, "Z": z, "Z0": z, "X/R": xr, "X0/R0": xr, "Comment": typ})

    u = S.UTILITY
    R["Utility"].append({"ID Name": "UTIL", "AC/DC": "AC", "Status": "On", "No of Phases": 3, "Service": "3PH-3W",
                         "To Bus ID": u["bus"], "Util kV": 13.2, "Fault Unit": "MVA", "3Ph SC1": u["mva_max"],
                         "3Ph SC2": u["xr"], "SLG SC1": u["mva_max"], "SLG SC2": u["xr"]})

    g = S.GENERATOR
    R["Generator"].append({"ID Name": "G1-GEN", "AC/DC": "AC", "Status": "On", "No of Phases": 3, "Service": "3PH-4W",
                           "To Bus ID": "G1-TERM", "Rated kV": g["kv"], "Conn": "YG", "Rating": g["kva"],
                           "Rating Unit": "kVA", "Type": "SYN-SPA", "Power Factor": 0.8, "Efficiency": 0.95,
                           "RPM": 1800, "X''dv": g["xd2"] * 100, "X'dv": 25, "X0v": g["x0"] * 100, "Xd": 250})

    for name, b, hp, fla, starter, contrib, lf, service in S.MOTORS:
        R["Motor"].append({"ID Name": "M-" + name if name == b else name, "AC/DC": "AC", "Status": "On",
                           "No of Phases": 3, "To Bus ID": b, "Unit": "U.S.", "Motor kV": 0.46, "Conn": "D",
                           "HP or kW": hp, "AFD Setting": "Yes" if not contrib else "",
                           "Type": "Induction", "RPM": 1800, "Power Factor": S.MOTOR_PF, "Efficiency": S.MOTOR_EFF,
                           "X''dv or Xlr or R (Ohms)": S.MOTOR_XD2 * 100,
                           "X/R": S.MOTOR_XR["large"] if hp > 50 else S.MOTOR_XR["small"]})

    for name, b, kva, pf, service in S.LOADS:
        R["Load"].append({"ID Name": name, "AC/DC": "AC", "Status": "On", "No of Phases": 3, "To Bus ID": b,
                          "Conn": "Y", "Const Load Unit": "MW & MVAR", "Const MVA MW": kva / 1000.0 * pf,
                          "Const MVA MVAR": kva / 1000.0 * (1 - pf * pf) ** 0.5})
    return R


# file names EasyPower 2026 reads for "Individual EasyPower CSV" (from File > Export > Export Data Templates)
FILE = {"Bus": "Buses", "Cable": "Cables", "2W Transformer": "2W Transformers", "Utility": "Utilities",
        "Generator": "Generators", "Motor": "Motors", "Load": "Loads", "LV Breaker": "LV Breakers",
        "HV Breaker": "HV Breakers", "Fuse": "Fuses", "Switch": "Switches", "Relay": "Relays", "CT": "CTs"}


def write(R, names=None):
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".csv"):
            os.remove(os.path.join(OUT, f))
    names = names or {k: f"campus_{v}.csv" for k, v in FILE.items()}
    for typ, rs in R.items():
        if not rs:
            continue
        cols = []
        for r in rs:
            for k in r:
                if k not in cols:
                    cols.append(k)
        fn = os.path.join(OUT, names.get(typ, f"campus_{typ}.csv"))
        with open(fn, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(rs)
        print(f"{typ:16s} {len(rs):3d} rows -> {os.path.relpath(fn, HERE)}")


if __name__ == "__main__":
    write(rows())
