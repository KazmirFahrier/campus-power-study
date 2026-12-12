# EasyPower 2026 versus the hand model

EasyPower 2026 (26.0.0.8341, Advanced) ran the three scenarios from one-line files built from model/system.py (import CSVs, fix_dez.py, add_relay.py, make_scenarios.py). Short circuit is ANSI; arc flash is IEEE 1584-2018 with the 2 s cap, working distances by equipment class and both sides of each main reported. The labels and the PS-04 tables use the EasyPower results; the hand model is the independent check.

**Fault-current gate (plan: within about 5%).** Half-cycle symmetrical bus faults: MSG-1 39.92 kA versus 40.58 (-1.6%), DP-2 14.40 versus 14.36 (+0.3%), CAMPUS-13.2 11.07 versus 11.08 and LIS-1 10.19 versus 10.11 in S1-MAX; S2-MIN agrees as closely. The gate is met on the utility source. The generator case is assessed separately below.

**Generator fault at EDP-1 (S3-GEN), C-15 closed.** The first EasyPower run gave 4.24 kA at EDP-1 against 5.26 kA in the hand model (-19%). The cause was an input error in the import: the generator type was SYN-SP, a salient-pole machine without amortisseur (damper) windings, for which EasyPower uses 0.75 X'd (18.75%) in the ANSI momentary network instead of X"d (15%) ([EasyPower generator impedance reference](https://help.easypower.com/ezp/10.5/Content/13_Database_Technical_Ref/Generator/Impedance_Tab.htm)). A hand network with 18.75% gave 4.29 kA, which confirmed the mechanism. Two checks in EasyPower settled it: changing X"d alone did not change the result (so X"d was not in use), and setting the type to SYN-SPA (salient pole with amortisseur, the normal construction of a standby genset) gave the values below. The scenario files and the import now use SYN-SPA (type code 65).

| Location | Hand model (X"d 15%) | EasyPower, SYN-SPA | Difference |
|---|---:|---:|---:|
| G-1 output bus | 5.36 kA | 5.29 kA | -1.4% |
| EDP-1 after C-G1 | 5.26 kA | 5.21 kA | -0.9% |
| SBP-1 | 5.16 kA | 5.13 kA | -0.6% |

The 5% gate is now met on the generator as well. The higher generator current changes the generator-source arc flash: SBP-1 on generator power is 10.3 cal/cm2 at 18 in (2 s cap), up from 8.1. The construction-phase study should still use the vendor's X"d and decrement data.

**Branch buses read 5 to 13% higher in EasyPower** (LP-1, RP-1, EV-1, SEF-1). EasyPower's cable library uses conductor resistance at its 50 C operating temperature and a lower reactance than the hand model's NEC Chapter 9 Table 9 values at 75 C (4 AWG: 0.283 versus 0.31 ohm/1000 ft). The hand model is the conservative side for interrupting duty only where it is higher; the EasyPower values are used for the duty tables' cross-check.

**Arc-flash bolted current.** The arc-flash report uses the "Integrated" method: motor and generator contributions decay over the arc time, so at MSG-1 (0.3 s clearing) the bolted current used is 36.1 kA, not the 39.9 kA half-cycle value. The hand model held the half-cycle current for the whole arc, which explains its higher MSG-1, MCC-1 and DP-1 energies.

**52-F relay curve (C-14).** The hand model had used the C37.112 extremely inverse constants with TD 5. The SEL-751A U4 curve is the same shape with A and B divided by 5, so the relay was much faster than assumed. The hand model now uses the SEL constants. To stay selective with the T-1 150E fuses the pickup is raised from 400 A to 600 A (TD 5, instantaneous 4,000 A kept). LIS-1 in S2-MIN then clears in 0.96 s in EasyPower and 0.89 s in the hand model.

**208 V arc flash (C-13).** EasyPower gives 9 to 33 cal/cm2 at RP-4, LAB-1, OSP-2 and the T-2, T-3 and TX-OS secondaries, where the hand model gave under 1.2. Under IEEE 1584-2018 the reduced arc current (variation correction factor) at 208 V falls below the thermal-magnetic instantaneous pickups, so no device clears within the 2 s cap. The hand model's trip bands missed this. Mitigation is in PS-04: electronic-trip breakers with maintenance mode on the 480 V transformer breakers, and a lower instantaneous for RP-4 and the OSP-2 main. Values after mitigation are to be calculated.

**Where the programs agree exactly.** CAMPUS-13.2 (6.3 versus 6.34 cal/cm2 at 36 in, 52-M at 0.5 s), LIS-1 in S1-MAX (1.2 versus 1.15 cal/cm2, 0.099 s), T1-PRI fuse clearing, and the 480 V branch panels cleared instantaneously (within 0.1 to 0.3 cal/cm2).
