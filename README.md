# Campus science building power system study

Short-circuit, protective device coordination, arc-flash (IEEE 1584-2018) and load-flow study of a fictional
13.2 kV / 480 V / 208 V campus science building in upstate New York, with a 2,000 kVA transformer, a 500 kW
standby generator and three transfer switches. The study is reported in the order of SUCF Program Directive 26-2,
and an owner's review file checks it against that directive and Onondaga County's arc-flash standard.

> **Portfolio study of a fictional system. Not a sealed engineering study.** This is self-directed study work by
> K. Fahrier. It is not engineering experience, nobody sealed it, and no real facility should use its numbers.

## Deliverables

| ID | Deliverable | File |
|---|---|---|
| PS-00 | Data book: every input with its source, 16 numbered assumptions | [calcs/PS-00_Data_Book.xlsx](calcs/PS-00_Data_Book.xlsx) |
| PS-01 | EasyPower model inputs | [Data entry sheet](easypower/PS-01_EasyPower_Entry.md). Native model and plotted one line pending. |
| PS-02 | Short-circuit and equipment duty | section 2 of the report; [calcs/out/short_circuit.csv](calcs/out/short_circuit.csv) |
| PS-03 | Coordination: 10 time-current plots, settings, selective coordination | [tcc/](tcc/) |
| PS-04 | Arc flash: worst case, mitigation, 32 sample labels | [arc-flash/](arc-flash/) |
| PS-05 | Load flow, voltage drop, motor starting | section 5 of the report; [calcs/out/](calcs/out/) |
| PS-06 | Hand-check workbook (live per-unit formulas) | [calcs/PS-06_Hand_Checks.xlsx](calcs/PS-06_Hand_Checks.xlsx) |
| PS-07 | Study report (PDF) | [report/PS-07_Study_Report.pdf](report/PS-07_Study_Report.pdf) |
| PS-08 | Owner's review file: SUCF 26-2 checklist, comment log, scope of work | [review/PS-08_Owners_Review_File.pdf](review/PS-08_Owners_Review_File.pdf) |
| PS-09 | This repository and summary | README.md |

## Key results (independent hand model; EasyPower comparison pending)

- **MSG-1 fault duty:** At maximum utility strength the three phase fault is 40.58 kA symmetrical
  (41.68 kA adjusted). The line to ground fault governs at 40.99 kA symmetrical and 42.10 kA adjusted.
  Its duty exceeds 42 kA, so the study specifies 65 kA gear.
- **One rating failure:** RP-1 is at 10.5 kA on a 10 kA panel. The fix is a 22 kA panel.
- **Coordination:** 52-F is reset above the T-1 fuses. CB-G1's short-time pickup is held above the EDP-1 feeder
  instantaneous trips, as NEC 700.32 and 701.32 require. The pairs that overlap only in the molded-case
  instantaneous region need the manufacturer's tested selectivity tables.
- **Arc flash:**
  - MSG-1 drops from 15.9 to 2.3 cal/cm² with maintenance mode (NEC 240.87).
  - The MSG-1 main line side reaches 91 cal/cm², because only 13.2 kV devices see it. An arc-flash relay that trips
    52-F lowers it to 4 cal/cm².
  - At SBP-1, the hand model gives 0.82 cal/cm² on maximum utility power (CB-SBN clears in 0.025 s)
    and 10.98 cal/cm² on generator power (CB-SBE takes 13.608 s on its curve; the study caps exposure at 2 s).
- **Load flow:** T-1 is loaded to 72% and G-1 to 58%. The lowest bus voltage is 0.966 pu. A 50 hp smoke exhaust
  fan starting on the generator dips the generator bus by 12%.
- **NEC 240.4:** two conductors were found under their breakers and corrected.

## How it is built

`model/system.py` is the only source of data. Every other file is generated from it:

```bash
PY=python3   # needs numpy, matplotlib, openpyxl, reportlab, pypdf, arcflash-calc==0.1.0 (imports as arcflash)
$PY calcs/run_checks.py          # per-unit short circuit, load flow, motor start, arc flash -> calcs/out/
$PY calcs/check_conductors.py    # NEC 240.4 conductor protection
$PY calcs/build_workbooks.py     # PS-00 data book and PS-06 hand checks (xlsx)
$PY tcc/build_tcc.py             # PS-03 plots, settings, selectivity screen
$PY arc-flash/build_labels.py    # PS-04 worst case, mitigation, labels
$PY easypower/build_entry_sheet.py
$PY report/build_report.py       # PS-07
$PY review/build_review.py       # PS-08
```

When EasyPower results are exported to `easypower/*_easypower.csv` (same columns), the report and labels use them
in place of the hand-model results.

## Codes and standards

- 2025 Uniform Code of New York State (outside New York City) and the NEC edition it references
- NFPA 70E (2027)
- IEEE 1584-2018 and IEEE 242
- IEEE C57.12.59 (dry-type transformer through-fault curves) and ICEA P-32-382 (cable short-circuit heating)
- SUCF Program Directive 26-2 (June 2022)
- Onondaga County "Arc Flash Analysis for New Installations" (April 2016)

## Limits

- Fictional system; every rating not fixed by the plan is an assumption (PS-00).
- The utility fault duty and the campus main relay are assumed.
- The hand-model device curves are generic shapes; the EasyPower library curves govern.
- The published results come from the independent hand model. The EasyPower input sheet is available; the native model, plotted one line, and exported results for comparison are pending.
