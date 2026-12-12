"""Simplified protective-device time-current models for the hand checks (PS-06).

These are generic curve shapes (IEEE C37.112 relay curves, electronic LSI trip units, thermal-magnetic
molded-case breakers, an E-rated fuse fitted to its E-rating definition). They are good enough to check
EasyPower's clearing times to within a band; the EasyPower library curves govern the study.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "model"))
import system as S  # noqa: E402

INF = float("inf")

# IEEE C37.112-2018 inverse-time constants: t = TD * (A / (M^p - 1) + B)
C37112 = {"MI": (0.0515, 0.1140, 0.02), "VI": (19.61, 0.491, 2.0), "EI": (28.2, 0.1217, 2.0),
          # SEL U-curves (SEL-751A instruction manual): the C37.112 shapes with A and B divided by 5,
          # so an SEL time dial is 5 x the C37.112 dial for the same curve. U4 = extremely inverse.
          "U3": (3.88, 0.0963, 2.0), "U4": (5.64, 0.02434, 2.0)}

PCB_INST_CLEAR = 0.050    # s, LV power circuit breaker instantaneous total clearing (3 cycles)
MCCB_INST_CLEAR = 0.025   # s, molded-case breaker instantaneous total clearing (1.5 cycles)
STD_MARGIN = 0.05         # s, added to the short-time delay band setting for total clearing


def relay_time(I_a, st, maint=False):
    """I_a in primary amperes. In maintenance mode the relay uses its maintenance setting group
    (a lower instantaneous pickup, maint_inst_a) when one is set."""
    t_brk = st["breaker_cycles"] / 60.0
    inst = st.get("maint_inst_a") if (maint and st.get("maint_inst_a")) else st.get("inst_a")
    if inst and I_a >= inst:
        return 0.016 + t_brk
    M = I_a / st["pickup_a"]
    if M <= 1.0:
        return INF
    A, B, p = C37112[st["curve"]]
    return st["td"] * (A / (M ** p - 1) + B) + t_brk


def fuse_time(I_a, st):
    """E-rated fuse, standard speed. Minimum melt fitted to the E-rating definition (melts at 240% of the
    E rating in 600 s, ANSI C37.46) with a slope of 4 on log-log axes; total clearing = 1.25 x melt + 0.01 s."""
    e = st["e"]
    i600 = 2.4 * e
    if I_a <= i600:
        return INF
    t_melt = 600.0 * (i600 / I_a) ** 4
    return max(0.01, 1.25 * t_melt + 0.01)


def lvpcb_time(I_a, st, frame, maint=False):
    ir = st["ltpu"] * frame
    if maint and st.get("ermx") and I_a >= st["ermx"] * frame:
        return PCB_INST_CLEAR
    if st.get("inst") and I_a >= st["inst"] * frame:
        return PCB_INST_CLEAR
    t = INF
    M = I_a / ir
    if M > 1.05:
        t = st["ltd"] * (6.0 / M) ** 2 + STD_MARGIN
    if st.get("stpu") and I_a >= st["stpu"] * ir:
        t = min(t, st["std"] + STD_MARGIN)
    return t


def mccb_time(I_a, st, frame):
    if I_a >= st["inst_x"] * frame:
        return MCCB_INST_CLEAR
    M = I_a / frame
    if M <= 1.1:
        return INF
    return 30.0 * (6.0 / M) ** 2   # upper thermal band, about 30 s at 6 x rating


def mcp_time(I_a, st):
    return MCCB_INST_CLEAR if I_a >= st["inst_a"] else INF


def trip_time(dev, I_ka, maint=False):
    name, typ, line, load, frame, st = dev
    I_a = I_ka * 1000.0
    if typ == "relay":
        return relay_time(I_a, st, maint)
    if typ == "fuse":
        return fuse_time(I_a, st)
    if typ == "lvpcb":
        return lvpcb_time(I_a, st, frame, maint)
    if typ == "mccb":
        return mccb_time(I_a, st, frame)
    if typ == "mcp":
        return mcp_time(I_a, st)
    raise ValueError(typ)


def device_on_branch(net):
    """Map branch name -> device, using the device's load-side node (the end of its parent branch)."""
    out = {}
    for dev in S.DEVICES:
        load = dev[3]
        if load in net.parent and net.parent[load]:
            out[net.parent[load][1][0]] = dev
    return out
