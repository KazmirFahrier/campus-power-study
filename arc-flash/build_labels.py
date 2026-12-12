"""PS-04 arc-flash worst-case table and sample equipment labels.

Reads the hand-check arc-flash results (calcs/out/arc_flash*.csv) or, when present, the EasyPower
results exported to easypower/arc_flash_easypower.csv with the same columns, and writes:

  arc-flash/PS-04_Arc_Flash_Worst_Case.csv   worst case of the three scenarios at each location
  arc-flash/PS-04_Mitigation.csv             every location at 8 cal/cm2 or more in any scenario, with its mitigation
  arc-flash/PS-04_Sample_Labels.pdf          4 in x 6 in labels, four to a letter page

Label content follows NFPA 70E 130.5(H): nominal voltage, arc-flash boundary, and the available incident
energy with its working distance (the PPE-category method is not used, so the label does not show both),
plus the minimum arc rating of clothing, the shock approach boundaries of Table 130.4(E)(a), the date and the
study reference (NEC 110.16(B) data). The 2027 edition text is to be confirmed against the published standard.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import datetime
import os
import sys

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfgen import canvas

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "model"))
import system as S  # noqa: E402

NOTE = "Portfolio study of a fictional system. Not a sealed engineering study."
STUDY = "Campus science building power system study (PS-04), rev 0"
DATE = os.environ.get("STUDY_DATE", datetime.date.today().isoformat())

# NFPA 70E Table 130.4(E)(a), AC, exposed fixed circuit part (2024 edition values)
SHOCK = [  # (max kV, limited approach, restricted approach)
    (0.150, "3 ft 6 in", "Avoid contact"),
    (0.750, "3 ft 6 in", "1 ft 0 in"),
    (15.0, "5 ft 0 in", "2 ft 2 in"),
]


def shock(kv):
    for vmax, lim, res in SHOCK:
        if kv <= vmax:
            return lim, res
    raise ValueError(kv)


def ft_in(inches):
    inches = round(float(inches))
    return f"{inches // 12} ft {inches % 12} in"


def load(name):
    ep = os.path.join(ROOT, "easypower", name.replace(".csv", "_easypower.csv"))
    src = ep if os.path.exists(ep) else os.path.join(ROOT, "calcs", "out", name)
    with open(src) as f:
        return list(csv.DictReader(f)), os.path.relpath(src, ROOT)


MITIGATION = {
    "MSG-1": "Maintenance mode (ERMS) on MAIN-1, NEC 240.87(B)(3)",
    "T1-SEC": "Arc-flash relay AFR-MSG1 (light and current) trips 52-F in maintenance mode; work on the MSG-1 main line side only de-energized",
    "LIS-1": "52-F maintenance setting group (instantaneous 1,500 A)",
    "MCC-1": "Maintenance mode on MAIN-1 covers the MCC-1 feeder",
    "DP-1": "Maintenance mode (ERMS) on CB-DP1, NEC 240.87(B)(3); MAIN-1 maintenance mode also covers it",
    "G-1": "Maintenance mode (ERMS) on CB-G1; normal short-time pickup kept above the EDP-1 feeder instantaneous trips for NEC 700.32/701.32",
    "EDP-1": "Maintenance mode (ERMS) on CB-G1",
    "SBP-1": "Maintenance mode (ERMS) on CB-G1 when on generator; on utility the 400 A feeder clears instantaneously",
    "OSP-1": "Maintenance mode (ERMS) on CB-G1 when on generator",
    "DP-2": "MAIN-DP2 instantaneous lowered from 8x to 5x (recommended setting, in the model)",
    "LAB-1": "MAIN-LAB1 instantaneous lowered from 10x to 5x (recommended setting, in the model)",
}
# Found by EasyPower (IEEE 1584-2018 reduced arc current below the instantaneous pickup, so the 2 s cap
# governs). Recommended; not yet modelled, so no mitigated value is given.
MITIGATION_EP = {
    "T2-SEC": "Electronic-trip CB-T2 with maintenance mode (ERMS) set below the reflected arc current; until then work de-energized",
    "T3-SEC": "Electronic-trip CB-T3 with maintenance mode (ERMS) set below the reflected arc current; until then work de-energized",
    "TOS-SEC": "Electronic-trip CB-TOS with maintenance mode (ERMS) set below the reflected arc current; until then work de-energized",
    "RP-4": "Replace CB-RP4 with a breaker whose instantaneous pickup is below the 2.75 kA reduced arc current (or electronic trip with maintenance mode)",
    "OSP-2": "MAIN-OSP2 instantaneous below the 2.0 kA reduced arc current (electronic trip), or ERMS on CB-TOS",
    "LAB-1": "MAIN-LAB1 is at its lowest instantaneous (5x, 2,000 A), above the 2.55 kA reduced arc current x variation factor: electronic-trip main with maintenance mode, or ERMS on CB-T3",
    "DP-2": "Load side: MAIN-DP2 clears in 0.05 s (0.8 cal/cm2). Line side of the main is T2-SEC: see T2-SEC",
}


def worst(rows):
    out = {}
    for r in rows:
        k = r["location"]
        if k not in out or float(r["ie_cal_cm2"]) > float(out[k]["ie_cal_cm2"]):
            out[k] = r
    return out


def capped(r):
    t = r["t_clear_s"]
    return t == "no trip" or float(t) > 2.0


def label(c, x, y, w, h, r, m):
    e = float(r["ie_cal_cm2"])
    danger = e >= 40.0
    head = "DANGER" if danger else "WARNING"
    hc = colors.HexColor("#C8102E") if danger else colors.HexColor("#F2A900")
    c.setStrokeColor(colors.black)
    c.setLineWidth(1)
    c.rect(x, y, w, h)
    c.setFillColor(hc)
    c.rect(x, y + h - 0.55 * inch, w, 0.55 * inch, fill=1, stroke=0)
    c.setFillColor(colors.white if danger else colors.black)
    c.setFont("Helvetica-Bold", 22)
    c.drawCentredString(x + w / 2, y + h - 0.42 * inch, head)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 10.5)
    c.drawCentredString(x + w / 2, y + h - 0.78 * inch, "Arc flash and shock hazard")
    c.setFont("Helvetica", 8)
    c.drawCentredString(x + w / 2, y + h - 0.95 * inch, "Appropriate PPE required. Turn off power before working inside.")
    kv = float(r["kv"])
    lim, res = shock(kv)
    v = f"{kv * 1000:.0f} V" if kv < 1 else f"{kv:g} kV"
    lines = [
        ("Equipment", r["location"]),
        ("Nominal voltage", v + " AC, 3 phase"),
        ("Incident energy", f"{e:.1f} cal/cm² at {float(r['working_dist_mm']) / 25.4:.0f} in working distance"),
        ("Arc-flash boundary", ft_in(r["afb_in"])),
        ("Min. arc rating of clothing", "No safe PPE: de-energize" if danger else f"{max(e, 1.2):.1f} cal/cm²"),
        ("Limited approach", lim),
        ("Restricted approach", res),
        ("Shock PPE (gloves)", "Class 2 rubber gloves (17 kV)" if kv > 1 else "Class 00 rubber gloves (500 V)"),
        ("Bolted fault current", f"{float(r['ibf_ka']):.1f} kA ({r['scenario']})"),
        ("Upstream device", r["clearing_device"]),
        ("Clearing time", f"{min(float(r['t_clear_s']) if r['t_clear_s'] != 'no trip' else 99, 2.0):.2f} s" + (" (2 s cap)" if capped(r) else "")),
    ]
    if m and float(m["ie_cal_cm2"]) < e - 0.05:
        lines.append(("Maintenance mode ON", f"{float(m['ie_cal_cm2']):.1f} cal/cm², boundary {ft_in(m['afb_in'])}"))
    yy = y + h - 1.15 * inch
    for k, val in lines:
        c.setFont("Helvetica-Bold", 8.2)
        c.drawString(x + 0.12 * inch, yy, k)
        c.setFont("Helvetica", 8.2)
        c.drawString(x + 1.75 * inch, yy, str(val)[:52])
        yy -= 0.165 * inch
    c.setFont("Helvetica", 6.3)
    c.drawString(x + 0.12 * inch, y + 0.17 * inch, f"IEEE 1584-2018, NFPA 70E 130.5(H). Study PS-04 rev 0, {DATE}.")
    c.drawString(x + 0.12 * inch, y + 0.06 * inch, NOTE)


def maint(mby, r):
    """Hand-model maintenance-mode result, unless EasyPower found that the normal device does not clear there:
    the hand maintenance value assumed instantaneous clearing and does not apply (review comment C-13)."""
    if r.get("iarc_case") == "EasyPower" and r["location"] in MITIGATION_EP:
        return None
    return mby.get((r["scenario"], r["location"]))


def main():
    rows, src = load("arc_flash.csv")
    mrows, _ = load("arc_flash_maintenance.csv")
    wc = worst(rows)
    mby = {(r["scenario"], r["location"]): r for r in mrows}
    order = [b[0] for b in S.BUSES] + ["T1-SEC", "T2-SEC", "T3-SEC", "TLS-SEC", "TOS-SEC"]
    with open(os.path.join(HERE, "PS-04_Arc_Flash_Worst_Case.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["location", "description", "kv", "worst_scenario", "ibf_ka", "iarc_ka", "clearing_device",
                     "t_clear_s", "ie_cal_cm2", "afb_in", "maintenance_ie_cal_cm2", "source"])
        for loc in order:
            if loc not in wc:
                continue
            r = wc[loc]
            m = maint(mby, r)
            cw.writerow([loc, r["description"], r["kv"], r["scenario"], r["ibf_ka"], r["iarc_ka"], r["clearing_device"],
                         r["t_clear_s"], r["ie_cal_cm2"], r["afb_in"], m["ie_cal_cm2"] if m else "", src])
    with open(os.path.join(HERE, "PS-04_Mitigation.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["scenario", "location", "ie_cal_cm2", "clearing_device", "mitigation", "ie_mitigated_cal_cm2",
                     "mitigated_by"])
        for r in rows:
            m = mby.get((r["scenario"], r["location"]), {})
            if float(r["ie_cal_cm2"]) >= 8.0:
                ep_only = r.get("iarc_case") == "EasyPower" and r["location"] in MITIGATION_EP
                text = MITIGATION_EP[r["location"]] if ep_only else MITIGATION.get(r["location"], "REVIEW")
                cw.writerow([r["scenario"], r["location"], r["ie_cal_cm2"], r["clearing_device"], text,
                             "not yet modelled" if ep_only else m.get("ie_cal_cm2", "not calculated"),
                             "" if ep_only else m.get("clearing_device", "")])
    # labels: four per page, worst case per location
    pdf = os.path.join(HERE, "PS-04_Sample_Labels.pdf")
    c = canvas.Canvas(pdf, pagesize=letter)
    c.setTitle("PS-04 sample arc-flash labels")
    W, H = 4.0 * inch, 3.5 * inch
    pos = [(0.25 * inch, 7.0 * inch), (4.25 * inch, 7.0 * inch), (0.25 * inch, 3.3 * inch), (4.25 * inch, 3.3 * inch)]
    locs = [l for l in order if l in wc]
    for i, loc in enumerate(locs):
        if i % 4 == 0:
            if i:
                c.showPage()
            c.setFont("Helvetica-Bold", 11)
            c.drawString(0.25 * inch, 10.75 * inch, "PS-04 Sample arc-flash labels (worst case of scenarios S1-MAX, S2-MIN, S3-GEN)")
            c.setFont("Helvetica", 7.5)
            c.drawString(0.25 * inch, 10.6 * inch, f"Source: {src}. Labels show normal settings; maintenance-mode values are shown where they lower the energy.")
            c.drawString(0.25 * inch, 0.4 * inch, NOTE)
        r = wc[loc]
        x, y = pos[i % 4]
        label(c, x, y, W - 0.1 * inch, H, r, maint(mby, r))
    c.save()
    print("labels:", len(locs), "->", pdf)


if __name__ == "__main__":
    main()
