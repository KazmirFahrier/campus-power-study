"""Write relay R-52F (SEL-751A, 51/50 IEEE, U4) into an EasyPower .dez and attach it to CT-52-F.

EasyPower cannot import relays, and at the VM's 800x600 screen the relay dialog's CT list would not open,
so the relay symbol is placed in the program (it gets its graphics there) and its data is written here.
Settings come from model/system.py (feeder relay 52-F). Usage: add_relay.py in.dez out.dez [keys.txt]
relay_function_keys.txt lists the Relay Functions record keys of EasyPower 2026 (taken from a saved file).

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import os
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
from dez import Dez, fhex  # noqa: E402
from model import system as S  # noqa: E402

ST = next(d[5] for d in S.DEVICES if d[0] == "52-F")
assert ST["curve"] == "U4"
CT_RATIO = (float(ST["ct"]), 5.0)
PICKUP_A, TD, INST_A = float(ST["pickup_a"]), ST["td"], float(ST["inst_a"])   # primary amps; SEL U4 dial
CURVE = "U4, US Extremely Inv."               # SEL U4: C37.112 extremely inverse shape, SEL dial scaling
src, out = sys.argv[1:3]
tpl = sys.argv[3] if len(sys.argv) > 3 else os.path.join(HERE, "relay_function_keys.txt")
d = Dez(src)
rel, ct, brk = d.of_type("Relay")[0], d.find("Current Transformer", "CT-52-F"), d.find("HV Breaker", "52-F")
ra, ca, ba = d.get(rel, "nADDR"), d.get(ct, "nADDR"), d.get(brk, "nADDR")
for k, v in dict(szName="R-52F", s_mfr_id="Schweitzer", s_type_id="SEL-751A", a_ct1=ca, s_text1="51",
                 s_text2="50", c_dc_offset="1", c_mult_func="0", l_no_units="3").items():
    d.set(rel, k, v)
d.set(ct, "a_conn1", ra)
n = CT_RATIO[0] / CT_RATIO[1]
vals = dict(c_sst="0", sFuncID="1", sDeviceFunc="51/50 IEEE", byDFType="0", aCT=ca,
            fSec1RangeMin=fhex(0.5), fSec1RangeMax=fhex(16), fSec1Setting=fhex(PICKUP_A / n),
            sSec2Curve=CURVE, fSec2RangeMin=fhex(0.5), fSec2RangeMax=fhex(15), fSec2Setting=fhex(TD),
            fSec3RangeMin=fhex(0.5), fSec3RangeMax=fhex(100), fSec3Setting=fhex(INST_A / n),
            fSec4Delay=fhex(0), bTickMark="1", bPlotTCC="1", tccAutoScale="1",
            r_ext_sec1_amp=fhex(PICKUP_A), r_ext_sec3_amp=fhex(INST_A),
            r_ext_ct_ratio_1=fhex(CT_RATIO[0]), r_ext_ct_ratio_2=fhex(CT_RATIO[1]),
            dbaBrkTripEqp=ba, r_dat_sensor=fhex(CT_RATIO[0]),
            guidRow="{" + str(uuid.uuid4()).upper() + "}")
keys = [l.strip().split("=", 1)[0] for l in open(tpl, encoding="utf-8-sig") if "=" in l]
blank = {k: "" for k in keys}
blank.update({k: "0" for k in keys if k.startswith(("by", "b", "c_"))})
blank.update(vals)
rec = ["RECORD=10002  'Relay Functions"] + [f"\t{k}={blank[k]}" for k in keys] + ["ENDREC"]
end = rel["start"] + len(rel["vals"])          # ENDREC line; GRAPHICS line follows
assert d.lines[end] == "ENDREC" and d.lines[end + 1].startswith("GRAPHICS")
d.lines[end + 2:end + 2] = rec
d.save(out)
print("relay", ra, "-> CT", ca, "trips", ba, "pickup", PICKUP_A / n, "A sec, inst", INST_A / n, "A sec")
