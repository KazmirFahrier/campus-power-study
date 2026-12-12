"""Set, in a saved EasyPower .dez, the values the CSV import cannot set, from model/system.py.

  - Series C thermal-magnetic breakers whose style lists several frames of one size (HFD, HLD, HMCP150):
    library frame description, trip rating, instantaneous setting.
  - Transformer X/R (and zero-sequence Z, X0/R0 = positive sequence for these delta-wye dry types),
    motor X/R, generator X/R, X0 and control bus: EasyPower would otherwise use its typical values.

Usage: python easypower/fix_dez.py in.dez out.dez
Open out.dez in EasyPower and save it again: EasyPower recomputes the per-unit fields from these entries.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))

from dez import Dez, fhex  # noqa: E402
from model import system as S  # noqa: E402
from build_ezp_import import tm_frame, MCP_FRAME  # noqa: E402


def main(src, dst):
    d = Dez(src)
    log = []

    def put(r, k, v):
        d.set(r, k, v)
        log.append(f"{r['type']:15s} {r['name']:10s} {k} = {v}")

    for name, kind, line, load, rating, st in S.DEVICES:
        if kind == "mcp":
            r = d.find("LV Breaker", name)
            put(r, "s_frame_size", MCP_FRAME)
            put(r, "r_tmgn_amp", fhex(rating))
            put(r, "r_frame_inst", fhex(st["inst_a"]))
            put(r, "r_ext_inst_amps", fhex(st["inst_a"]))
            put(r, "s_ext_inst_sett", f"{st['inst_a']:g}")
            put(r, "c_fixed_inst", "0")
        elif kind == "mccb" and rating <= 600:
            style, frame, desc = tm_frame(rating)
            r = d.find("LV Breaker", name)
            put(r, "s_frame_size", desc)
            put(r, "r_tmgn_amp", fhex(rating))
            if style == "HFD":
                put(r, "c_fixed_inst", "1")
            else:
                put(r, "r_ext_ltpu_amps", fhex(rating))
                put(r, "r_ext_trip_amps", fhex(rating))
                put(r, "r_frame_inst", fhex(st["inst_x"]))
                put(r, "r_ext_inst_amps", fhex(st["inst_x"]))
                put(r, "s_ext_inst_sett", f"{st['inst_x']:g}")
                put(r, "c_fixed_inst", "0")

    for name, p, s, kva, kvp, kvs, z, xr, typ, src_ in S.TRANSFORMERS:
        r = d.find("2W Transformer", name)
        put(r, "c_autocalc_xr_ratio", "0")
        put(r, "r_x_r_ratio", fhex(xr))
        put(r, "c_autocalc_z0", "0")
        put(r, "r_z0_percent", fhex(z))
        put(r, "r_x0_r0_ratio", fhex(xr))

    for name, b, hp, fla, starter, contrib, lf, service in S.MOTORS:
        r = d.find("Motor", "M-" + name if name == b else name)
        put(r, "c_autocalc_impedance", "0")
        put(r, "r_x_r_ratio", fhex(S.MOTOR_XR["large"] if hp > 50 else S.MOTOR_XR["small"]))

    g = S.GENERATOR
    r = d.find("Generator", "G1-GEN")
    put(r, "r_x_r_ratio", fhex(g["xr"]))
    put(r, "r_react_X0", fhex(g["x0"] * 100))
    put(r, "a_ctrl_bus_rec", d.get(r, "a_to_bus_rec"))

    d.save(dst)
    print("\n".join(log))
    print(f"{len(log)} values set -> {dst}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
