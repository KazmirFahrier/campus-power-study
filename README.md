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
| PS-01 | EasyPower 2026 model | [Scenario models](easypower/model/), [one line](easypower/one-line.pdf), [fault study detail sheet](easypower/one-line-detail.pdf), [import CSVs](easypower/import/), [data entry sheet](easypower/PS-01_EasyPower_Entry.md) |
| PS-02 | Short-circuit and equipment duty | section 2 of the report; [calcs/out/short_circuit.csv](calcs/out/short_circuit.csv) |
| PS-03 | Coordination: 10 time-current plots, settings, selective coordination for phase and ground faults | [tcc/](tcc/) |
| PS-04 | Arc flash (EasyPower results): worst case, mitigation, 37 sample labels | [arc-flash/](arc-flash/) |
| PS-05 | Load flow, voltage drop, motor starting | section 5 of the report; [calcs/out/](calcs/out/) |
| PS-06 | Hand-check workbook (live per-unit formulas) and EasyPower comparison | [calcs/PS-06_Hand_Checks.xlsx](calcs/PS-06_Hand_Checks.xlsx), [easypower/comparison.csv](easypower/comparison.csv), [notes](easypower/comparison_notes.md) |
| PS-07 | Study report (PDF) | [report/PS-07_Study_Report.pdf](report/PS-07_Study_Report.pdf) |
| PS-08 | Owner's review file: SUCF 26-2 checklist, comment log, scope of work | [review/PS-08_Owners_Review_File.pdf](review/PS-08_Owners_Review_File.pdf) |
| PS-09 | This repository and summary | README.md |

## Key results (EasyPower 2026, checked against an independent hand model)

- **MSG-1 fault duty:** At maximum utility strength the three phase fault is 39.9 kA symmetrical in EasyPower
  (hand model 40.58 kA, -1.6%). The hand model's line to ground duty governs at 41.95 kA adjusted, which leaves no
  margin on a 42 kA rating, so the study specifies 65 kA gear.
- **One rating failure:** RP-1 is at about 10.5 to 11.1 kA on a 10 kA panel. The fix is a 22 kA panel. TOS-PRI and RP-2
  pass at 96% of their ratings. The transfer switches need a withstand and closing rating of at least 22 kA (ATS-LS) and
  30 kA (ATS-SB, ATS-OS); 35 or 42 kA is recommended for the last two, which use 97% and 94% of 30 kA.
- **Coordination, phase faults:** 52-F is an SEL-751A on the U4 curve, pickup 600 A, TD 5, instantaneous 4,000 A, above
  the T-1 fuses up to 4,000 A. Beyond that both open, which costs no other load because 52-F feeds only T-1. CB-G1's short-time element is delayed 0.2 s behind the EDP-1 feeder instantaneous trips (NEC 700.32,
  701.32). Pairs that overlap only in the molded-case instantaneous region need the manufacturer's tested selectivity tables.
- **Coordination, open gaps:** a ground fault on a feeder without ground-fault protection can open the 3,000 A main first
  (for example 1.2 to 4.0 kA on the legally required standby feeder; [table](tcc/coordination_ground_fault.csv)). The
  generator's current falls below the fast trips in about 0.01 s. Both have recommended fixes (review comments C-16, C-17).
- **Arc flash (EasyPower):**
  - MSG-1 is 12.7 cal/cm² and drops to 2.3 with maintenance mode (NEC 240.87).
  - The MSG-1 main line side (T1-SEC) reaches 72 cal/cm², because only the T-1 fuses see it. An arc-flash relay
    that trips 52-F is recommended.
  - EasyPower finds 9 to 33 cal/cm² at RP-4, LAB-1, OSP-2 and three 208 V transformer secondaries, because no breaker
    trips fast on the low arcing current. The hand model agrees except at RP-4 and LAB-1, where it has no tolerance band
    and assumes a fast trip. Mitigation is recommended and still to be modelled.
  - The generator terminals are at 11.2 cal/cm² and no breaker can clear a fault there: work only with G-1 locked out.
  - At SBP-1: 0.6 cal/cm² on maximum utility power and 10.3 cal/cm² on generator power (2 s cap).
- **Generator check:** EasyPower gives 5.21 kA at EDP-1 against 5.26 kA by hand (-0.9%). The first run was 19% low because the
  generator was imported as a salient-pole machine without damper windings; it is now SYN-SPA (review comment C-15, closed).
  [Comparison notes](easypower/comparison_notes.md)
- **Load flow:** T-1 is loaded to 72% and G-1 to 58%. The lowest bus voltage is 0.966 pu. A 50 hp smoke exhaust
  fan starting on the generator dips the generator bus by 12%.
- **NEC 240.4:** two conductors were found under their breakers and corrected.

## How it is built

`model/system.py` is the only source of data. Every other file is generated from it:

```bash
PY=python3   # needs numpy, matplotlib, openpyxl, reportlab, pypdf, arcflash-calc==0.1.0 (imports as arcflash)
$PY calcs/run_checks.py          # per-unit short circuit, transfer switches, load flow, motor start, arc flash -> calcs/out/
$PY calcs/check_conductors.py    # NEC 240.4 conductor protection
$PY calcs/build_workbooks.py     # PS-00 data book and PS-06 hand checks (xlsx)
$PY tcc/build_tcc.py             # PS-03 plots, settings, selectivity screen
$PY arc-flash/build_labels.py    # PS-04 worst case, mitigation, labels
$PY easypower/build_entry_sheet.py
$PY report/build_report.py       # PS-07
$PY review/build_review.py       # PS-08
```

EasyPower steps (VM; see easypower/*.py docstrings): import `easypower/import/` (Individual EasyPower CSV), save,
`fix_dez.py`, place relay R-52F and run `add_relay.py`, then `make_scenarios.py` writes `easypower/model/campus_S*.dez`.
Run short circuit (fault all) in each, export the arc-flash report CSV and the momentary report CSVs to
`easypower/results/`, then:

```bash
$PY easypower/ep_to_hand.py      # -> easypower/arc_flash_easypower.csv (labels and report use it); warns about unknown buses
$PY easypower/compare.py         # -> easypower/comparison.csv
```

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
- The hand-model device curves are generic shapes without tolerance bands; the EasyPower library curves govern. The T-1 fuse
  curve is fitted to EasyPower's clearing times, so it does not check them independently.
- The recommended changes to device types and settings (208 V mains, generator and transfer-switch feeders, 52-F pickup) are
  not modelled yet. They need a new EasyPower run.
- Arc flash and labels use the EasyPower results; duty tables, load flow and motor starting are from the hand model, which EasyPower matches within 2% at the main buses on utility power.
- EasyPower's coordination plots (TCCs) were not exported; the PS-03 plots are from the hand model.
