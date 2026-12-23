"""Simplified protective-device time-current models for the hand checks (PS-06).

These are generic curve shapes (IEEE C37.112 relay curves, electronic LSI trip units, thermal-magnetic
molded-case breakers, an E-rated fuse interpolated between known points). They are good enough to check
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
          # SEL U-curves as printed in the SEL-751A instruction manual. An SEL time dial is close to 5 x the
          # C37.112 dial for the same shape, but the constants are SEL's own, not C37.112 divided by 5.
          "U3": (3.88, 0.0963, 2.0), "U4": (5.67, 0.0352, 2.0)}   # very inverse, extremely inverse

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


# Total clearing of the 150E fuse (S&C SM-5S, standard speed): amperes at 13.2 kV, seconds. The last four points are
# the times EasyPower's library curve gave in the arc-flash runs (easypower/results: T1-SEC in S2-MIN and S1-MAX at
# 18.994 and 21.748 kA on the 480 V side, T1-PRI in S2-MIN and S1-MAX). The first is the E-rating definition (ANSI
# C37.46: above 100E, melts in 600 s at 220% to 264% of the rating). Between the first two points the real curve lies
# below the straight line, so the model is on the slow side there. These points come from EasyPower, so the
# clearing times of F-T1 in the two models are not independent of each other.
FUSE_TOTAL_CLEAR = {150: [(396.0, 600.0), (690.7, 1.447), (790.8, 1.075), (3927.0, 0.069), (9304.0, 0.027)]}
FUSE_CURRENT_TOL = 1.10   # total clearing is drawn at +10% in current over minimum melt (S&C, 10E to 400E)
FUSE_ARCING_S = 0.016     # s, arcing time (about one cycle) included in total clearing


def fuse_time(I_a, st):
    """Total clearing time: straight lines on log-log axes between the points above, flat beyond the last one."""
    pts = FUSE_TOTAL_CLEAR[st["e"]]
    if I_a < pts[0][0]:
        return INF
    for (i0, t0), (i1, t1) in zip(pts, pts[1:]):
        if I_a <= i1:
            return t0 * (I_a / i0) ** (math.log(t1 / t0) / math.log(i1 / i0))
    return pts[-1][1]


def fuse_melt_time(I_a, st):
    """Minimum melting time, worked back from total clearing. A device below the fuse must clear before this."""
    return max(0.0, fuse_time(I_a * FUSE_CURRENT_TOL, st) - FUSE_ARCING_S)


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
