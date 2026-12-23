# PS-01 inputs for EasyPower data entry

Generated from model/system.py. Enter items in this order; names match the hand-check model so results compare 1:1.
Portfolio study of a fictional system. Not a sealed engineering study.

## Utility

| ID | Bus | 3-ph MVA (max / min) | X/R | Note |
|---|---|---|---|---|
| UTIL | CAMPUS-13.2 | 250 / 100 | 15.0 | use the min value in S2-MIN (scenario) |

## Buses

| Bus | kV | Equipment class (AF) | Rating kA | Description |
|---|---|---|---|---|
| CAMPUS-13.2 | 13.2 | MV-SWGR | 25.0 | Campus 13.2 kV switchgear bus (source) |
| LIS-1 | 13.2 | MV-SWITCH | 25.0 | 600 A fused load-interrupter switch, line side of fuses |
| T1-PRI | 13.2 | MV-SWITCH | 25.0 | T-1 primary terminals (load side of the LIS-1 fuses) |
| MSG-1 | 0.48 | LV-SWGR | 65.0 | 480Y/277 V main switchgear, 3,000 A |
| CH-1 | 0.48 | LV-DISC | 65.0 | Chiller CH-1 starter/disconnect, 300 hp |
| MCC-1 | 0.48 | LV-MCC | 65.0 | Motor control center, 800 A |
| P-1 | 0.48 | LV-DISC | 42.0 | Pump P-1 disconnect (75 hp motor branch) |
| DP-1 | 0.48 | LV-SWBD | 65.0 | Distribution panel/switchboard, 1,200 A |
| LP-1 | 0.48 | LV-PANEL | 35.0 | 480Y/277 V lighting panel, 225 A (floor 1-2) |
| LP-2 | 0.48 | LV-PANEL | 35.0 | 480Y/277 V lighting panel, 225 A (floor 3) |
| LP-3 | 0.48 | LV-PANEL | 35.0 | 480Y/277 V lighting panel, 225 A (floor 4) |
| T2-PRI | 0.48 | LV-DISC | 65.0 | T-2 primary terminals |
| DP-2 | 0.208 | LV-PANEL | 22.0 | 208Y/120 V distribution panel, 1,000 A |
| RP-1 | 0.208 | LV-PANEL | 10.0 | 208Y/120 V receptacle panel, 225 A |
| RP-2 | 0.208 | LV-PANEL | 10.0 | 208Y/120 V receptacle panel, 225 A |
| RP-3 | 0.208 | LV-PANEL | 10.0 | 208Y/120 V receptacle panel, 225 A |
| RP-4 | 0.208 | LV-PANEL | 10.0 | 208Y/120 V receptacle panel, 225 A |
| T3-PRI | 0.48 | LV-DISC | 65.0 | T-3 primary terminals |
| LAB-1 | 0.208 | LV-PANEL | 10.0 | 208Y/120 V laboratory panel, 400 A |
| G-1 | 0.48 | LV-SWBD | 65.0 | Generator G-1 output breaker enclosure |
| EDP-1 | 0.48 | LV-SWBD | 65.0 | Emergency/standby switchboard, 800 A |
| LS-1 | 0.48 | LV-PANEL | 22.0 | Life-safety panel 480Y/277 V, 225 A (fed by ATS-LS, 150 A) |
| TLS-PRI | 0.48 | LV-DISC | 22.0 | TX-LS primary terminals |
| LS-2 | 0.208 | LV-PANEL | 10.0 | Life-safety panel 208Y/120 V, 100 A |
| SBP-1 | 0.48 | LV-PANEL | 42.0 | Legally required standby panel 480 V, 400 A (fed by ATS-SB) |
| EV-1 | 0.48 | LV-DISC | 22.0 | Elevator EV-1 disconnect (40 hp) |
| EV-2 | 0.48 | LV-DISC | 22.0 | Elevator EV-2 disconnect (40 hp) |
| SEF-1 | 0.48 | LV-DISC | 22.0 | Smoke exhaust fan SEF-1 disconnect (50 hp) |
| OSP-1 | 0.48 | LV-PANEL | 42.0 | Optional standby panel 480 V, 400 A (fed by ATS-OS) |
| TOS-PRI | 0.48 | LV-DISC | 22.0 | TX-OS primary terminals |
| OSP-2 | 0.208 | LV-PANEL | 10.0 | Optional standby panel 208Y/120 V (lab freezers), 225 A |
| T2-SEC | 0.208 | internal node | - | transformer secondary terminals |
| T3-SEC | 0.208 | internal node | - | transformer secondary terminals |
| TLS-SEC | 0.208 | internal node | - | transformer secondary terminals |
| TOS-SEC | 0.208 | internal node | - | transformer secondary terminals |
| ATS-LS:N / :E | 0.48 | ATS terminals | - | ATS-LS normal / emergency terminals |
| ATS-SB:N / :E | 0.48 | ATS terminals | - | ATS-SB normal / emergency terminals |
| ATS-OS:N / :E | 0.48 | ATS terminals | - | ATS-OS normal / emergency terminals |

## Cables

| ID | From | To | Size | Sets | Length ft | R ohm/kft | X ohm/kft | Note |
|---|---|---|---|---|---|---|---|---|
| C-1 | CAMPUS-13.2 | LIS-1 | MV-4/0 | 1 | 1200 | 0.073 | 0.048 | 15 kV, 133% EPR, MV-105, in duct bank |
| C-CH1 | MSG-1 | CH-1 | 4/0 | 2 | 150 | 0.062 | 0.041 | chiller feeder |
| C-MCC1 | MSG-1 | MCC-1 | 500 | 2 | 120 | 0.027 | 0.039 | MCC feeder |
| C-P1 | MCC-1 | P-1 | 1 | 1 | 100 | 0.15 | 0.046 | 75 hp pump branch (motor at P-1) |
| C-DP1 | MSG-1 | DP-1 | 350 | 4 | 80 | 0.038 | 0.04 | DP-1 feeder |
| C-LP1 | DP-1 | LP-1 | 4/0 | 1 | 100 | 0.062 | 0.041 |  |
| C-LP2 | DP-1 | LP-2 | 4/0 | 1 | 150 | 0.062 | 0.041 |  |
| C-LP3 | DP-1 | LP-3 | 4/0 | 1 | 200 | 0.062 | 0.041 |  |
| C-T2 | MSG-1 | T2-PRI | 250 | 2 | 60 | 0.052 | 0.041 | T-2 primary feeder |
| C-DP2 | T2-SEC | DP-2 | 500 | 3 | 20 | 0.027 | 0.039 | T-2 secondary conductors; 3 x 500 (1,140 A) for the 1,000 A main, NEC 240.4(C) |
| C-RP1 | DP-2 | RP-1 | 4/0 | 1 | 50 | 0.062 | 0.041 |  |
| C-RP2 | DP-2 | RP-2 | 4/0 | 1 | 80 | 0.062 | 0.041 |  |
| C-RP3 | DP-2 | RP-3 | 4/0 | 1 | 120 | 0.062 | 0.041 |  |
| C-RP4 | DP-2 | RP-4 | 4/0 | 1 | 150 | 0.062 | 0.041 |  |
| C-T3 | DP-1 | T3-PRI | 2/0 | 1 | 50 | 0.1 | 0.043 | T-3 primary feeder |
| C-LAB1 | T3-SEC | LAB-1 | 3/0 | 2 | 15 | 0.077 | 0.042 | T-3 secondary conductors |
| C-G1 | G-1 | EDP-1 | 350 | 3 | 75 | 0.038 | 0.04 | generator to EDP-1 |
| C-LSN | MSG-1 | ATS-LS:N | 1/0 | 1 | 90 | 0.12 | 0.044 | ATS-LS normal feeder |
| C-LSE | EDP-1 | ATS-LS:E | 1/0 | 1 | 40 | 0.12 | 0.044 | ATS-LS emergency feeder |
| C-SBN | MSG-1 | ATS-SB:N | 3/0 | 2 | 100 | 0.077 | 0.042 | ATS-SB normal feeder |
| C-SBE | EDP-1 | ATS-SB:E | 3/0 | 2 | 50 | 0.077 | 0.042 | ATS-SB emergency feeder |
| C-OSN | MSG-1 | ATS-OS:N | 3/0 | 2 | 110 | 0.077 | 0.042 | ATS-OS normal feeder |
| C-OSE | EDP-1 | ATS-OS:E | 3/0 | 2 | 60 | 0.077 | 0.042 | ATS-OS emergency feeder |
| C-TLS | LS-1 | TLS-PRI | 8 | 1 | 20 | 0.78 | 0.052 | TX-LS primary |
| C-LS2 | TLS-SEC | LS-2 | 3 | 1 | 10 | 0.25 | 0.047 | TX-LS secondary |
| C-EV1 | SBP-1 | EV-1 | 4 | 1 | 150 | 0.31 | 0.048 | elevator feeder (NEC 620) |
| C-EV2 | SBP-1 | EV-2 | 4 | 1 | 150 | 0.31 | 0.048 | elevator feeder (NEC 620) |
| C-SEF1 | SBP-1 | SEF-1 | 4 | 1 | 200 | 0.31 | 0.048 | smoke exhaust fan, roof |
| C-TOS | OSP-1 | TOS-PRI | 1 | 1 | 30 | 0.15 | 0.046 | TX-OS primary; 1 AWG (130 A) for the 125 A breaker, NEC 240.4(B) |
| C-OSP2 | TOS-SEC | OSP-2 | 4/0 | 1 | 15 | 0.062 | 0.041 | TX-OS secondary |

## Transformers (delta-wye, secondary solidly grounded)

| ID | Pri bus | Sec bus | kVA | kV pri | kV sec | %Z | X/R | Tap % | Type |
|---|---|---|---|---|---|---|---|---|---|
| T-1 | T1-PRI | MSG-1 | 2000.0 | 13.2 | 0.48 | 5.75 | 8.0 | -2.5 | dry, VPI, 150 C rise, AA/FA 2,000/2,667 kVA |
| T-2 | T2-PRI | T2-SEC | 300.0 | 0.48 | 0.208 | 4.5 | 3.5 | -2.5 | dry, DOE 2016 |
| T-3 | T3-PRI | T3-SEC | 112.5 | 0.48 | 0.208 | 4.0 | 2.5 | 0 | dry, DOE 2016 |
| TX-LS | TLS-PRI | TLS-SEC | 30.0 | 0.48 | 0.208 | 3.5 | 1.5 | 0 | dry |
| TX-OS | TOS-PRI | TOS-SEC | 75.0 | 0.48 | 0.208 | 3.8 | 2.0 | 0 | dry |

## Generator

| ID | Bus | kW | kVA | kV | X"d | X2 | X0 | X/R | Grounding |
|---|---|---|---|---|---|---|---|---|---|
| G-1 | G-1 | 500.0 | 625.0 | 0.48 | 0.15 | 0.15 | 0.07 | 12.0 | solid |

## Transfer switches

| ID | Load bus | Normal | Emergency | Amps | NEC |
|---|---|---|---|---|---|
| ATS-LS | LS-1 | MSG-1 | EDP-1 | 150 | 700 (emergency) |
| ATS-SB | SBP-1 | MSG-1 | EDP-1 | 400 | 701 (legally required standby) |
| ATS-OS | OSP-1 | MSG-1 | EDP-1 | 400 | 702 (optional standby) |

## Motors

| ID | Bus | hp | FLA | Starter | Contributes | Load factor | Service |
|---|---|---|---|---|---|---|---|
| CH-1 | CH-1 | 300 | 361 | solid-state soft starter with bypass | True | 0.8 | normal |
| P-1 | P-1 | 75 | 96 | across the line | True | 0.8 | normal |
| P-2 | MCC-1 | 75 | 96 | across the line | True | 0.8 | normal |
| P-3 | MCC-1 | 50 | 65 | across the line | True | 0.8 | normal |
| P-4 | MCC-1 | 50 | 65 | across the line | True | 0.8 | normal |
| CTF-1 | MCC-1 | 30 | 40 | across the line | True | 0.8 | normal |
| CTF-2 | MCC-1 | 30 | 40 | across the line | True | 0.8 | normal |
| AHU-1 | MCC-1 | 60 | 77 | VFD | False | 0.8 | normal |
| AHU-2 | MCC-1 | 60 | 77 | VFD | False | 0.8 | normal |
| AHU-3 | MCC-1 | 60 | 77 | VFD | False | 0.8 | normal |
| EV-1 | EV-1 | 40 | 52 | VFD (traction elevator drive) | False | 0.6 | standby |
| EV-2 | EV-2 | 40 | 52 | VFD (traction elevator drive) | False | 0.6 | standby |
| SEF-1 | SEF-1 | 50 | 65 | across the line (fire-rated bypass) | True | 0.9 | standby-fire |
| EF-1 | OSP-1 | 30 | 40 | VFD | False | 0.85 | standby |
| EF-2 | OSP-1 | 30 | 40 | VFD | False | 0.85 | standby |
| EF-3 | OSP-1 | 30 | 40 | VFD | False | 0.85 | standby |

Induction motor data: X" 0.167 pu, X/R {'large': 10.0, 'small': 6.0}, eff 0.93, pf 0.86, LRC 6.0 x FLA at pf 0.25.

## Loads

| ID | Bus | kVA | pf | Service |
|---|---|---|---|---|
| L-LP1 | LP-1 | 80.0 | 0.92 | normal |
| L-LP2 | LP-2 | 75.0 | 0.92 | normal |
| L-LP3 | LP-3 | 75.0 | 0.92 | normal |
| L-RP1 | RP-1 | 50.0 | 0.9 | normal |
| L-RP2 | RP-2 | 50.0 | 0.9 | normal |
| L-RP3 | RP-3 | 45.0 | 0.9 | normal |
| L-RP4 | RP-4 | 45.0 | 0.9 | normal |
| L-LAB1 | LAB-1 | 75.0 | 0.9 | normal |
| L-LS1 | LS-1 | 45.0 | 0.95 | standby |
| L-LS2 | LS-2 | 20.0 | 0.95 | standby |
| L-OSP1 | OSP-1 | 75.0 | 0.9 | standby |
| L-OSP2 | OSP-2 | 60.0 | 0.85 | standby |

## Protective devices (pick the nearest EasyPower library model; record manufacturer and model in PS-00)

| ID | Type | Line | Load | Rating A | Settings |
|---|---|---|---|---|---|
| 52-F | relay | CAMPUS-13.2 | LIS-1 | 1200 | ct=400, pickup_a=600, curve=U4, td=5.0, inst_a=4000, breaker_cycles=5, maint_inst_a=1500 |
| F-T1 | fuse | LIS-1 | T1-PRI | 150 | type=E-rated, standard speed, e=150 |
| MAIN-1 | lvpcb | MSG-1 | MSG-1 | 3000 | ltpu=1.0, ltd=12, stpu=4.0, std=0.3, ermx=2.5, gf_pu=1200, gf_d=0.3 |
| CB-CH1 | lvpcb | MSG-1 | CH-1 | 600 | ltpu=1.0, ltd=6, stpu=6.0, std=0.2, inst=12.0 |
| CB-MCC1 | lvpcb | MSG-1 | MCC-1 | 800 | ltpu=1.0, ltd=6, stpu=5.0, std=0.2 |
| CB-DP1 | lvpcb | MSG-1 | DP-1 | 1200 | ltpu=1.0, ltd=6, stpu=5.0, std=0.2, ermx=2.5, gf_pu=600, gf_d=0.1 |
| CB-T2 | mccb | MSG-1 | T2-PRI | 500 | inst_x=10 |
| CB-SBN | mccb | MSG-1 | ATS-SB:N | 400 | inst_x=10 |
| CB-OSN | mccb | MSG-1 | ATS-OS:N | 400 | inst_x=10 |
| CB-LSN | mccb | MSG-1 | ATS-LS:N | 150 | inst_x=10 |
| CB-P1 | mcp | MCC-1 | P-1 | 150 | inst_a=1250 |
| CB-LP1 | mccb | DP-1 | LP-1 | 225 | inst_x=10 |
| CB-LP2 | mccb | DP-1 | LP-2 | 225 | inst_x=10 |
| CB-LP3 | mccb | DP-1 | LP-3 | 225 | inst_x=10 |
| CB-T3 | mccb | DP-1 | T3-PRI | 175 | inst_x=10 |
| MAIN-DP2 | mccb | T2-SEC | DP-2 | 1000 | inst_x=5 |
| CB-RP1 | mccb | DP-2 | RP-1 | 225 | inst_x=10 |
| CB-RP2 | mccb | DP-2 | RP-2 | 225 | inst_x=10 |
| CB-RP3 | mccb | DP-2 | RP-3 | 225 | inst_x=10 |
| CB-RP4 | mccb | DP-2 | RP-4 | 225 | inst_x=10 |
| MAIN-LAB1 | mccb | T3-SEC | LAB-1 | 400 | inst_x=5 |
| CB-G1 | lvpcb | G-1 | G-1 | 800 | ltpu=1.0, ltd=12, stpu=5.0, std=0.2, ermx=1.5 |
| CB-LSE | mccb | EDP-1 | ATS-LS:E | 150 | inst_x=10 |
| CB-SBE | mccb | EDP-1 | ATS-SB:E | 400 | inst_x=10 |
| CB-OSE | mccb | EDP-1 | ATS-OS:E | 400 | inst_x=10 |
| CB-TLS | mccb | LS-1 | TLS-PRI | 45 | inst_x=10 |
| MAIN-LS2 | mccb | TLS-SEC | LS-2 | 100 | inst_x=10 |
| CB-EV1 | mccb | SBP-1 | EV-1 | 100 | inst_x=10 |
| CB-EV2 | mccb | SBP-1 | EV-2 | 100 | inst_x=10 |
| CB-SEF1 | mccb | SBP-1 | SEF-1 | 150 | inst_x=10 |
| CB-TOS | mccb | OSP-1 | TOS-PRI | 125 | inst_x=10 |
| MAIN-OSP2 | mccb | TOS-SEC | OSP-2 | 225 | inst_x=10 |

## Arc-flash relay (maintenance mode)

| ID | Locations | Trips | Detection s | Breaker s |
|---|---|---|---|---|
| AFR-MSG1 | T1-SEC, MSG-1 | 52-F | 0.005 | 0.083 |

## Scenarios

| ID | Description |
|---|---|
| S1-MAX | Utility at 250 MVA, all motors running, transfer switches on normal |
| S2-MIN | Utility at 100 MVA, chiller CH-1 off (winter), transfer switches on normal |
| S3-GEN | Utility out, G-1 feeding EDP-1, transfer switches on emergency |

## Arc-flash options

IEEE 1584-2018; electrode VCB; gaps, working distances and enclosure sizes per class below; 2 s maximum clearing; report the worse of full and reduced arcing current; main breakers isolated (A-15).

| Class | Electrodes | Gap mm | Working distance mm | Box mm (h, w, d) |
|---|---|---|---|---|
| MV-SWGR | VCB | 152.0 | 914.4 | (1143.0, 762.0, 762.0) |
| MV-SWITCH | VCB | 152.0 | 914.4 | (1143.0, 762.0, 762.0) |
| LV-SWGR | VCB | 32.0 | 609.6 | (508.0, 508.0, 508.0) |
| LV-SWBD | VCB | 32.0 | 609.6 | (508.0, 508.0, 508.0) |
| LV-MCC | VCB | 25.0 | 457.2 | (355.6, 304.8, 254.0) |
| LV-PANEL | VCB | 25.0 | 457.2 | (355.6, 304.8, 254.0) |
| LV-DISC | VCB | 32.0 | 457.2 | (355.6, 304.8, 254.0) |
| LV-TERM | VCB | 32.0 | 457.2 | (508.0, 508.0, 508.0) |
