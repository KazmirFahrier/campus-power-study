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
