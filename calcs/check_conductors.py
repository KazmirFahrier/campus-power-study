"""Conductor protection check (NEC 240.4): each feeder's ampacity against the rating of the device that
protects it. Motor branch circuits (NEC 240.4(G), Article 430) and the 15 kV cable (NEC 240.101) are
checked by their own rules. Writes calcs/out/conductor_protection.csv.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "model"))
import system as S  # noqa: E402

STD = [15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450,
       500, 600, 700, 800, 1000, 1200, 1600, 2000, 2500, 3000]
MOTOR_LOAD = {m[1]: m for m in S.MOTORS if m[1] not in ("MCC-1", "OSP-1")}


def main():
    by_load = {d[3]: d for d in S.DEVICES}
    rows = []
    for c in S.CABLES:
        name, fr, to, size, sets, length, note = c
        amp = S.CABLE_DATA[size][2] * sets
        # the device protecting the cable: on its load end (to) or, for transformer secondary conductors, the
        # main on the panel the conductors feed
        dev = by_load.get(to) or by_load.get(fr)
        if dev is None:
            rows.append([name, size, sets, amp, "", "", "", "no device in the model (ATS emergency side or MV)"])
            continue
        rating = dev[4]
        if name == "C-G1":
            g = S.GENERATOR
            fla = g["kva"] / (3 ** 0.5 * g["kv"])
            rule, ok = "NEC 445.13: ampacity >= 115% of generator FLA", amp >= 1.15 * fla
        elif size.startswith("MV"):
            rule, ok = "NEC 240.101(A): relay pickup <= 6 x ampacity", S.DEVICES[0][5]["pickup_a"] <= 6 * amp
        elif to in MOTOR_LOAD:
            m = MOTOR_LOAD[to]
            rule, ok = "NEC 430.22 (125% FLA) and 240.4(G)", amp >= 1.25 * m[3]
        elif rating <= 800:
            nxt = min(s for s in STD if s >= amp)
            rule, ok = "NEC 240.4(B): next standard size up to 800 A", rating <= nxt
        else:
            rule, ok = "NEC 240.4(C): ampacity >= device rating above 800 A", amp >= rating
        rows.append([name, size, sets, amp, dev[0], rating, rule, "ok" if ok else "FAIL"])
    with open(os.path.join(HERE, "out", "conductor_protection.csv"), "w", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["cable", "size", "sets", "ampacity_a", "device", "device_a", "rule", "check"])
        cw.writerows(rows)
    for r in rows:
        if r[-1] != "ok":
            print(r)


if __name__ == "__main__":
    main()
