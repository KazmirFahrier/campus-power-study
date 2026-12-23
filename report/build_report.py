"""PS-07 study report: one PDF in the order of SUCF Program Directive 26-2 (executive summary, short circuit,
coordination, arc flash, one-line), followed by the load-flow study (PS-05) and the hand-check summary (PS-06).

Inputs
  model/system.py                       study basis and assumptions
  calcs/out/*.csv                       hand-check results (independent network model)
  easypower/*_easypower.csv             EasyPower results, same columns, used in place of the hand results when present
  easypower/one-line.pdf                EasyPower one-line export (PS-01), merged at the end when present
  tcc/PS-03_TCC_*.pdf                   time-current plots, merged into the coordination section
  arc-flash/PS-04_*                     worst-case table, mitigation and labels

Output: report/PS-07_Study_Report.pdf

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import datetime
import glob
import io
import os
import re
import sys

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas as rl_canvas
from reportlab.platypus import (PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle, KeepTogether)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "model"))
import system as S  # noqa: E402

NOTE = "Portfolio study of a fictional system. Not a sealed engineering study."
TITLE = "Campus Science Building Power System Study"
DATE = os.environ.get("STUDY_DATE", datetime.date.today().strftime("%B %d, %Y").replace(" 0", " "))
AUTHOR = "K. Fahrier"

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, spaceAfter=6, textColor=colors.HexColor("#1F4E79"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=11.5, spaceBefore=8, spaceAfter=4,
                    textColor=colors.HexColor("#1F4E79"))
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=5)
SM = ParagraphStyle("SM", parent=B, fontSize=7.6, leading=9.4)
CELL = ParagraphStyle("CELL", parent=B, fontSize=7.2, leading=8.6, spaceAfter=0)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)


def rd(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def results(name):
    """EasyPower results when exported, else the hand-check results."""
    ep = os.path.join(ROOT, "easypower", name.replace(".csv", "_easypower.csv"))
    if os.path.exists(ep):
        return rd(ep), "EasyPower"
    return rd(os.path.join(ROOT, "calcs", "out", name)), "hand-check model"


def table(header, rows, widths, zebra=True, flag_col=None):
    data = [[Paragraph(str(h), CELLB) for h in header]]
    for r in rows:
        data.append([Paragraph(str(v), CELL) for v in r])
    t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
          ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#9FB3C8")),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5)]
    if zebra:
        for i in range(2, len(data), 2):
            st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F2F6FA")))
    if flag_col is not None:
        for i, r in enumerate(rows, start=1):
            v = str(r[flag_col])
            if v.startswith("FAIL") or v.startswith("NOT"):
                st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F8D7DA")))
            elif v.startswith("overlap") or v.startswith("REVIEW"):
                st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#FFF3CD")))
    t.setStyle(TableStyle(st))
    return t


def footer(c, doc):
    c.saveState()
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawString(0.6 * inch, 0.45 * inch, NOTE)
    c.drawRightString(7.9 * inch, 0.45 * inch, f"PS-07  {TITLE}  |  page {doc.page}")
    c.restoreState()


def stamp_pdf(src, label):
    """Return pages of an external PDF with the portfolio note stamped at the bottom."""
    from pypdf import PdfWriter
    wr = PdfWriter(clone_from=src)
    for p in wr.pages:
        x0, y0 = float(p.mediabox.left), float(p.mediabox.bottom)
        w, h = float(p.mediabox.right), float(p.mediabox.top)
        buf = io.BytesIO()
        c = rl_canvas.Canvas(buf, pagesize=(w, h))
        c.setFont("Helvetica", 7)
        c.setFillColor(colors.HexColor("#555555"))
        c.drawString(x0 + 0.4 * inch, y0 + 0.2 * inch, f"{NOTE}  {label}")
        c.save()
        buf.seek(0)
        p.merge_page(PdfReader(buf).pages[0])
    return list(wr.pages)


def f1(x):
    return f"{float(x):.1f}"


def markdown(text):
    """The few Markdown forms used in comparison_notes.md (paragraphs, bold, links, tables) as flowables."""
    out = []
    for para in text.split("\n\n"):
        para = para.strip()
        if not para or para.startswith("#"):
            continue
        if para.startswith("|"):
            cells = [[c.strip() for c in line.strip("|").split("|")] for line in para.splitlines()]
            out += [table(cells[0], cells[2:], [6.4 / len(cells[0])] * len(cells[0])), Spacer(1, 6)]
            continue
        para = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", para)
        out.append(Paragraph(re.sub(r"\[([^]]+)\]\((https?://[^)]+)\)", r'<link href="\2" color="blue">\1</link>', para), B))
    return out


def build_story():
    sc, sc_src = results("short_circuit.csv")
    af, af_src = results("arc_flash.csv")
    afm, _ = results("arc_flash_maintenance.csv")
    lfb = rd(os.path.join(ROOT, "calcs", "out", "load_flow_buses.csv"))
    lfr = rd(os.path.join(ROOT, "calcs", "out", "load_flow_branches.csv"))
    ms = rd(os.path.join(ROOT, "calcs", "out", "motor_start.csv"))
    ats = rd(os.path.join(ROOT, "calcs", "out", "transfer_switches.csv"))
    co = rd(os.path.join(ROOT, "tcc", "coordination.csv"))
    gf = rd(os.path.join(ROOT, "tcc", "coordination_ground_fault.csv"))
    st = rd(os.path.join(ROOT, "tcc", "settings.csv"))
    wc = rd(os.path.join(ROOT, "arc-flash", "PS-04_Arc_Flash_Worst_Case.csv"))
    mit = rd(os.path.join(ROOT, "arc-flash", "PS-04_Mitigation.csv"))
    cp = rd(os.path.join(ROOT, "calcs", "out", "conductor_protection.csv"))

    s = []
    # ---------------- cover
    s += [Spacer(1, 1.6 * inch),
          Paragraph(TITLE, ParagraphStyle("T", parent=H1, fontSize=22, alignment=TA_CENTER, leading=27)),
          Spacer(1, 0.15 * inch),
          Paragraph("Short-circuit, protective device coordination, arc-flash and load-flow study",
                    ParagraphStyle("ST", parent=B, fontSize=12, alignment=TA_CENTER)),
          Paragraph("Reported in the order of SUCF Program Directive 26-2 (June 2022)",
                    ParagraphStyle("ST2", parent=B, fontSize=10, alignment=TA_CENTER, textColor=colors.HexColor("#555555"))),
          Spacer(1, 0.6 * inch),
          Paragraph(f"Fictional four-story science building, fictional State campus, upstate New York<br/>"
                    f"13.2 kV campus service, 2,000 kVA transformer, 480Y/277 V and 208Y/120 V, 500 kW standby generator<br/><br/>"
                    f"Prepared by {AUTHOR} &nbsp;|&nbsp; {DATE} &nbsp;|&nbsp; Revision 2",
                    ParagraphStyle("C", parent=B, alignment=TA_CENTER)),
          Spacer(1, 1.2 * inch),
          Paragraph(f"<b>{NOTE}</b> This is self-directed study work. It is not engineering experience, it is not "
                    "sealed, and no real facility should use its numbers. SUCF 26-2 and Onondaga County's standard both "
                    "require a licensed professional engineer to perform the study.",
                    ParagraphStyle("W", parent=B, alignment=TA_CENTER, textColor=colors.HexColor("#C00000"))),
          Spacer(1, 0.2 * inch),
          Paragraph(f"Short circuit results: {sc_src}. Arc flash results: {af_src}. "
                    "Section 6 compares EasyPower with the independent hand model.",
                    ParagraphStyle("R", parent=SM, alignment=TA_CENTER)),
          PageBreak()]

    # ---------------- executive summary
    s.append(Paragraph("1. Executive summary", H1))
    msg = {r["scenario"]: r for r in sc if r["bus"] == "MSG-1"}
    fails = [r for r in sc if r["check"] != "ok"]
    t1 = [r for r in lfr if r["branch"] == "T-1" and r["scenario"] == "S1-MAX"][0]
    g1 = [r for r in lfr if r["branch"] == "C-G1" and r["scenario"] == "S3-GEN"]
    g1_kva = float(g1[0]["kva"]) if g1 else 0
    vmin = min(lfb, key=lambda r: float(r["v_pu"]))
    sef = max((r for r in ms if r["motor"] == "SEF-1"), key=lambda r: float(r["dip_pct"]))
    sef_g = [r for r in ms if r["motor"] == "SEF-1" and r["bus"] == "G-1"][0]
    p1 = [r for r in ms if r["motor"] == "P-1" and r["bus"] == "MSG-1"][0]
    worst = max(wc, key=lambda r: float(r["ie_cal_cm2"]))
    hi = [r for r in wc if float(r["ie_cal_cm2"]) >= 8.0]
    req = [r for r in co if r["requirement"].startswith("NEC")]
    req_ok = [r for r in req if r["result"].startswith("selective")]
    req_tab = [r for r in req if r["result"].startswith("overlap")]
    fault = msg["S1-MAX"]
    adjusted_three_phase = float(fault["i3_sym_ka"]) * float(fault["mf"])
    sbp = {r["scenario"]: r for r in af if r["location"] == "SBP-1"}
    utility, generator = sbp["S1-MAX"], sbp["S3-GEN"]
    bullets = [
        f"<b>Equipment duty.</b> At MSG-1 on maximum utility power, the three phase symmetrical current is "
        f"{fault['i3_sym_ka']} kA (about {adjusted_three_phase:.1f} kA adjusted). The line to ground fault "
        f"governs at {fault['ilg_sym_ka']} kA symmetrical and {float(fault['duty_ka_adj']):.2f} kA adjusted "
        f"(X/R {fault['xr']}). That leaves no margin on a 42 kA rating, so the study specifies 65 kA gear for the 480 V distribution. "
        + ("Every other bus is within its rating except: " + "; ".join(
            f"{r['bus']} ({r['scenario']}) {f1(r['duty_ka_adj'])} kA on a {f1(r['rating_ka'])} kA rating" for r in fails)
           + ". Recommendation: raise the RP-1 panel to 22 kA (or 14 kA fully rated) or lengthen C-RP1. "
           if fails else "Every bus is within its rating. ")
        + "Two buses pass with little margin, both at 96% of their rating in EasyPower: TOS-PRI (21.0 kA on 22 kA) and RP-2 "
        "(9.6 kA on 10 kA). The transfer switches need a withstand and closing rating of at least "
        + ", ".join(f"{max(int(r['min_wcr_ka']) for r in ats if r['ats'] == a)} kA ({a})" for a in dict.fromkeys(r["ats"] for r in ats))
        + " with the breaker ahead of them. At ATS-SB and ATS-OS that is 97% and 94% used, so specify 35 or 42 kA there.",
        f"<b>Coordination.</b> 52-F is set above the T-1 fuses (SEL-751A, pickup 600 A, U4 extremely inverse, TD 5, instantaneous 4,000 A); "
        "CB-G1's short-time element (4,000 A) is delayed 0.2 s behind the EDP-1 feeder instantaneous trips, which have the same "
        f"pickup. For phase faults, of {len(req)} pairs that NEC 700.32, 701.32 and 620.62 require to coordinate selectively, "
        f"{len(req_ok)} are selective on the curves and {len(req_tab)} overlap only in the molded-case instantaneous region, "
        "where the manufacturer's tested selectivity tables must confirm them (or the device types change). Two gaps are open. "
        "<b>Ground faults:</b> the feeders without ground-fault protection, among them the legally required standby feeder "
        "CB-SBN (1.2 to 4.0 kA), can let MAIN-1 open first (C-16). <b>Generator faults:</b> G-1's current falls below 4,000 A in "
        "about 0.01 s, so neither CB-G1's short-time element nor the 400 A feeders' instantaneous trips can be counted on (C-17). "
        "See section 3.",
        f"<b>Arc flash (IEEE 1584-2018).</b> {len(hi)} locations reach 8 cal/cm² or more in their worst scenario; "
        f"the worst is {worst['location']} at {f1(worst['ie_cal_cm2'])} cal/cm² ({worst['worst_scenario']}), the MSG-1 main "
        "line side, which only the 13.2 kV devices can clear. Maintenance-mode settings (MAIN-1 and CB-DP1 ERMS per NEC "
        "240.87, CB-G1 ERMS, a 52-F maintenance group and an arc-flash relay at MSG-1) bring the 480 V and 13.2 kV "
        "locations below 8 cal/cm², except the generator terminals (G1-TERM, 11.2 cal/cm²), which no breaker can clear: shut "
        "G-1 down and lock it out before opening that compartment. At RP-4, LAB-1, OSP-2 and the T-2, T-3 and TX-OS "
        "secondaries EasyPower finds that the arcing current is below the thermal-magnetic instantaneous pickups, or inside "
        "their tolerance band (RP-4, LAB-1), so the 2 s cap governs "
        "(9 to 33 cal/cm²); electronic-trip devices with maintenance mode are recommended there, with values after mitigation "
        f"still to be calculated (review comment C-13). MSG-1 drops from {f1([r for r in wc if r['location']=='MSG-1'][0]['ie_cal_cm2'])} to "
        f"{f1([r for r in wc if r['location']=='MSG-1'][0]['maintenance_ie_cal_cm2'])} cal/cm².",
        f"<b>Source comparison at SBP-1.</b> Maximum utility power gives {utility['ie_cal_cm2']} cal/cm² "
        f"with {utility['clearing_device']} clearing in {utility['t_clear_s']} s. On generator power the lower "
        f"arcing current trips no device within {generator['t_clear_s']} s. Applying the {generator['t_used_s (2 s cap)']} s exposure duration gives "
        f"{generator['ie_cal_cm2']} cal/cm² at the same panel and working distance.",
        f"<b>Load flow.</b> T-1 carries {f1(t1['kva'])} kVA ({f1(t1['loading_pct (source: pf)'])}% of 2,000 kVA) and G-1 "
        f"{g1_kva:.0f} kVA ({100 * g1_kva / S.GENERATOR['kva']:.0f}% of 625 kVA), matching the plan's 70% and 60% targets. "
        f"The lowest bus voltage is {float(vmin['v_pu']):.3f} pu at {vmin['bus']} ({vmin['scenario']}), with T-1 and T-2 "
        "on their -2.5% taps.",
        f"<b>Motor starting.</b> Starting the 75 hp pump P-1 across the line on the minimum utility source dips MSG-1 by "
        f"{f1(p1['dip_pct'])}%. Starting the 50 hp smoke exhaust fan on the generator dips G-1 by {f1(sef_g['dip_pct'])}% "
        f"and its own terminals by {f1(sef['dip_pct'])}%; within the usual 15 to 20% limit at the generator, but the "
        "generator vendor should confirm with the actual alternator and the elevator drives' undervoltage ride-through.",
        "<b>Conductor protection (NEC 240.4).</b> The study found the T-2 secondary conductors (3 sets of 350 kcmil, "
        "930 A) undersized for the 1,000 A main above 800 A, and the TX-OS primary conductor (4 AWG) under its 125 A "
        "breaker. Both were corrected in revision 1 (3 sets of 500 kcmil; 1 AWG).",
    ]
    for b in bullets:
        s.append(Paragraph("• " + b, B))
    s.append(Paragraph("Recommendations", H2))
    recs = [
        "Specify MSG-1, DP-1, MCC-1, CH-1 and the 480 V distribution at 65 kA; do not apply series ratings at MSG-1.",
        "Raise RP-1 to 22 kA interrupting rating (or confirm a tested series combination with MAIN-DP2 and label it per NEC 110.22(C)).",
        "Specify transfer switches with a withstand and closing rating, for the specific upstream breaker, of at least the values in section 2 (C-19).",
        "Provide energy-reducing maintenance switching (NEC 240.87) on MAIN-1 and CB-DP1, and a maintenance switch on CB-G1. Open the generator terminal compartment only with G-1 shut down and locked out (C-18).",
        "Provide an arc-flash detection relay in MSG-1 (light sensors in the main section, current supervision) tripping 52-F, and a 52-F maintenance setting group; until then, work on the MSG-1 main line side only de-energized.",
        "Set MAIN-DP2 and MAIN-LAB1 instantaneous trips to 5x (MAIN-DP2 then clears DP-2 in 0.05 s).",
        "Provide electronic-trip breakers with maintenance mode for CB-T2, CB-T3 and CB-TOS (transformer secondaries and 208 V panel line sides), and for CB-RP4 and the LAB-1 and OSP-2 mains, set to trip below the reduced arc current with their tolerance included; recalculate in EasyPower (C-13).",
        "Obtain the manufacturer's tested selectivity tables for every emergency and legally required standby pair that overlaps in the instantaneous region (section 3.3), or change those devices.",
        "Give the MSG-1 feeders ground-fault elements that clear before MAIN-1 (as CB-DP1 has), starting with the transfer-switch feeders; the thermal-magnetic ones become electronic-trip breakers (C-16).",
        "Protect the generator circuits for G-1's sustained current: electronic feeder breakers with a short-time pickup near 1,500 A, voltage-restrained overcurrent, or the generator controller's own protection curve, settled on the vendor's decrement curve (C-17).",
        "Recheck the 52-F pickup and the margin between MAIN-1 and the T-1 fuses on the manufacturer's curves in the next EasyPower run (C-20).",
        "Confirm the utility (campus) fault duty, the campus main relay settings (A-14) and all equipment data in a construction-phase update, as SUCF 26-2 requires.",
    ]
    for i, r in enumerate(recs, 1):
        s.append(Paragraph(f"{i}. {r}", B))
    s.append(Paragraph("Study basis and assumptions", H2))
    s.append(Paragraph(
        f"Source: {S.UTILITY['mva_max']:.0f} MVA maximum and {S.UTILITY['mva_min']:.0f} MVA minimum three-phase fault duty at the "
        "13.2 kV campus bus. Scenarios: " + "; ".join(f"<b>{k}</b> {v['desc']}" for k, v in S.SCENARIOS.items()) +
        ". Codes: 2025 Uniform Code of New York State (outside New York City) with the NEC edition it references, NFPA 70E "
        "(2027), IEEE 1584-2018, IEEE 242, SUCF 26-2 and Onondaga County's 'Arc Flash Analysis for New Installations'. "
        "Every input and its source are in the data book (PS-00).", B))
    s.append(table(["No.", "Assumption"], [(a.split(" ", 1)[0], a.split(" ", 1)[1]) for a in S.ASSUMPTIONS], [0.45, 6.4]))
    s.append(PageBreak())

    # ---------------- short circuit
    s.append(Paragraph("2. Short-circuit study and equipment duty", H1))
    s.append(Paragraph(
        f"Source of results: {sc_src}. ANSI/IEEE C37 method: symmetrical first-cycle (momentary/interrupting) "
        "currents with pre-fault voltage 1.0 pu. Low-voltage duties are adjusted for X/R above the test X/R of the device "
        "(6.6 for power circuit breakers and switchgear; for molded-case breakers 4.9 with an interrupting rating above 20 kA, "
        "3.18 above 10 kA, 1.73 at 10 kA and below), with the first-peak form of the factor. Line-to-ground faults are reported on the solidly grounded 480 V and 208 V systems. "
        "NEC 110.9 and 110.10 require every device and assembly to be rated for the available fault current.", B))
    rows = []
    for r in sc:
        rows.append([r["scenario"], r["bus"], f"{float(r['kv']) * 1000:.0f}" if float(r["kv"]) < 1 else r["kv"],
                     r["i3_sym_ka"], r["ilg_sym_ka"] or "-", r["xr"], r["mf"], r["duty_ka_adj"], r["rating_ka"],
                     r["pct_of_rating"], r["check"]])
    s.append(table(["Scenario", "Bus", "V / kV", "3-ph sym kA", "L-G sym kA", "X/R", "MF", "Duty kA", "Rating kA",
                    "% of rating", "Check"], rows, [0.65, 0.9, 0.5, 0.65, 0.65, 0.45, 0.45, 0.6, 0.6, 0.6, 0.5],
                   flag_col=10))
    s.append(Spacer(1, 4))
    s.append(KeepTogether([
        Paragraph("Transfer switches", H2),
        Paragraph("A transfer switch must withstand the fault current until the breaker ahead of it clears, and may close into "
                  "the fault (UL 1008). No switch model is selected in this study, so the table gives the duty at each side and "
                  "the smallest common rating step that covers it, in the hand model and in EasyPower. The switch's rating is the "
                  "one its manufacturer gives for the specific upstream breaker, and it must cover the higher of the two sides. "
                  "30 kA is the minimum for ATS-SB (29.2 kA, 97%) and ATS-OS (28.2 kA, 94%); 35 or 42 kA is recommended, so that a "
                  "small change in the source or the cable length does not use up the margin.", B),
        table(["ATS", "A", "NEC article", "Side", "Scenario", "3-ph kA", "L-G kA", "EasyPower 3-ph kA", "Duty kA",
               "Upstream breaker", "Rating needed kA"],
              [[r["ats"], r["amps"], r["nec_article"], r["side"], r["scenario"], r["i3_sym_ka"], r["ilg_sym_ka"],
                r["ezp_i3_sym_ka"], r["duty_ka_adj"], r["upstream_device"], r["min_wcr_ka"]] for r in ats],
              [0.6, 0.35, 0.95, 0.7, 0.65, 0.5, 0.5, 0.65, 0.5, 0.95, 0.6])]))
    s.append(Paragraph("Conductor protection (NEC 240.4, 430.22, 445.13, 240.101)", H2))
    s.append(table(["Cable", "Size", "Sets", "Ampacity A", "Device", "Device A", "Rule", "Check"],
                   [[r["cable"], r["size"], r["sets"], r["ampacity_a"], r["device"], r["device_a"], r["rule"],
                     r["check"]] for r in cp], [0.6, 0.55, 0.4, 0.65, 0.8, 0.6, 2.6, 0.5], flag_col=7))
    s.append(PageBreak())

    # ---------------- coordination
    s.append(Paragraph("3. Protective device coordination study", H1))
    s.append(Paragraph(
        "Method: IEEE 242 practice. Each time-current plot shows the device curves at one reference voltage with the "
        "benchmarks SUCF 26-2 lists: transformer through-fault damage curves (IEEE C57.12.59, dry type) and inrush, cable "
        "damage curves (ICEA P-32-382), motor starting curves and the maximum available fault current. The plots "
        "follow this section (TCC-01 to TCC-10). Coordination is a balance: the 52-F time dial and the CB-G1 short-time "
        "pickup were raised for selectivity, which lengthened arc-flash clearing at LIS-1 and at "
        "EDP-1 on the generator; section 4 recovers that with maintenance-mode settings.", B))
    s.append(Paragraph("3.1 Settings table", H2))
    s.append(table(["Device", "Type", "Line bus", "Load bus", "Rating A", "Settings"],
                   [[r["device"], r["type"], r["line_bus"], r["load_bus"], r["rating_a"], r["settings (hand model)"]]
                    for r in st], [0.8, 0.5, 0.85, 0.85, 0.55, 3.35]))
    s.append(Paragraph("3.2 Ground-fault protection", H2))
    s.append(Paragraph(
        "MAIN-1 (3,000 A, 480Y/277 V service disconnect) has equipment ground-fault protection at 1,200 A, 0.3 s, within "
        "NEC 230.95(A) (1,200 A maximum, 1 s at 3,000 A). CB-DP1 (1,200 A) needs none under NEC 215.10 Exception 2 "
        "because MAIN-1 provides it, but it is given 600 A at 0.1 s so a DP-1 ground fault does not open the whole "
        "building (TCC-10). The generator breaker and the emergency system need ground-fault indication only "
        "(NEC 700.6(D), 701.6(D)), not tripping.", B))
    s.append(Paragraph(
        "The other feeders from MSG-1 have no ground-fault element, only phase elements. A ground fault of 1,200 A or more that "
        "is below a feeder's fast phase trip therefore opens MAIN-1 first and takes the whole building off the normal source. "
        "The table compares the upstream ground-fault element with everything the downstream breaker has. The generator then "
        "picks up the emergency and standby panels, but the feeders of ATS-LS and ATS-SB are not selective with the main over "
        "the full range of overcurrents. The fix is a faster ground-fault element on each feeder (C-16).", B))
    s.append(table(["Upstream", "Downstream", "Fault bus", "Requirement", "Upstream GF pickup A", "GF clears s",
                    "Feeder has GF", "Max L-G kA", "Gap kA", "Result"],
                   [[r["upstream"], r["downstream"], r["fault_bus"], r["requirement"], r["upstream_gf_pickup_a"],
                     r["upstream_gf_clear_s"], r["downstream_has_gf"], r["max_lg_fault_ka"],
                     f"{r['overlap_from_ka']} to {r['overlap_to_ka']}" if r["overlap_from_ka"] else "-", r["result"]] for r in gf],
                   [0.65, 0.85, 0.65, 0.95, 0.65, 0.5, 0.55, 0.5, 0.75, 0.95], flag_col=9))
    s.append(Paragraph("3.3 Selective coordination of the emergency, standby and elevator feeders", H2))
    s.append(Paragraph(
        "NEC 700.32 (emergency, ATS-LS), 701.32 (legally required standby, ATS-SB) and 620.62 (elevators) require "
        "selective coordination of the overcurrent devices for the full range of overcurrents, from both the normal and "
        "the generator source. Article 702 (ATS-OS) does not. The screen below compares the devices for phase faults, up to the "
        "maximum current that passes through the downstream device. 'Overlap in the instantaneous region' means both molded-case breakers "
        "trip instantaneously at that current; such pairs can still be selective by the manufacturer's tested tables, which "
        "the final study must cite, and otherwise need electronic-trip breakers with short-time delay or fuses.", B))
    s.append(table(["Upstream", "Downstream", "Fault bus", "Scenarios", "Requirement", "Max current kA",
                    "First overlap kA", "Result"],
                   [[r["upstream"], r["downstream"], r["fault_bus"], r["scenarios"], r["requirement"], r["max_through_ka"],
                     r["first_overlap_ka"] or "-", r["result"]] for r in co],
                   [0.7, 0.85, 0.65, 0.8, 0.95, 0.55, 0.6, 1.8], flag_col=7))
    s.append(Paragraph(
        "<b>Generator source.</b> The pairs above are compared at the first-cycle current. With the typical decrement curve on "
        "TCC-07, G-1's current falls below 4,000 A in about 0.01 s and settles near 2,260 A, so CB-G1's short-time element and "
        "the 400 A feeders' instantaneous trips (both 4,000 A) cannot be counted on. The thermal elements then take about 34 s "
        "(feeder) and 54 s (CB-G1): still in the right order, but slow. Until the devices are changed, the generator controller "
        "has to clear such a fault (C-17).", B))
    s.append(Paragraph(
        "<b>T-1 fuses.</b> F-T1 is drawn through the clearing times of EasyPower's library curve. MAIN-1 clears a bolted fault at "
        "MSG-1 only about 0.01 s before the fuses start to melt, so this pair must be confirmed on the manufacturer's curves. The "
        "52-F pickup of 600 A has room to come down to about 450 A (C-20). Above 4,000 A the instantaneous element of 52-F decides in "
        "about one cycle, before the fuse has cleared, so both open. No other load is lost, because 52-F feeds only T-1.", B))
    s.append(Paragraph(
        "<b>T-1 damage curve.</b> On TCC-01 the fuses are faster than T-1's damage curve above about 510 A at 13.2 kV, and above about "
        "650 A for a secondary line-to-ground fault. That covers every bolted and arcing fault calculated on the secondary "
        "(690 to 1,320 A through T-1). Below that the drawn fuse curve is a straight line between the "
        "E-rating point and EasyPower's first point, which is slower than the real fuse; the manufacturer's curve has to show "
        "whether the fuses protect T-1 there (C-20).", B))
    s.append(Paragraph("[TCC-01 to TCC-10 follow.]", SM))
    s.append(PageBreak())
    tcc_marker = len(s)

    # ---------------- arc flash
    s.append(Paragraph("4. Arc-flash hazard study", H1))
    s.append(Paragraph(
        f"Source of results: {af_src}. IEEE 1584-2018 model, vertical conductors in a box (VCB), gaps, enclosure sizes "
        "and working distances from IEEE 1584-2018 Tables 8 and 10. Each location is calculated at the full and the reduced "
        "arcing current (the variation factor) and the higher energy is reported; the clearing time comes from the device "
        "that sees the arcing current through it. Clearing time is capped at 2 s where a worker can move away (IEEE "
        "1584-2018 6.9.1). Each scenario is calculated and the worst case is labeled, as Onondaga County requires minimum and maximum "
        "cases. Every location at 8 cal/cm² or more gets a mitigation review (Onondaga County trigger). The maintenance-mode "
        "and mitigated values are from the hand model. The maintenance value in 4.1 is the highest of the three scenarios, at the "
        "same working distance as the normal value. It is left blank where maintenance mode does not shorten the clearing time, "
        "and where EasyPower found that the normal device does not clear within 2 s, because those values must be recalculated in "
        "EasyPower with the new devices (C-13).", B))
    s.append(Paragraph("4.1 Worst case at each location", H2))
    s.append(table(["Location", "Description", "Worst scenario", "Ibf kA", "Iarc kA", "Cleared by", "t s",
                    "IE cal/cm²", "AFB in", "Maint. mode IE"],
                   [[r["location"], r["description"], r["worst_scenario"], r["ibf_ka"], r["iarc_ka"],
                     r["clearing_device"], r["t_clear_s"], r["ie_cal_cm2"], r["afb_in"], r["maintenance_ie_cal_cm2"]]
                    for r in wc], [0.65, 1.75, 0.6, 0.45, 0.45, 0.85, 0.45, 0.55, 0.45, 0.55]))
    s.append(Paragraph("4.2 Mitigation review (8 cal/cm² and above)", H2))
    s.append(table(["Scenario", "Location", "IE cal/cm²", "Cleared by", "Mitigation", "Mitigated IE", "Mitigated by"],
                   [[r["scenario"], r["location"], r["ie_cal_cm2"], r["clearing_device"], r["mitigation"],
                     r["ie_mitigated_cal_cm2"], r["mitigated_by"]] for r in mit],
                   [0.6, 0.6, 0.6, 0.7, 2.8, 0.6, 0.95], flag_col=4))
    s.append(Paragraph("4.3 Labels", H2))
    s.append(Paragraph(
        "Labels follow NFPA 70E 130.5(H): nominal voltage, arc-flash boundary, available incident energy with its working "
        "distance (the PPE-category method is not used on the same label), minimum arc rating of clothing, the shock "
        "approach boundaries and the date and study reference; NEC 110.16 requires the field marking. Locations above "
        "40 cal/cm² carry a DANGER header and no PPE rating: they are to be worked only de-energized. A panel with its own main also "
        "shows the energy on the line side of that main, which the main cannot clear. Sample labels "
        "for every location are in arc-flash/PS-04_Sample_Labels.pdf; the first page is appended to this report.", B))
    s.append(PageBreak())

    # ---------------- load flow (PS-05)
    s.append(Paragraph("5. Load-flow, voltage-drop and motor-starting study (PS-05)", H1))
    s.append(Paragraph(
        "Newton-Raphson load flow with constant-kVA loads, the 13.2 kV campus bus at 1.00 pu (generator at 1.00 pu in S3) "
        "and T-1 and T-2 on their -2.5% primary taps. Motor starting: the motor is replaced by its locked-rotor impedance "
        "(6 x FLA at 0.25 pf) with the source behind its Thevenin impedance (generator X'd 0.25 pu).", B))
    s.append(Paragraph("5.1 Bus voltages (pu)", H2))
    buses = []
    seen = []
    for r in lfb:
        if r["bus"] not in seen:
            seen.append(r["bus"])
    byk = {(r["scenario"], r["bus"]): r for r in lfb}
    for b in seen:
        buses.append([b] + [f"{float(byk[(sc_, b)]['v_pu']):.4f}" if (sc_, b) in byk else "-" for sc_ in S.SCENARIOS])
    s.append(table(["Bus"] + list(S.SCENARIOS), buses, [1.2, 1.0, 1.0, 1.0]))
    s.append(Paragraph("5.2 Transformer and cable loading", H2))
    s.append(table(["Scenario", "Branch", "From", "To", "A", "kVA", "kW", "kvar", "Rating", "Loading %"],
                   [[r["scenario"], r["branch"], r["from"], r["to"], r["amps"], r["kva"], r["kw"], r["kvar"],
                     r["rating (A or kVA)"], r["loading_pct (source: pf)"]] for r in lfr if float(r["kva"]) > 0.05],
                   [0.6, 0.6, 0.85, 0.85, 0.5, 0.55, 0.55, 0.55, 0.6, 0.6]))
    s.append(Paragraph("5.3 Motor starting voltage dip", H2))
    s.append(table(["Scenario", "Motor", "hp", "Bus", "V before pu", "V during pu", "Dip %"],
                   [[r["scenario"], r["motor"], r["hp"], r["bus"], r["v_before_pu"], r["v_during_pu"], r["dip_pct"]]
                    for r in ms], [0.8, 0.6, 0.5, 0.9, 0.9, 0.9, 0.7]))
    s.append(PageBreak())

    # ---------------- hand checks
    s.append(Paragraph("6. Verification (PS-06)", H1))
    s.append(Paragraph(
        "An independent per-unit model (calcs/network.py: bus impedance matrix with sequence networks, Newton-Raphson load "
        "flow, IEEE 1584-2018 through the open-source arcflash library verified against the standard's Annex D examples) "
        "supplies the reference values for comparison. The workbook PS-06 carries live per-unit fault calculations at MSG-1, DP-2 and "
        "EDP-1, transformer full-load currents, a feeder voltage drop and an arc-flash check, with fields for EasyPower values "
        "beside them. The plan's gate: three bus fault currents within about 5%, or the difference explained.", B))
    cmp_path = os.path.join(ROOT, "easypower", "comparison.csv")
    if os.path.exists(cmp_path):
        cm = rd(cmp_path)
        notes_path = os.path.join(ROOT, "easypower", "comparison_notes.md")
        if os.path.exists(notes_path):
            with open(notes_path) as f:
                s += markdown(f.read())
        cols = [("scenario", "Scen."), ("bus", "Bus"), ("side", "Side"), ("ezp_ibf_ka", "EZP Ibf kA"),
                ("hand_ibf_ka", "Hand Ibf kA"), ("ibf_diff_pct", "Diff %"), ("ezp_device", "EZP device"),
                ("ezp_arc_time_s", "EZP t s"), ("hand_time_s", "Hand t s"), ("ezp_ie_cal_cm2", "EZP cal/cm²"),
                ("hand_ie_cal_cm2", "Hand cal/cm²")]
        s.append(table([c[1] for c in cols], [[r.get(k, "") for k, _ in cols] for r in cm if r["ezp_ie_cal_cm2"]],
                       [0.55, 0.75, 0.55, 0.6, 0.6, 0.45, 0.95, 0.5, 0.5, 0.6, 0.6]))
    else:
        s.append(Paragraph("EasyPower comparison: pending the EasyPower run (easypower/comparison.csv).", SM))
    s.append(Paragraph("7. One-line diagram (PS-01)", H1))
    if os.path.isfile(os.path.join(ROOT, "easypower", "one-line.pdf")):
        s.append(Paragraph("The EasyPower one line is appended to this report.", B))
    else:
        s.append(Paragraph("The PS-01 data entry sheet is available in the repository. "
                           "The EasyPower one line export is pending.", B))
    return s, tcc_marker


def main():
    story, _ = build_story()
    body = io.BytesIO()
    doc = SimpleDocTemplate(body, pagesize=letter, leftMargin=0.6 * inch, rightMargin=0.6 * inch,
                            topMargin=0.6 * inch, bottomMargin=0.75 * inch, title=f"PS-07 {TITLE}", author=AUTHOR,
                            subject=NOTE)
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    body.seek(0)
    main_pdf = PdfReader(body)

    # find the page with the TCC marker text and insert the plots after it
    marker_page = None
    for i, p in enumerate(main_pdf.pages):
        if "[TCC-01 to TCC-10 follow.]" in (p.extract_text() or ""):
            marker_page = i
    w = PdfWriter()
    tcc_pdf = os.path.join(ROOT, "easypower", "tcc.pdf")
    if not os.path.exists(tcc_pdf):
        tcc_pdf = os.path.join(ROOT, "tcc", "PS-03_TCC_Hand_Model.pdf")
    for i, p in enumerate(main_pdf.pages):
        w.add_page(p)
        if i == marker_page:
            for tp in stamp_pdf(tcc_pdf, "") if "easypower" in tcc_pdf else PdfReader(tcc_pdf).pages:
                w.add_page(tp)
    labels = os.path.join(ROOT, "arc-flash", "PS-04_Sample_Labels.pdf")
    if os.path.exists(labels):
        w.add_page(PdfReader(labels).pages[0])
    ol = os.path.join(ROOT, "easypower", "one-line.pdf")
    if os.path.exists(ol):
        for p in stamp_pdf(ol, "PS-01 one-line (EasyPower)"):
            w.add_page(p)
    w.add_metadata({"/Title": f"PS-07 {TITLE}", "/Author": AUTHOR, "/Subject": NOTE})
    out = os.path.join(HERE, "PS-07_Study_Report.pdf")
    with open(out, "wb") as f:
        w.write(f)
    print(out, len(w.pages), "pages")


if __name__ == "__main__":
    main()
