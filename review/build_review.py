"""PS-08 owner's review file: the study checked line by line against SUCF Program Directive 26-2 and
Onondaga County's arc-flash standard, a comment log written as the State's reviewer, and a one-page scope
of work for hiring a consultant to do such a study.

Output: review/PS-08_Owners_Review_File.pdf and review/checklist.csv

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import datetime
import os
import sys

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import requirements as R  # noqa: E402

NOTE = "Portfolio study of a fictional system. Not a sealed engineering study."
DATE = os.environ.get("STUDY_DATE", datetime.date.today().isoformat())
EP = os.path.exists(os.path.join(ROOT, "easypower", "one-line.pdf"))

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=15, textColor=colors.HexColor("#1F4E79"), spaceAfter=6)
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=11.5, textColor=colors.HexColor("#1F4E79"), spaceBefore=8)
B = ParagraphStyle("B", parent=ss["BodyText"], fontSize=9.2, leading=12.2, spaceAfter=5)
CELL = ParagraphStyle("CELL", parent=B, fontSize=7.3, leading=8.8, spaceAfter=0)
CELLB = ParagraphStyle("CELLB", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)

PENDING_EP = "Pending EasyPower"
# Reviewer's status and note for each item. Items that rest on the EasyPower outputs are pending until those exist.
SUCF_STATUS = {
    "S1": ("Met with comment", "All buses tabulated against ratings; RP-1 exceeds 10 kA (comment C-1)."),
    "S2": ("Met with comment", "Selective on the curves except molded-case instantaneous overlaps; tested tables needed (C-4)."),
    "S3": ("Met", "Label for every location, worst case of three scenarios."),
    "S4": ("Met", "Scope of work (section 3) calls for a design-phase and a construction-phase study."),
    "S5": ("Not met", "Self-directed portfolio study; the note on every page says so."),
    "S6": ("Met" if EP else PENDING_EP, "EasyPower, an industry-recognized program; SKM and ETAP are examples only."),
    "S7": ("Met", "PS-07 follows the directive's order; load flow and verification follow as added sections."),
    "S8": ("Met", "Single PDF."),
    "S9": ("Met", "Construction-phase requirements are in the scope of work."),
    "S10": ("Met with comment", "Campus main 52-M shown as an assumed device (A-14); utility device not modelled (C-6)."),
    "S11": ("Met" if EP else PENDING_EP, "52-F and C-1 on the one-line."),
    "S12": ("Met" if EP else PENDING_EP, "LIS-1 with 150E fuses."),
    "S13": ("Met" if EP else PENDING_EP, ""),
    "S14": ("Met" if EP else PENDING_EP, ""),
    "S15": ("Met with comment", "Conductor data in PS-00; conduit type assumed PVC (A-4)."),
    "S16": ("Met" if EP else PENDING_EP, ""),
    "S17": ("Met" if EP else PENDING_EP, ""),
    "S18": ("Met" if EP else PENDING_EP, ""),
    "S19": ("Met" if EP else PENDING_EP, ""),
    "S20": ("Met" if EP else PENDING_EP, ""),
    "S21": ("Met", "Three scenarios: utility maximum, utility minimum, generator."),
    "S22": ("Met", "Three-phase at every bus; line-to-ground on 480 V and 208 V."),
    "S23": ("Met", "Utility, generator and motor contributions; VFD motors excluded with the reason (A-9)."),
    "S24": ("Met", "Sixteen numbered assumptions and an executive summary."),
    "S25": ("Met", "Duty versus rating with the X/R adjustment; failures flagged."),
    "S26": ("Met", "Data book PS-00 and the result tables."),
    "S27": ("Met", "Settings table PS-03."),
    "S28": ("Met", "No paralleling or co-generation: reverse power not applicable. Generator ground-fault indication only."),
    "S29": ("Met", "Section 3 explains the selectivity and arc-flash trade-offs."),
    "S30": ("Met", "Ten plots of series devices."),
    "S31": ("Met with comment", "Damage, inrush, cable, motor and generator decrement curves; decrement uses typical constants (C-7)."),
    "S32": ("Met", "Each plot states its reference voltage."),
    "S33": ("Partly met", "Plots name each device in the legend; partial one-lines come from EasyPower (C-8)."),
    "S34": ("Partly met" if not EP else "Met", "Hand-model plots show settings but not manufacturer and model; the EasyPower library plots do."),
    "S35": ("Met", "All devices new."),
    "S36": ("Met", "Section 3 discussion with NEC 700.32, 701.32 and 620.62."),
    "S37": ("Met", "IEEE 1584-2018; label data per NFPA 70E 130.5(H)."),
    "S38": ("Met", ""),
    "S39": ("Met", "Bolted and arcing current, clearing device and time, energy, boundary."),
    "S40": ("Met", "SBP-1: 10.3 cal/cm2 on generator power versus 0.6 on maximum utility power (EasyPower); see PS-07."),
    "S41": ("Met", "Mitigation review for every location at 8 cal/cm2 or more."),
}
ONON_STATUS = {
    "O1": ("Met", ""), "O2": ("Not met", "Portfolio study."), "O3": ("Not applicable", "Fictional system."),
    "O4": ("Met", "ANSI C37 method."), "O5": ("Met", "IEEE 242 practice."), "O6": ("Met", ""),
    "O7": ("Met with comment" if EP else "Not met", "The County specifies SKM; this study uses EasyPower 2026 (same class of program), with the hand model as an independent check."), "O8": ("Met", "S1-MAX and S2-MIN; labels from the highest."),
    "O9": ("Met", "Mitigation table PS-04."), "O10": ("Met", "S3-GEN."),
    "O11": ("Met", "Labels carry each listed item."), "O12": ("Partly met", "One label per bus; section counts need the real equipment."),
    "O13": ("Met", "Every panel labelled, including those under 1.2 cal/cm2."),
    "O14": ("Partly met" if EP else PENDING_EP, "EasyPower one-line exported to PDF (easypower/one-line.pdf, appended to PS-07); no separate AutoCAD one-line was drawn."), "O15": ("Not applicable", "Fictional system."),
    "O16": ("Met" if EP else PENDING_EP, "Report contents; input data report from EasyPower."),
    "O17": ("Met", "EasyPower scenario models (easypower/model/*.dez), CSV results and the Excel data book are in the repository."),
}

COMMENTS = [
    # id, reference, reviewer's comment, consultant's response, status
    ("C-1", "PS-02, RP-1", "RP-1 duty 10.5 kA exceeds its 10 kA rating (NEC 110.9). Provide a higher rating or a tested series combination.",
     "Recommend 22 kA (or 14 kA fully rated) for RP-1; series rating not used.", "Open: design change"),
    ("C-2", "PS-02, MSG-1", "MSG-1 line to ground adjusted duty is 42.10 kA. Confirm 65 kA equipment and the X/R basis.",
     "Three phase duty is 41.68 kA adjusted. The line to ground case governs; 65 kA specified for MSG-1, DP-1, MCC-1, CH-1.", "Closed"),
    ("C-3", "PS-04, T1-SEC", "MSG-1 main line side is above 40 cal/cm2 because only the 13.2 kV devices see it. What is the plan?",
     "Arc-flash relay AFR-MSG1 trips 52-F (4 cal/cm2 in maintenance mode); until installed, de-energized work only. DANGER label.", "Closed with action"),
    ("C-4", "PS-03, 3.3", "Five emergency/standby pairs overlap in the molded-case instantaneous region. NEC 700.32 and 701.32 need proof.",
     "Final study to cite the manufacturer's tested selectivity tables or change devices to electronic trip or fuses.", "Open: construction phase"),
    ("C-5", "PS-03, 52-F", "52-F was reset (SEL-751A, pickup 600 A, U4, TD 5, inst 4,000 A). Confirm with the campus that it still coordinates with 52-M.",
     "52-F backs up the T-1 fuses on a T-1 secondary fault in about 5.5 to 7.6 s (1.3 to 1.5 kA primary); 52-M (assumed 0.5 s definite time) must be checked by the campus.", "Open: campus data"),
    ("C-6", "PS-00, A-2/A-14", "Utility fault duty and campus main settings are assumptions. Obtain real data before construction.",
     "Agreed; scope of work requires it.", "Open: data"),
    ("C-7", "PS-03, TCC-07", "Generator decrement uses typical constants. Use the vendor's curve once the generator is bought.",
     "Agreed; A-6 records it.", "Open: submittal"),
    ("C-8", "PS-03", "Plots need partial one-lines and manufacturer data (SUCF 2.C.7, 2.C.8).",
     "EasyPower plots carry both; the hand-model plots are the check.", "Open until EasyPower plots" if not EP else "Closed"),
    ("C-9", "PS-04, S3-GEN", "EDP-1, G-1, SBP-1 and OSP-1 exceed 8 cal/cm2 on the generator. Why not lower CB-G1's short-time pickup?",
     "It would lose selective coordination with the EDP-1 feeders (700.32/701.32); maintenance switch on CB-G1 instead (0.3 cal/cm2).", "Closed"),
    ("C-10", "PS-05, SEF-1", "Smoke exhaust fan start on the generator dips G-1 12%. Confirm the elevator drives ride through.",
     "Within the usual 15-20% at the generator; vendor to confirm with the alternator data.", "Open: submittal"),
    ("C-11", "PS-02, conductors", "T-2 secondary (930 A) below the 1,000 A main; TX-OS primary 4 AWG below its 125 A breaker.",
     "Corrected: 3 sets 500 kcmil; 1 AWG.", "Closed"),
    ("C-13", "PS-04, EasyPower", "EasyPower gives 9 to 33 cal/cm2 at RP-4, LAB-1, OSP-2 and the T-2, T-3 and TX-OS secondaries, where the hand model had under 1.2. Explain and mitigate.",
     "IEEE 1584-2018 reduced arc current (variation factor) falls below the thermal-magnetic instantaneous pickups at 208 V, so the 2 s cap governs. The hand model's trip bands did not catch it. EasyPower results now govern the labels; mitigation in PS-04 (electronic-trip devices with maintenance mode on the 480 V transformer breakers and RP-4). Values after mitigation to be calculated.", "Open: design change"),
    ("C-14", "PS-03, 52-F", "The hand model used C37.112 extremely inverse with TD 5; the SEL-751A U4 curve divides A and B by 5. Which governs?",
     "SEL U4 (the relay). The hand model now uses the SEL constants. At 400 A pickup the relay would no longer clear the T-1 fuse band, so pickup is raised to 600 A (7.5 A secondary), TD 5, instantaneous 4,000 A kept; EasyPower and the hand model agree on the 52-F times.", "Closed"),
    ("C-15", "PS-06, S3-GEN", "EasyPower's generator fault current at EDP-1 is 19% below the hand model with the same data (625 kVA, X\"d 15%). Which is right?",
     "The import had typed the generator SYN-SP (salient pole without amortisseur), so EasyPower used 0.75 X'd = 18.75%. Corrected to SYN-SPA; EasyPower now gives 5.21 kA at EDP-1 versus 5.26 kA by hand (-0.9%). SBP-1 on generator power rises to 10.3 cal/cm2; labels updated. Vendor X\"d still to be confirmed at construction.", "Closed"),
    ("C-12", "PS-04, labels", "Confirm the label format against the 2027 edition of NFPA 70E once published text is available.",
     "Labels follow 130.5(H) content; 2027 text to be confirmed.", "Open"),
]

SCOPE = [
    ("Purpose", "Short-circuit, protective device coordination and arc-flash studies, with a load-flow and motor-starting "
                "check, for [building] on [campus], per SUCF Program Directive 26-2."),
    ("Phases", "Design phase: study from the design one-line, issued with the 95% construction documents. Construction "
               "phase: update with the approved equipment submittals before equipment is released for manufacture, and "
               "again with field data before energization; settings applied and labels installed before occupancy."),
    ("Qualifications", "Performed and sealed by a New York State licensed professional engineer with at least five years of "
                       "power system study experience, using industry-recognized software (EasyPower, SKM or ETAP)."),
    ("Data", "Utility (or campus) maximum and minimum fault duty and X/R, campus main relay settings, nameplate and "
             "submittal data for transformers, generator (with decrement curve), breakers, fuses, relays and motors; "
             "conductor sizes, lengths and raceways. Record every input and assumption in a data book."),
    ("Scenarios", "Utility at maximum and minimum fault duty, generator alone, and any other mode the transfer schemes allow. "
                  "Labels from the highest energy of all modes."),
    ("Short circuit", "ANSI C37 three-phase and line-to-ground duty at every bus, tabulated against ratings with X/R "
                      "adjustment; failures flagged with recommendations."),
    ("Coordination", "Log-log time-current plots per IEEE 242 with the SUCF benchmarks, a settings table, and a written "
                     "demonstration of selective coordination for NEC 700.32, 701.32, 620.62 and 695 circuits, citing "
                     "manufacturer tested tables where used."),
    ("Arc flash", "IEEE 1584-2018 at every location; mitigation review at 8 cal/cm2 and above; labels per NFPA 70E 130.5(H) "
                  "and ANSI Z535.4, printed and installed by the contractor."),
    ("Deliverables", "One PDF report in the directive's order; electronic model files and Excel exports; label files; "
                     "resubmittal after review comments within 14 days."),
    ("Schedule and fee", "[Weeks] after notice to proceed; lump sum per phase."),
]


def table(header, rows, widths, status_col=None):
    data = [[Paragraph(h, CELLB) for h in header]] + [[Paragraph(str(v), CELL) for v in r] for r in rows]
    t = Table(data, colWidths=[w * inch for w in widths], repeatRows=1)
    st = [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1F4E79")),
          ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#9FB3C8")),
          ("VALIGN", (0, 0), (-1, -1), "TOP")]
    if status_col is not None:
        for i, r in enumerate(rows, 1):
            v = r[status_col]
            c = {"Not met": "#F8D7DA", "Partly met": "#FFF3CD", PENDING_EP: "#E2E3E5",
                 "Met with comment": "#FFF9E6"}.get(v)
            if v.startswith("Open"):
                c = "#FFF3CD"
            if c:
                st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor(c)))
    t.setStyle(TableStyle(st))
    return t


def footer(c, doc):
    c.saveState()
    c.setFont("Helvetica", 7)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawString(0.6 * inch, 0.45 * inch, NOTE)
    c.drawRightString(7.9 * inch, 0.45 * inch, f"PS-08 Owner's review file | page {doc.page}")
    c.restoreState()


def main():
    rows_s = [(i, sec, req, where) + SUCF_STATUS[i] for i, sec, req, where in R.SUCF]
    rows_o = [(i, sec, req, where) + ONON_STATUS[i] for i, sec, req, where in R.ONONDAGA]
    with open(os.path.join(HERE, "checklist.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["id", "section", "requirement (paraphrased)", "answered by", "status", "reviewer note"])
        cw.writerows(rows_s + rows_o)
    s = [Paragraph("PS-08 Owner's review file", H1),
         Paragraph(f"Campus science building power system study, revision 1. Reviewed {DATE} by K. Fahrier, written as the "
                   "State owner's reviewer (the role of an SUCF or OGS engineer overseeing a consultant). Requirements are "
                   "paraphrased from SUCF Program Directive 26-2 (June 2022) and Onondaga County's 'Arc Flash Analysis for "
                   f"New Installations' (April 2016). <b>{NOTE}</b>", B)]
    counts = {}
    for r in rows_s:
        counts[r[4]] = counts.get(r[4], 0) + 1
    s.append(Paragraph("Summary: " + ", ".join(f"{v} {k.lower()}" for k, v in counts.items()) +
                       f" of {len(rows_s)} SUCF items. The items not met are the licensed-engineer requirement (both documents) and "
                       "the County's standard software: limits of a portfolio study, stated openly.", B))
    s.append(Paragraph("1. Checklist against SUCF Program Directive 26-2", H2))
    s.append(table(["ID", "Section", "Requirement (paraphrased)", "Answered by", "Status", "Reviewer note"], rows_s,
                   [0.35, 0.6, 2.3, 1.05, 0.75, 1.85], status_col=4))
    s.append(Paragraph("2. Checklist against Onondaga County's arc-flash standard", H2))
    s.append(table(["ID", "Section", "Requirement (paraphrased)", "Answered by", "Status", "Reviewer note"], rows_o,
                   [0.35, 0.6, 2.3, 1.05, 0.75, 1.85], status_col=4))
    s.append(PageBreak())
    s.append(Paragraph("3. Comment log", H2))
    s.append(table(["No.", "Reference", "Reviewer comment", "Response", "Status"], COMMENTS,
                   [0.4, 0.85, 2.6, 2.3, 0.75], status_col=4))
    s.append(PageBreak())
    s.append(Paragraph("4. Scope of work: electrical power system study (template)", H2))
    s.append(Paragraph("A one-page scope for hiring a consultant, written from the State owner's side. Bracketed items are "
                       "filled per project.", B))
    s.append(table(["Item", "Requirement"], SCOPE, [1.2, 5.7]))
    doc = SimpleDocTemplate(os.path.join(HERE, "PS-08_Owners_Review_File.pdf"), pagesize=letter, leftMargin=0.6 * inch,
                            rightMargin=0.6 * inch, topMargin=0.6 * inch, bottomMargin=0.75 * inch,
                            title="PS-08 Owner's review file", author="K. Fahrier", subject=NOTE)
    doc.build(s, onFirstPage=footer, onLaterPages=footer)
    print("PS-08 written;", counts)


if __name__ == "__main__":
    main()
