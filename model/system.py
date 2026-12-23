"""Design model of the fictional campus science building power system.

One source of truth for every input. The data book (PS-00), the hand checks (PS-06) and the
EasyPower data entry lists are all generated from this file.

Portfolio study of a fictional system. Not a sealed engineering study.
"""

# ---------------------------------------------------------------------------------------------
# Sources of data (referenced by key from the tables below)
# ---------------------------------------------------------------------------------------------
SOURCES = {
    "PLAN": "Project plan (Google Doc 'EasyPower Power System Study Portfolio Project - Plan', 2026-12-10): ratings fixed by the plan",
    "ASSUME": "Assumption for this fictional study, recorded in the assumptions list",
    "NEC-T9": "NFPA 70 (NEC) Chapter 9 Table 9: AC resistance and reactance, copper, PVC conduit, 600 V, 75 C",
    "NEC-310.16": "NFPA 70 (NEC) Table 310.16: ampacity, copper, 75 C column",
    "NEC-430.250": "NFPA 70 (NEC) Table 430.250: full-load current, three-phase induction motors, 460 V / 200 V columns",
    "SW-MV": "Southwire 15 kV MV-105 copper shielded cable data sheet: 4/0 Cu positive sequence 0.073 + j0.048 ohm/1000 ft",
    "IEEE141": "IEEE 141 / IEEE 551 typical machine reactances (LV induction motor X\" = 0.167 pu on rated kVA)",
    "IEEE1584-T8": "IEEE 1584-2018 Table 8 (typical gap and enclosure size) and Table 10 (typical working distance)",
    "GEN-TYP": "Typical 500 kW / 625 kVA 480 V diesel generator set data (subtransient reactance 0.15 pu, X/R 12); a real study uses the vendor's data sheet",
    "XFMR-TYP": "Typical dry-type transformer impedance and X/R for this size; a real study uses the nameplate or test report",
}

# ---------------------------------------------------------------------------------------------
# Buses. kv = nominal line-to-line voltage. eq = equipment class for arc flash and duty checks.
# rating_ka = short-circuit (withstand/interrupting) rating chosen for the equipment.
# ---------------------------------------------------------------------------------------------
BUSES = [
    # name,        kv,     eq,              rating_ka, description
    ("CAMPUS-13.2", 13.2,  "MV-SWGR",       25.0, "Campus 13.2 kV switchgear bus (source)"),
    ("LIS-1",      13.2,   "MV-SWITCH",     25.0, "600 A fused load-interrupter switch, line side of fuses"),
    ("T1-PRI",     13.2,   "MV-SWITCH",     25.0, "T-1 primary terminals (load side of the LIS-1 fuses)"),
    ("MSG-1",      0.48,   "LV-SWGR",       65.0, "480Y/277 V main switchgear, 3,000 A"),
    ("CH-1",       0.48,   "LV-DISC",       65.0, "Chiller CH-1 starter/disconnect, 300 hp"),
    ("MCC-1",      0.48,   "LV-MCC",        65.0, "Motor control center, 800 A"),
    ("P-1",        0.48,   "LV-DISC",       42.0, "Pump P-1 disconnect (75 hp motor branch)"),
    ("DP-1",       0.48,   "LV-SWBD",       65.0, "Distribution panel/switchboard, 1,200 A"),
    ("LP-1",       0.48,   "LV-PANEL",      35.0, "480Y/277 V lighting panel, 225 A (floor 1-2)"),
    ("LP-2",       0.48,   "LV-PANEL",      35.0, "480Y/277 V lighting panel, 225 A (floor 3)"),
    ("LP-3",       0.48,   "LV-PANEL",      35.0, "480Y/277 V lighting panel, 225 A (floor 4)"),
    ("T2-PRI",     0.48,   "LV-DISC",       65.0, "T-2 primary terminals"),
    ("DP-2",       0.208,  "LV-PANEL",      22.0, "208Y/120 V distribution panel, 1,000 A"),
    ("RP-1",       0.208,  "LV-PANEL",      10.0, "208Y/120 V receptacle panel, 225 A"),
    ("RP-2",       0.208,  "LV-PANEL",      10.0, "208Y/120 V receptacle panel, 225 A"),
    ("RP-3",       0.208,  "LV-PANEL",      10.0, "208Y/120 V receptacle panel, 225 A"),
    ("RP-4",       0.208,  "LV-PANEL",      10.0, "208Y/120 V receptacle panel, 225 A"),
    ("T3-PRI",     0.48,   "LV-DISC",       65.0, "T-3 primary terminals"),
    ("LAB-1",      0.208,  "LV-PANEL",      10.0, "208Y/120 V laboratory panel, 400 A"),
    ("G-1",        0.48,   "LV-SWBD",       65.0, "Generator G-1 output breaker enclosure"),
    ("EDP-1",      0.48,   "LV-SWBD",       65.0, "Emergency/standby switchboard, 800 A"),
    ("LS-1",       0.48,   "LV-PANEL",      22.0, "Life-safety panel 480Y/277 V, 225 A (fed by ATS-LS, 150 A)"),
    ("TLS-PRI",    0.48,   "LV-DISC",       22.0, "TX-LS primary terminals"),
    ("LS-2",       0.208,  "LV-PANEL",      10.0, "Life-safety panel 208Y/120 V, 100 A"),
    ("SBP-1",      0.48,   "LV-PANEL",      42.0, "Legally required standby panel 480 V, 400 A (fed by ATS-SB)"),
    ("EV-1",       0.48,   "LV-DISC",       22.0, "Elevator EV-1 disconnect (40 hp)"),
    ("EV-2",       0.48,   "LV-DISC",       22.0, "Elevator EV-2 disconnect (40 hp)"),
    ("SEF-1",      0.48,   "LV-DISC",       22.0, "Smoke exhaust fan SEF-1 disconnect (50 hp)"),
    ("OSP-1",      0.48,   "LV-PANEL",      42.0, "Optional standby panel 480 V, 400 A (fed by ATS-OS)"),
    ("TOS-PRI",    0.48,   "LV-DISC",       22.0, "TX-OS primary terminals"),
    ("OSP-2",      0.208,  "LV-PANEL",      10.0, "Optional standby panel 208Y/120 V (lab freezers), 225 A"),
]

# Transfer switches: load bus, normal source bus, emergency source bus, rating, NEC article
ATS = [
    ("ATS-LS", "LS-1",  "MSG-1", "EDP-1", 150, "700 (emergency)"),
    ("ATS-SB", "SBP-1", "MSG-1", "EDP-1", 400, "701 (legally required standby)"),
    ("ATS-OS", "OSP-1", "MSG-1", "EDP-1", 400, "702 (optional standby)"),
]

# ---------------------------------------------------------------------------------------------
# Utility source (Thevenin at the campus bus)
# ---------------------------------------------------------------------------------------------
UTILITY = {"bus": "CAMPUS-13.2", "mva_max": 250.0, "mva_min": 100.0, "xr": 15.0, "src": "PLAN (MVA); ASSUME (X/R 15)"}

# ---------------------------------------------------------------------------------------------
# Cables. ohm per 1000 ft per conductor (R, X) at 75 C; sets in parallel. Z0 = 3 x Z1 assumed.
# ---------------------------------------------------------------------------------------------
CABLE_DATA = {  # size: (R, X, ampacity 75C)  from NEC-T9 (PVC conduit) and NEC-310.16
    "14":   (3.1,   0.058, 20),
    "12":   (2.0,   0.054, 25),
    "10":   (1.2,   0.050, 35),
    "8":    (0.78,  0.052, 50),
    "6":    (0.49,  0.051, 65),
    "4":    (0.31,  0.048, 85),
    "3":    (0.25,  0.047, 100),
    "2":    (0.19,  0.045, 115),
    "1":    (0.15,  0.046, 130),
    "1/0":  (0.12,  0.044, 150),
    "2/0":  (0.10,  0.043, 175),
    "3/0":  (0.077, 0.042, 200),
    "4/0":  (0.062, 0.041, 230),
    "250":  (0.052, 0.041, 255),
    "300":  (0.044, 0.041, 285),
    "350":  (0.038, 0.040, 310),
    "500":  (0.027, 0.039, 380),
    "600":  (0.023, 0.039, 420),
    "MV-4/0": (0.073, 0.048, 260),   # SW-MV, 15 kV shielded, ampacity per manufacturer in duct (approx.)
}

CABLES = [
    # name,     from,          to,        size,    sets, length_ft, note
    ("C-1",     "CAMPUS-13.2", "LIS-1",   "MV-4/0", 1, 1200, "15 kV, 133% EPR, MV-105, in duct bank"),
    ("C-CH1",   "MSG-1",       "CH-1",    "4/0",    2, 150,  "chiller feeder"),
    ("C-MCC1",  "MSG-1",       "MCC-1",   "500",    2, 120,  "MCC feeder"),
    ("C-P1",    "MCC-1",       "P-1",     "1",      1, 100,  "75 hp pump branch (motor at P-1)"),
    ("C-DP1",   "MSG-1",       "DP-1",    "350",    4, 80,   "DP-1 feeder"),
    ("C-LP1",   "DP-1",        "LP-1",    "4/0",    1, 100,  ""),
    ("C-LP2",   "DP-1",        "LP-2",    "4/0",    1, 150,  ""),
    ("C-LP3",   "DP-1",        "LP-3",    "4/0",    1, 200,  ""),
    ("C-T2",    "MSG-1",       "T2-PRI",  "250",    2, 60,   "T-2 primary feeder"),
    ("C-DP2",   "T2-SEC",      "DP-2",    "500",    3, 20,   "T-2 secondary conductors; 3 x 500 (1,140 A) for the 1,000 A main, NEC 240.4(C)"),
    ("C-RP1",   "DP-2",        "RP-1",    "4/0",    1, 50,   ""),
    ("C-RP2",   "DP-2",        "RP-2",    "4/0",    1, 80,   ""),
    ("C-RP3",   "DP-2",        "RP-3",    "4/0",    1, 120,  ""),
    ("C-RP4",   "DP-2",        "RP-4",    "4/0",    1, 150,  ""),
    ("C-T3",    "DP-1",        "T3-PRI",  "2/0",    1, 50,   "T-3 primary feeder"),
    ("C-LAB1",  "T3-SEC",      "LAB-1",   "3/0",    2, 15,   "T-3 secondary conductors"),
    ("C-G1",    "G-1",         "EDP-1",   "350",    3, 75,   "generator to EDP-1"),
    ("C-LSN",   "MSG-1",       "ATS-LS:N", "1/0",   1, 90,   "ATS-LS normal feeder"),
    ("C-LSE",   "EDP-1",       "ATS-LS:E", "1/0",   1, 40,   "ATS-LS emergency feeder"),
    ("C-SBN",   "MSG-1",       "ATS-SB:N", "3/0",   2, 100,  "ATS-SB normal feeder"),
    ("C-SBE",   "EDP-1",       "ATS-SB:E", "3/0",   2, 50,   "ATS-SB emergency feeder"),
    ("C-OSN",   "MSG-1",       "ATS-OS:N", "3/0",   2, 110,  "ATS-OS normal feeder"),
    ("C-OSE",   "EDP-1",       "ATS-OS:E", "3/0",   2, 60,   "ATS-OS emergency feeder"),
    ("C-TLS",   "LS-1",        "TLS-PRI", "8",      1, 20,   "TX-LS primary"),
    ("C-LS2",   "TLS-SEC",     "LS-2",    "3",      1, 10,   "TX-LS secondary"),
    ("C-EV1",   "SBP-1",       "EV-1",    "4",      1, 150,  "elevator feeder (NEC 620)"),
    ("C-EV2",   "SBP-1",       "EV-2",    "4",      1, 150,  "elevator feeder (NEC 620)"),
    ("C-SEF1",  "SBP-1",       "SEF-1",   "4",      1, 200,  "smoke exhaust fan, roof"),
    ("C-TOS",   "OSP-1",       "TOS-PRI", "1",      1, 30,   "TX-OS primary; 1 AWG (130 A) for the 125 A breaker, NEC 240.4(B)"),
    ("C-OSP2",  "TOS-SEC",     "OSP-2",   "4/0",    1, 15,   "TX-OS secondary"),
]

# ---------------------------------------------------------------------------------------------
# Transformers: delta primary, solidly grounded wye secondary (Dyn1).
# T-1 ratings are fixed by the plan; the others are assumptions (XFMR-TYP).
# ---------------------------------------------------------------------------------------------
TRANSFORMERS = [
    # name,   pri bus,   sec bus (secondary terminals), kva, kv_p, kv_s, z_pct, xr, type, src
    # Taps: see TAPS below (primary tap, % of nominal primary voltage; -2.5 raises the secondary 2.5%)
    ("T-1",   "T1-PRI",  "MSG-1",   2000.0, 13.2, 0.48,  5.75, 8.0, "dry, VPI, 150 C rise, AA/FA 2,000/2,667 kVA", "PLAN (kVA, kV, Z); XFMR-TYP (X/R)"),
    ("T-2",   "T2-PRI",  "T2-SEC",   300.0, 0.48, 0.208, 4.50, 3.5, "dry, DOE 2016",        "PLAN (kVA); XFMR-TYP"),
    ("T-3",   "T3-PRI",  "T3-SEC",   112.5, 0.48, 0.208, 4.00, 2.5, "dry, DOE 2016",        "PLAN (kVA); XFMR-TYP"),
    ("TX-LS", "TLS-PRI", "TLS-SEC",   30.0, 0.48, 0.208, 3.50, 1.5, "dry",                  "PLAN (kVA); XFMR-TYP"),
    ("TX-OS", "TOS-PRI", "TOS-SEC",   75.0, 0.48, 0.208, 3.80, 2.0, "dry",                  "ASSUME (kVA); XFMR-TYP"),
]
# T2-SEC, T3-SEC, TLS-SEC, TOS-SEC are internal nodes (transformer secondary terminals) used only to
# place the secondary conductors; they are treated as buses in the calculation.
TAPS = {"T-1": -2.5, "T-2": -2.5}   # ASSUME: set in the load-flow study (PS-05) to hold 480 V and 208 V buses near 1.0 pu

INTERNAL_BUSES = [("T2-SEC", 0.208), ("T3-SEC", 0.208), ("TLS-SEC", 0.208), ("TOS-SEC", 0.208)]

# Source terminals: the line side of a main or generator breaker. Each is its own arc-flash location, because the
# breaker beside it cannot clear a fault there. The hand checks, the EasyPower export and the labels all read this list.
SOURCE_TERMINALS = [
    # name,     kv,    eq,        description,                                           panel whose main it feeds
    ("T1-SEC",  0.48,  "LV-TERM", "T-1 secondary terminals and MSG-1 main line side",       "MSG-1"),
    ("T2-SEC",  0.208, "LV-TERM", "T-2 secondary terminals (line side of the DP-2 main)",   "DP-2"),
    ("T3-SEC",  0.208, "LV-TERM", "T-3 secondary terminals (line side of the LAB-1 main)",  "LAB-1"),
    ("TLS-SEC", 0.208, "LV-TERM", "TX-LS secondary terminals (line side of the LS-2 main)", "LS-2"),
    ("TOS-SEC", 0.208, "LV-TERM", "TX-OS secondary terminals (line side of the OSP-2 main)", "OSP-2"),
    ("G1-TERM", 0.48,  "LV-TERM", "G-1 generator terminals (line side of CB-G1)",           "G-1"),
]

# ---------------------------------------------------------------------------------------------
# Generator
# ---------------------------------------------------------------------------------------------
GENERATOR = {"name": "G-1", "bus": "G-1", "kw": 500.0, "kva": 625.0, "kv": 0.48, "xd2": 0.15, "x2": 0.15,
             "x0": 0.07, "xr": 12.0, "grounding": "solid", "src": "PLAN (kW, kVA); GEN-TYP (reactances)"}

# ---------------------------------------------------------------------------------------------
# Motors. hp, bus, FLA (NEC 430.250), starter, contributes to faults?, running load factor
# VFD-fed motors do not contribute fault current (no regeneration path) - assumption A-9.
# ---------------------------------------------------------------------------------------------
MOTORS = [
    # name,   bus,      hp,  fla,  starter,   contributes, lf,  service
    ("CH-1",  "CH-1",   300, 361, "solid-state soft starter with bypass", True, 0.80, "normal"),
    ("P-1",   "P-1",     75,  96, "across the line",  True,  0.80, "normal"),
    ("P-2",   "MCC-1",   75,  96, "across the line",  True,  0.80, "normal"),
    ("P-3",   "MCC-1",   50,  65, "across the line",  True,  0.80, "normal"),
    ("P-4",   "MCC-1",   50,  65, "across the line",  True,  0.80, "normal"),
    ("CTF-1", "MCC-1",   30,  40, "across the line",  True,  0.80, "normal"),
    ("CTF-2", "MCC-1",   30,  40, "across the line",  True,  0.80, "normal"),
    ("AHU-1", "MCC-1",   60,  77, "VFD",              False, 0.80, "normal"),
    ("AHU-2", "MCC-1",   60,  77, "VFD",              False, 0.80, "normal"),
    ("AHU-3", "MCC-1",   60,  77, "VFD",              False, 0.80, "normal"),
    ("EV-1",  "EV-1",    40,  52, "VFD (traction elevator drive)", False, 0.60, "standby"),
    ("EV-2",  "EV-2",    40,  52, "VFD (traction elevator drive)", False, 0.60, "standby"),
    ("SEF-1", "SEF-1",   50,  65, "across the line (fire-rated bypass)", True, 0.90, "standby-fire"),
    ("EF-1",  "OSP-1",   30,  40, "VFD",              False, 0.85, "standby"),
    ("EF-2",  "OSP-1",   30,  40, "VFD",              False, 0.85, "standby"),
    ("EF-3",  "OSP-1",   30,  40, "VFD",              False, 0.85, "standby"),
]
MOTOR_XD2 = 0.167   # IEEE141, on rated kVA
MOTOR_KVA_PER_HP = 1.0
MOTOR_XR = {"large": 10.0, "small": 6.0}   # >50 hp / <=50 hp, ASSUME
MOTOR_EFF = 0.93
MOTOR_PF = 0.86
MOTOR_LRC_MULT = 6.0   # locked-rotor current / FLA (NEMA code G), ASSUME
MOTOR_LR_PF = 0.25

# ---------------------------------------------------------------------------------------------
# Static loads (constant power), kVA at pf
# ---------------------------------------------------------------------------------------------
LOADS = [
    # name,      bus,     kva,  pf,   service
    ("L-LP1",    "LP-1",   80.0, 0.92, "normal"),
    ("L-LP2",    "LP-2",   75.0, 0.92, "normal"),
    ("L-LP3",    "LP-3",   75.0, 0.92, "normal"),
    ("L-RP1",    "RP-1",   50.0, 0.90, "normal"),
    ("L-RP2",    "RP-2",   50.0, 0.90, "normal"),
    ("L-RP3",    "RP-3",   45.0, 0.90, "normal"),
    ("L-RP4",    "RP-4",   45.0, 0.90, "normal"),
    ("L-LAB1",   "LAB-1",  75.0, 0.90, "normal"),
    ("L-LS1",    "LS-1",   45.0, 0.95, "standby"),   # egress lighting, fire alarm, 277 V
    ("L-LS2",    "LS-2",   20.0, 0.95, "standby"),
    ("L-OSP1",   "OSP-1",  75.0, 0.90, "standby"),   # lab equipment on optional standby
    ("L-OSP2",   "OSP-2",  60.0, 0.85, "standby"),   # lab freezers
]

# ---------------------------------------------------------------------------------------------
# Protective devices. Type and settings used for the hand checks; EasyPower library models
# (manufacturer and trip unit) are recorded in the data book once chosen in EasyPower.
# protects = bus the device feeds (its load side); line = bus on its line side.
# ---------------------------------------------------------------------------------------------
DEVICES = [
    # name,     type,    line,          load,      frame/rating, settings dict
    ("52-F",   "relay",  "CAMPUS-13.2", "LIS-1",   1200, {"ct": 400, "pickup_a": 600, "curve": "U4", "td": 5.0,
                                                          "inst_a": 4000, "breaker_cycles": 5,
                                                          "maint_inst_a": 1500}),   # maintenance setting group (arc flash)
    ("F-T1",   "fuse",   "LIS-1",       "T1-PRI",  150,  {"type": "E-rated, standard speed", "e": 150}),
    ("MAIN-1", "lvpcb",  "MSG-1",       "MSG-1",   3000, {"ltpu": 1.0, "ltd": 12, "stpu": 4.0, "std": 0.3,
                                                          "inst": None, "ermx": 2.5, "gf_pu": 1200, "gf_d": 0.3}),
    ("CB-CH1", "lvpcb",  "MSG-1",       "CH-1",    600,  {"ltpu": 1.0, "ltd": 6, "stpu": 6.0, "std": 0.2, "inst": 12.0}),
    ("CB-MCC1","lvpcb",  "MSG-1",       "MCC-1",   800,  {"ltpu": 1.0, "ltd": 6, "stpu": 5.0, "std": 0.2, "inst": None}),
    ("CB-DP1", "lvpcb",  "MSG-1",       "DP-1",    1200, {"ltpu": 1.0, "ltd": 6, "stpu": 5.0, "std": 0.2, "inst": None,
                                                          "ermx": 2.5, "gf_pu": 600, "gf_d": 0.1}),   # GF: optional (NEC 215.10 Ex. 2), for selectivity with MAIN-1
    ("CB-T2",  "mccb",   "MSG-1",       "T2-PRI",  500,  {"inst_x": 10}),
    ("CB-SBN", "mccb",   "MSG-1",       "ATS-SB:N", 400, {"inst_x": 10}),
    ("CB-OSN", "mccb",   "MSG-1",       "ATS-OS:N", 400, {"inst_x": 10}),
    ("CB-LSN", "mccb",   "MSG-1",       "ATS-LS:N", 150, {"inst_x": 10}),
    ("CB-P1",  "mcp",    "MCC-1",       "P-1",     150,  {"inst_a": 1250}),   # HMCP150 dial C (library steps of 250 A)
    ("CB-LP1", "mccb",   "DP-1",        "LP-1",    225,  {"inst_x": 10}),
    ("CB-LP2", "mccb",   "DP-1",        "LP-2",    225,  {"inst_x": 10}),
    ("CB-LP3", "mccb",   "DP-1",        "LP-3",    225,  {"inst_x": 10}),
    ("CB-T3",  "mccb",   "DP-1",        "T3-PRI",  175,  {"inst_x": 10}),
    ("MAIN-DP2","mccb",  "T2-SEC",      "DP-2",    1000, {"inst_x": 5}),    # arc flash: was 8x (31.3 cal/cm2 at DP-2, no trip within 2 s)
    ("CB-RP1", "mccb",   "DP-2",        "RP-1",    225,  {"inst_x": 10}),
    ("CB-RP2", "mccb",   "DP-2",        "RP-2",    225,  {"inst_x": 10}),
    ("CB-RP3", "mccb",   "DP-2",        "RP-3",    225,  {"inst_x": 10}),
    ("CB-RP4", "mccb",   "DP-2",        "RP-4",    225,  {"inst_x": 10}),
    ("MAIN-LAB1","mccb", "T3-SEC",      "LAB-1",   400,  {"inst_x": 5}),    # arc flash: was 10x (13.2 cal/cm2 at LAB-1, no trip within 2 s)
    ("CB-G1",  "lvpcb",  "G-1",         "G-1",     800,  {"ltpu": 1.0, "ltd": 12, "stpu": 5.0, "std": 0.2, "inst": None,
                                                          "ermx": 1.5}),   # STPU equals the 400 A feeder MCCB inst (4,000 A); the 0.2 s delay gives the selectivity (NEC 700.32/701.32); ERMS for arc flash
    ("CB-LSE", "mccb",   "EDP-1",       "ATS-LS:E", 150, {"inst_x": 10}),
    ("CB-SBE", "mccb",   "EDP-1",       "ATS-SB:E", 400, {"inst_x": 10}),
    ("CB-OSE", "mccb",   "EDP-1",       "ATS-OS:E", 400, {"inst_x": 10}),
    ("CB-TLS", "mccb",   "LS-1",        "TLS-PRI", 45,   {"inst_x": 10}),
    ("MAIN-LS2","mccb",  "TLS-SEC",     "LS-2",    100,  {"inst_x": 10}),
    ("CB-EV1", "mccb",   "SBP-1",       "EV-1",    100,  {"inst_x": 10}),
    ("CB-EV2", "mccb",   "SBP-1",       "EV-2",    100,  {"inst_x": 10}),
    ("CB-SEF1","mccb",   "SBP-1",       "SEF-1",   150,  {"inst_x": 10}),
    ("CB-TOS", "mccb",   "OSP-1",       "TOS-PRI", 125,  {"inst_x": 10}),
    ("MAIN-OSP2","mccb", "TOS-SEC",     "OSP-2",   225,  {"inst_x": 10}),
]

# Arc-flash detection (light plus current) relays used in maintenance mode only: sensors in the listed
# arc-flash locations trip the named breaker. Clearing time = 5 ms detection + breaker operating time.
ARC_FLASH_RELAYS = [
    # name,      locations,              trips,  detection s, breaker s
    ("AFR-MSG1", ["T1-SEC", "MSG-1"],    "52-F", 0.005,       5 / 60.0),
]
# ---------------------------------------------------------------------------------------------
# Operating scenarios (plan: maximum, minimum, generator)
# ---------------------------------------------------------------------------------------------
SCENARIOS = {
    "S1-MAX": {"desc": "Utility at 250 MVA, all motors running, transfer switches on normal",
               "utility": "max", "gen": False, "ats": "N", "motors_off": []},
    "S2-MIN": {"desc": "Utility at 100 MVA, chiller CH-1 off (winter), transfer switches on normal",
               "utility": "min", "gen": False, "ats": "N", "motors_off": ["CH-1"]},
    "S3-GEN": {"desc": "Utility out, G-1 feeding EDP-1, transfer switches on emergency",
               "utility": None, "gen": True, "ats": "E", "motors_off": []},
}

# ---------------------------------------------------------------------------------------------
# Arc-flash equipment parameters by class (IEEE1584-T8). gap mm, working distance mm, enclosure mm (h, w, d)
# These are the inputs the EasyPower runs used, so the two models compare like for like (A-11). A panel no more
# than 203.2 mm (8 in) deep would count as a shallow enclosure in IEEE 1584-2018, with about a third less energy.
# ---------------------------------------------------------------------------------------------
AF_CLASS = {
    "MV-SWGR":   {"ec": "VCB", "gap": 152.0, "d": 914.4, "box": (1143.0, 762.0, 762.0)},
    "MV-SWITCH": {"ec": "VCB", "gap": 152.0, "d": 914.4, "box": (1143.0, 762.0, 762.0)},
    "LV-SWGR":   {"ec": "VCB", "gap": 32.0,  "d": 609.6, "box": (508.0, 508.0, 508.0)},
    "LV-SWBD":   {"ec": "VCB", "gap": 32.0,  "d": 609.6, "box": (508.0, 508.0, 508.0)},
    "LV-MCC":    {"ec": "VCB", "gap": 25.0,  "d": 457.2, "box": (355.6, 304.8, 254.0)},
    "LV-PANEL":  {"ec": "VCB", "gap": 25.0,  "d": 457.2, "box": (355.6, 304.8, 254.0)},
    "LV-DISC":   {"ec": "VCB", "gap": 32.0,  "d": 457.2, "box": (355.6, 304.8, 254.0)},
    "LV-TERM":   {"ec": "VCB", "gap": 32.0,  "d": 457.2, "box": (508.0, 508.0, 508.0)},   # source terminals, 18 in
}

ASSUMPTIONS = [
    "A-1 The system, building and campus are fictional. Every rating not fixed by the plan is an assumption chosen to be typical for a 2020s US installation.",
    "A-2 Utility (campus) source: 250 MVA maximum and 100 MVA minimum three-phase fault duty at 13.2 kV (plan); X/R = 15 at the campus bus.",
    "A-3 Pre-fault voltage 1.0 pu for short circuit; 13.2 kV campus bus held at 1.00 pu for load flow.",
    "A-4 Cable impedances from NEC Chapter 9 Table 9 (copper, PVC conduit) at 75 C; 15 kV cable from a Southwire MV-105 data sheet. Zero-sequence cable impedance taken as 3 x positive sequence.",
    "A-5 Transformer X/R ratios and the impedances of T-2, T-3, TX-LS and TX-OS are typical values; T-1 is 5.75% on 2,000 kVA per the plan. All transformers delta-wye, secondary solidly grounded. T-1 and T-2 are on their -2.5% primary taps (set in the load-flow study), the others at nominal; the short-circuit hand checks use nominal ratios.",
    "A-6 Generator G-1: 625 kVA, 480 V, X\"d = 0.15 pu, X2 = 0.15 pu, X0 = 0.07 pu, X/R = 12, solidly grounded neutral. A real study uses the vendor's data sheet and decrement curve.",
    "A-7 Induction motors: X\" = 0.167 pu on kVA = hp; X/R 10 above 50 hp and 6 at 50 hp and below; efficiency 0.93, running pf 0.86, locked-rotor current 6 x FLA at 0.25 pf.",
    "A-8 Running loads: motors at the listed load factor; panel loads as listed (constant kVA). The loads were set so T-1 runs near 70% and G-1 near 60% of rating (plan).",
    "A-9 VFD-fed motors (AHU-1..3, EV-1, EV-2, EF-1..3) do not contribute fault current. CH-1 has a soft starter with bypass and contributes; P-1..P-4, CTF-1, CTF-2 and SEF-1 start across the line.",
    "A-10 Scenario S2-MIN has the chiller off (winter); S3-GEN has the utility out and all three transfer switches on emergency.",
    "A-11 Arc flash: IEEE 1584-2018, VCB electrodes, typical gaps, working distances and enclosure sizes from IEEE 1584-2018 Tables 8 and 10. Panelboards, motor control centers and disconnects are taken as more than 203.2 mm (8 in) deep, as in the EasyPower runs; a shallower panel would have about a third less energy. Source terminals (transformer secondaries, generator terminals) are at 457.2 mm (18 in). Clearing time capped at 2 s where a person can move away (IEEE 1584-2018 6.9.1); results above 2 s without the cap are listed.",
    "A-12 208 V equipment is calculated with the IEEE 1584-2018 model like the rest (the 2018 edition removed the 125 kVA exemption); results are reported, not assumed zero.",
    "A-13 Out of scope (plan): 13.2 kV ground-fault protection, harmonics, stability, grounding design and field data collection.",
    "A-14 Campus side (fictional, for the one-line and the arc-flash result at the campus bus only): the utility's 13.2 kV service device and the campus main breaker 52-M are upstream of the campus bus; 52-M relay is taken as definite time 0.40 s plus a 5-cycle breaker, 0.5 s total clearing. Real values come from the campus.",
    "A-15 Arc flash at a panel or switchboard bus is cleared by that equipment's own main breaker (main taken as isolated from the bus); the line side of a main is a separate location cleared by the upstream device (T1-SEC is the MSG-1 example). The EasyPower model uses the same choice. In a panelboard the main shares the enclosure, so the label also gives the energy on the line side of the main.",
    "A-16 Settings in this file are the study's recommended settings. 52-F and CB-G1 were set for selective coordination (52-F above the T-1 fuses; CB-G1 short-time pickup at 4,000 A, equal to the instantaneous pickup of the 400 A EDP-1 feeders and delayed 0.2 s behind it, NEC 700.32 and 701.32). Maintenance-mode settings (MAIN-1 and CB-DP1 ERMS per NEC 240.87, CB-G1 ERMS, the 52-F maintenance group and arc-flash relay AFR-MSG1) apply only while someone works on energized equipment.",
]
