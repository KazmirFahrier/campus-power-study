"""Read and edit an EasyPower .dez one-line file (a zip holding EZP.U, a UTF-8 text database).

EZP.U holds a header and RECORD blocks. The first record of each equipment type lists "key=value" lines;
later records of the same type list the values only, in the same order. This module maps them by key so a
few fields that the CSV import cannot set (typical X/R switches, generator X0) can be set from model/system.py.
Floats are stored as "x" + IEEE-754 single precision hex; an empty value means "not entered".

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import struct
import zipfile


def fhex(v):
    if v == 0:
        return "x0"
    return "x" + struct.pack(">f", float(v)).hex()


def hexf(s):
    if not s or not s.startswith("x"):
        return None
    h = s[1:]
    if h == "0":
        return 0.0
    return struct.unpack(">f", bytes.fromhex(h.rjust(8, "0")))[0]


class Dez:
    def __init__(self, path):
        self.path = path
        with zipfile.ZipFile(path) as z:
            self.members = {n: z.read(n) for n in z.namelist()}
            self.infos = {i.filename: i for i in z.infolist()}
        raw = self.members["EZP.U"].decode("utf-8-sig")
        self.lines = raw.split("\r\n")
        self.keys = {}      # type -> list of keys
        self.recs = []      # dicts: type, name, start (index of first value line), n
        cur = None
        for i, l in enumerate(self.lines):
            if l.startswith("RECORD="):
                cur = {"type": l.split("'", 1)[1], "start": i + 1, "vals": []}
                self.recs.append(cur)
            elif l == "ENDREC":
                cur = None
            elif cur is not None and l.startswith("\t"):
                cur["vals"].append(l[1:])
        for r in self.recs:
            if r["type"] not in self.keys and "=" in r["vals"][0]:
                self.keys[r["type"]] = [v.split("=", 1)[0] for v in r["vals"]]
        for r in self.recs:
            ks = self.keys.get(r["type"])
            r["first"] = "=" in r["vals"][0]
            if ks:
                r["map"] = {k: i for i, k in enumerate(ks)}
                r["name"] = self.get(r, "szName") if "szName" in ks else None

    def get(self, r, key):
        i = self.keys[r["type"]].index(key)
        v = r["vals"][i]
        return v.split("=", 1)[1] if r["first"] else v

    def set(self, r, key, value):
        i = self.keys[r["type"]].index(key)
        r["vals"][i] = f"{key}={value}" if r["first"] else str(value)
        self.lines[r["start"] + i] = "\t" + r["vals"][i]

    def find(self, typ, name):
        for r in self.recs:
            if r["type"] == typ and r.get("name") == name:
                return r
        raise KeyError((typ, name))

    def of_type(self, typ):
        return [r for r in self.recs if r["type"] == typ]

    def save(self, path=None):
        path = path or self.path
        self.members["EZP.U"] = ("﻿" + "\r\n".join(self.lines)).encode("utf-8")
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for n, data in self.members.items():
                z.writestr(self.infos[n], data, compress_type=zipfile.ZIP_DEFLATED)
