# Audit log

## 2026-12-11: EasyPower results against the plan and the codes

Checked the repository against the project plan (deliverables PS-00 to PS-09, repository layout) and the code references it names (SUCF 26-2, Onondaga County arc-flash standard, IEEE 1584-2018, NEC 240.4, 240.87, 700.32, 701.32, 620.62).

| # | Item | Finding | Action |
|---|---|---|---|
| 1 | PS-01 one-line | Plan asks for an EasyPower one-line with fault current at each bus. It was pending. | Exported from EasyPower (S1-MAX, results on the diagram) to `easypower/one-line.pdf`; appended to PS-07 as its last section, the SUCF order. |
| 2 | PS-01 model file | Plan: commit the EasyPower file only if the licence allows. The files hold the model only (no user, path or licence data; scanned). | Committed `easypower/model/campus_S*.dez`; review item O17 now Met. |
| 3 | PS-06 hand checks | The "EasyPower" cells were empty. | Filled from the EasyPower momentary reports: MSG-1 39.92 kA, DP-2 14.40 kA, EDP-1 5.21 kA (after the C-15 correction); arc-flash check 12.7 cal/cm2 at MSG-1. |
| 4 | Fault gate (plan: within about 5%) | Met at MSG-1 (-1.6%), DP-2 (+0.3%), CAMPUS-13.2 and LIS-1. Not met on the generator at first (-19%). | Cause: generator imported as SYN-SP (no amortisseur), so EasyPower used 0.75 X'd. Type corrected to SYN-SPA and S3-GEN rerun: EDP-1 5.21 kA versus 5.26 (-0.9%). C-15 closed; SBP-1 generator arc flash now 10.3 cal/cm2. |
| 5 | 52-F relay (SEL-751A U4) | The hand model used the IEEE dial; SEL's U4 dial is five times faster. With the corrected curve a 400 A pickup was not selective with the T-1 fuses. | Hand curve corrected (calcs/devices.py); pickup 600 A; TCC rebuilt; C-14 closed. |
| 6 | Arc flash at 208 V | EasyPower: 9 to 33 cal/cm2 at RP-4, LAB-1, OSP-2 and the T-2, T-3 and TX-OS secondaries, where the hand model gave under 1.2 (reduced arc current below instantaneous pickups). | Labels use EasyPower; mitigation rows added; report summary and recommendations corrected; C-13 open. |
| 7 | Maintenance-mode values | The worst-case table mixed hand-model maintenance values (which assumed instantaneous clearing) into the locations of item 6, showing 0.11 cal/cm2. | Left blank there, with a note in PS-07 section 4; labels no longer show them. |
| 8 | Executive summary | Said maintenance mode brings "every location" below 8 cal/cm2, and the SBP-1 sentence read "none within 2 s has a modeled clearing time of 2.0 s". | Rewritten to match item 6 and the EasyPower wording. |
| 9 | README | Said the EasyPower comparison was pending; figures were hand-model values. | Key results now from EasyPower with hand-model checks; EasyPower steps documented. |
| 10 | Report PDF build | pypdf 6 refused to stamp a cropped external page. | `stamp_pdf` rewritten with `PdfWriter(clone_from=...)`. |
| 11 | Branch-bus differences of 5 to 13% | Cable data: EasyPower library at 50 C with lower reactance than NEC Chapter 9 Table 9 at 75 C. | Explained in `easypower/comparison_notes.md`; no change. |

Not done, and stated as such in the deliverables: EasyPower TCC plots (PS-03 plots are from the hand model), an AutoCAD one-line (O14 partly met), values after the 208 V mitigation, and a PE seal (portfolio study; S5 and O2 not met by design).

## 2026-12-22: second review, corrections to the hand model, the export and the text

EasyPower was not run again. Its results, settings and scenario files are unchanged, so every published EasyPower energy, and every label except those listed here, keeps its value.

| # | Item | Finding | Action |
|---|---|---|---|
| 1 | Generator terminals | `ep_to_hand.py` kept only the bus names it knew and dropped G1-TERM (11.2 cal/cm2, no device can clear it) without a message. | Location added to one shared list in `model/system.py`; label, mitigation line and comment C-18 added; the script warns about unknown buses and `build_labels.py` stops if a location has no label. |
| 2 | Maintenance-mode values | The table and labels took the maintenance value of the scenario that is worst in normal mode. At LIS-1, SBP-1 and OSP-1 another scenario is higher with the switch on. T1-SEC mixed 18 in (normal) with 24 in (maintenance). | Highest value over all scenarios, at the same distance: T1-SEC 6.36 (was 3.39), LIS-1 1.15 (was 0.51), SBP-1 1.23 and OSP-1 1.19 (were 0.27). Blank where maintenance mode changes nothing. All stay below 8 cal/cm2. |
| 3 | 150E fuse curve | One slope from the E-rating definition: 40 times too slow near 700 A. It put the whole fuse curve above T-1's damage curve on TCC-01 and was the reason for raising 52-F to 600 A. | Curve through EasyPower's four clearing times. It is below the damage curve above about 510 A; see item 1 of the next section for the part below that. The 52-F setting is unchanged; 450 A is noted as possible (C-20). MAIN-1 to F-T1 margin found to be thin (C-20). |
| 4 | Ground-fault coordination | Only phase faults were screened. Feeders without ground-fault protection can let MAIN-1 open first. | New check and table (`tcc/coordination_ground_fault.csv`), TCC-10, PS-07 section 3.2, comment C-16. S2 changed to Partly met. |
| 5 | Generator faults | The text said CB-G1's pickup is above the feeder trips. Both are 4,000 A, and G-1's current falls below that in about 0.01 s. | Text corrected; comment C-17 with recommended devices. |
| 6 | SEL U4 constants | C37.112 constants divided by 5 (5.64, 0.02434) instead of SEL's (5.67, 0.0352). | Corrected. LIS-1 in S2-MIN 0.95 s against 0.96 s in EasyPower. |
| 7 | Enclosures | The hand model used shallow panels, EasyPower deeper ones. | Same inputs in both (A-11). Hand energies at the panels rise by about half and now match EasyPower where the clearing time and the current are the same. |
| 8 | "Hand model under 1.2" (item 6 of the first audit) | True only at RP-4 and LAB-1. OSP-2 was 5.9 and the transformer secondaries were not calculated by hand. RP-4 and LAB-1 are inside the pickup tolerance, not below the pickup. | Text corrected; the hand model now calculates the secondaries. |
| 9 | X/R factor | The UL 489 test X/R was chosen from the fault current instead of the interrupting rating, and power breakers used the rms form instead of the C37.13 peak form. | Corrected. MSG-1 41.95 kA (was 42.10), RP-1 106% (was 105%), generator buses lower. No pass or fail changes. |
| 10 | T-1 damage curve | Drawn as Category III. Dry-type units of 501 to 5,000 kVA are Category II (IEEE C57.12.59). | Corrected; the frequent-fault part starts at 70% of the maximum fault current. |
| 11 | Motor current in the coordination screen | The screen ran up to the bus fault current, including motors whose current does not pass through the upstream devices. Comment C-5 had the same error. | Current through the device is used. C-5: 1.1 to 1.3 kA, 7.6 to 11.7 s. |
| 12 | Transfer switches | No withstand and closing check. | Duty and minimum rating added (`calcs/out/transfer_switches.csv`), comment C-19. |
| 13 | Load flow | The finite-difference Jacobian lost accuracy and converged in 8 rounds. | Exact Jacobian, 3 rounds. Voltages unchanged to four decimals. |
| 14 | Stale statements | A-5 (taps), C-9 (G-1 and EDP-1 are below 8), S34 and C-8 (EasyPower plots are not exported), the County software sentence, the IEEE 1584 clause for the 2 s cap, two locations at 96% of rating not mentioned. | Corrected. |

Still open, because each needs a new EasyPower run or a design decision: values after the 208 V mitigation (C-13), EasyPower TCC plots (C-8), ground-fault elements on the feeders (C-16), generator feeder protection (C-17), the 52-F pickup (C-20).

## 2026-12-22: check of the corrected version

EasyPower was not run again. No fault current, clearing time, energy or label value changes.

| # | Item | Finding | Action |
|---|---|---|---|
| 1 | F-T1 and T-1's damage curve | The corrected fuse curve is still above the damage curve from 396 A to about 510 A, and to about 650 A for the curve shifted for a secondary line-to-ground fault. That part is a straight line between the E-rating point and EasyPower's first point, slower than the real fuse. The secondary faults calculated in the study (690 to 1,320 A through T-1) are above it. | Stated on TCC-01, in PS-07 section 3.3 and in C-20. The part below needs the manufacturer's curve. |
| 2 | 52-F over F-T1 | The 0.032 s margin was the opening time of 52-F's breaker. Its instantaneous element decides in about one cycle, before the fuse has cleared, so above 4,000 A both open. | The check counts an upstream relay from its decision. `tcc/coordination.csv` now shows an overlap above 4 kA. No setting changes: 52-F feeds only T-1. |
| 3 | Transfer switches | 30 kA is the smallest step that covers ATS-SB (29.2 kA, 97%) and ATS-OS (28.2 kA, 94%), without margin. | 35 or 42 kA recommended (PS-07 section 2, C-19). |
| 4 | Old values in `model/system.py` | The comments on MAIN-DP2 and MAIN-LAB1 gave the energies before the setting change with the old shallow enclosure (20.8 and 8.8 cal/cm2). | Recalculated with the present enclosure: 31.3 and 13.2 cal/cm2. |
| 5 | Three phase duty at MSG-1 | 41.51 kA in PS-07 and C-2 came from rounded factors; the unrounded value is 41.53 kA. | Given as 41.5 kA. |
| 6 | Dates | PS-04, PS-07 and PS-08 were dated 2026-12-23 because they were built on a computer set to UTC. | Rebuilt with the New York date. |
