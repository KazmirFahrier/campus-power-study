"""Independent network model for the hand checks (PS-06): per-unit impedances, sequence networks,
short circuit, load flow and motor starting. Written to check EasyPower, not to replace it.

Portfolio study of a fictional system. Not a sealed engineering study.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "model"))
import system as S  # noqa: E402

SBASE = 10.0  # MVA
LINK_Z = complex(1e-6, 1e-6)  # pu, for breaker/fuse/ATS links


def zbase(kv):
    return kv * kv / SBASE


def ibase_ka(kv):
    return SBASE / (math.sqrt(3) * kv)


def zxr(zmag, xr):
    r = zmag / math.sqrt(1 + xr * xr)
    return complex(r, r * xr)


class Net:
    """Network for one scenario. Branches are series elements; shunts are sources and motors."""

    def __init__(self, scenario, utility_level=None, gen_xd=None):
        sc = S.SCENARIOS[scenario]
        self.scenario = scenario
        self.sc = sc
        self.kv = {}
        for b in S.BUSES:
            self.kv[b[0]] = b[1]
        for b, kv in S.INTERNAL_BUSES:
            self.kv[b] = kv
        self.kv["T1-SEC"] = 0.48
        self.kv["G1-TERM"] = 0.48
        for a in S.ATS:
            self.kv[a[0] + ":N"] = 0.48
            self.kv[a[0] + ":E"] = 0.48
        self.branches = []  # (name, from, to, z1, z0, kind) ; z0=None means open in zero sequence
        self.shunt1 = {}   # bus -> list of (name, z1)
        self.shunt0 = {}   # bus -> list of (name, z0)
        self.parent = {}
        self.taps = {}

        def add(name, f, t, z1, z0, kind):
            self.branches.append((name, f, t, z1, z0, kind))

        # cables
        for name, f, t, size, sets, L, _ in S.CABLES:
            r, x, _a = S.CABLE_DATA[size]
            zohm = complex(r, x) * L / 1000.0 / sets
            z1 = zohm / zbase(self.kv[f])
            add(name, f, t, z1, 3 * z1, "cable")
        # fuse link LIS-1 -> T1-PRI, main breaker link T1-SEC -> MSG-1, generator breaker link
        add("LINK-F-T1", "LIS-1", "T1-PRI", LINK_Z, LINK_Z, "link")
        add("LINK-MAIN-1", "T1-SEC", "MSG-1", LINK_Z, LINK_Z, "link")
        add("LINK-CB-G1", "G1-TERM", "G-1", LINK_Z, LINK_Z, "link")
        # transformers (Dyn): zero sequence secondary-to-ground through Zt, primary isolated
        for name, p, s, kva, kvp, kvs, z, xr, _typ, _src in S.TRANSFORMERS:
            if name == "T-1":
                s = "T1-SEC"
            zt = zxr(z / 100.0 * SBASE / (kva / 1000.0), xr)
            add(name, p, s, zt, None, "xfmr")
            self.taps[name] = 1.0 + S.TAPS.get(name, 0.0) / 100.0
            self.shunt0.setdefault(s, []).append((name + " (Y-gnd)", zt))
        # transfer switches
        pos = sc["ats"]
        for name, load, nsrc, esrc, amps, art in S.ATS:
            add(name, f"{name}:{pos}", load, LINK_Z, LINK_Z, "ats")
        # remove open ATS-side feeder cables (the unused source side) so the network stays radial
        open_side = "E" if pos == "N" else "N"
        self.branches = [b for b in self.branches if not b[2].endswith(":" + open_side)]
        # utility
        if sc["utility"]:
            mva = S.UTILITY["mva_max"] if sc["utility"] == "max" else S.UTILITY["mva_min"]
            if utility_level:
                mva = utility_level
            zu = zxr(SBASE / mva, S.UTILITY["xr"])
            self.shunt1.setdefault(S.UTILITY["bus"], []).append(("UTILITY", zu))
            self.source = S.UTILITY["bus"]
            self.utility_z = zu
        # generator
        if sc["gen"]:
            g = S.GENERATOR
            xd = gen_xd if gen_xd else g["xd2"]
            zg = zxr(xd * SBASE / (g["kva"] / 1000.0), g["xr"])
            zg0 = zxr(g["x0"] * SBASE / (g["kva"] / 1000.0), g["xr"])
            self.shunt1.setdefault("G1-TERM", []).append(("G-1", zg))
            self.shunt0.setdefault("G1-TERM", []).append(("G-1", zg0))
            self.source = "G1-TERM"
            self.gen_z = zg
        # drop the parts of the system that are not energised in this scenario
        self._prune()
        # motors (only energised ones, and only contributors)
        self.motors = []
        for name, bus, hp, fla, starter, contrib, lf, service in S.MOTORS:
            if bus not in self.nodes or name in sc["motors_off"]:
                continue
            if service == "standby-fire" and not sc["gen"]:
                continue  # smoke exhaust fan runs only in a fire; S3 is the generator case
            self.motors.append((name, bus, hp, fla, starter, contrib, lf))
            if contrib:
                xr = S.MOTOR_XR["large"] if hp > 50 else S.MOTOR_XR["small"]
                zm = zxr(S.MOTOR_XD2 * SBASE / (hp * S.MOTOR_KVA_PER_HP / 1000.0), xr)
                self.shunt1.setdefault(bus, []).append((name, zm))
        self.loads = [l for l in S.LOADS if l[1] in self.nodes]
        self.index = {b: i for i, b in enumerate(self.nodes)}
        self._tree()

    def _prune(self):
        adj = {}
        for name, f, t, z1, z0, kind in self.branches:
            adj.setdefault(f, []).append(t)
            adj.setdefault(t, []).append(f)
        seen, stack = set(), [self.source]
        while stack:
            n = stack.pop()
            if n in seen:
                continue
            seen.add(n)
            stack.extend(adj.get(n, []))
        self.branches = [b for b in self.branches if b[1] in seen and b[2] in seen]
        self.nodes = sorted(seen)
        self.shunt1 = {k: v for k, v in self.shunt1.items() if k in seen}
        self.shunt0 = {k: v for k, v in self.shunt0.items() if k in seen}

    def _tree(self):
        adj = {}
        for br in self.branches:
            adj.setdefault(br[1], []).append((br[2], br))
            adj.setdefault(br[2], []).append((br[1], br))
        self.parent = {self.source: None}
        order = [self.source]
        for n in order:
            for m, br in adj.get(n, []):
                if m not in self.parent:
                    self.parent[m] = (n, br)
                    order.append(m)

    def path_branches(self, bus):
        """Branches from the source down to bus, source end first."""
        out = []
        n = bus
        while self.parent.get(n):
            p, br = self.parent[n]
            out.append(br)
            n = p
        return list(reversed(out))

    def ybus(self, seq=1, part=None, extra_shunts=None):
        n = len(self.nodes)
        Y = np.zeros((n, n), dtype=complex)

        def sel(z):
            if part == "R":
                return complex(max(z.real, 1e-9), 0)
            if part == "X":
                return complex(0, max(z.imag, 1e-9))
            return z

        for name, f, t, z1, z0, kind in self.branches:
            z = z1 if seq == 1 else z0
            if z is None:
                continue
            y = 1 / sel(z)
            i, j = self.index[f], self.index[t]
            Y[i, i] += y
            Y[j, j] += y
            Y[i, j] -= y
            Y[j, i] -= y
        sh = self.shunt1 if seq == 1 else self.shunt0
        for bus, lst in sh.items():
            for _nm, z in lst:
                Y[self.index[bus], self.index[bus]] += 1 / sel(z)
        for bus, z in (extra_shunts or []):
            Y[self.index[bus], self.index[bus]] += 1 / sel(z)
        # tiny shunt so floating zero-sequence islands stay invertible
        Y += np.eye(n) * 1e-9
        return Y

    def zbus(self, seq=1, part=None):
        return np.linalg.inv(self.ybus(seq, part))


def short_circuit(net):
    """3-phase and line-to-ground bolted faults at every node. Returns dict per node."""
    Z1 = net.zbus(1)
    Z0 = net.zbus(0)
    ZR = net.zbus(1, "R")
    ZX = net.zbus(1, "X")
    res = {}
    for b, k in net.index.items():
        z1 = Z1[k, k]
        z0 = Z0[k, k]
        ib = ibase_ka(net.kv[b])
        i3 = 1.0 / abs(z1) * ib
        ilg = 3.0 / abs(2 * z1 + z0) * ib
        xr_ansi = ZX[k, k].imag / ZR[k, k].real
        # branch currents for a 3-phase fault at k (for device duty and clearing times)
        If = 1.0 / z1
        V = 1.0 - Z1[:, k] * If
        br_i = {}
        for name, f, t, bz1, bz0, kind in net.branches:
            i, j = net.index[f], net.index[t]
            br_i[name] = abs((V[i] - V[j]) / bz1) * ibase_ka(net.kv[f])
        res[b] = {"kv": net.kv[b], "i3_ka": i3, "ilg_ka": ilg, "xr": xr_ansi, "z1": z1, "z0": z0,
                  "branch_ka": br_i}
    return res


def asym_factor(xr, eq_class, i_sym_ka, kv):
    """Multiplying factor to compare a calculated symmetrical current with an equipment rating tested
    at a lower X/R (IEEE C37.13 / UL 489 / UL 1558 practice). MV equipment: none below X/R 17."""
    if kv > 1.0:
        return 1.0 if xr <= 17 else math.sqrt(1 + 2 * math.exp(-2 * math.pi / xr)) / math.sqrt(1 + 2 * math.exp(-2 * math.pi / 17))
    if eq_class in ("LV-SWGR",):  # low-voltage power circuit breakers, test X/R 6.6
        txr = 6.6
        f = math.sqrt(1 + 2 * math.exp(-2 * math.pi / xr)) / math.sqrt(1 + 2 * math.exp(-2 * math.pi / txr))
    else:  # molded-case breakers (UL 489): test pf depends on the rating
        if i_sym_ka > 20:
            txr = 4.9
        elif i_sym_ka > 10:
            txr = 3.18
        else:
            txr = 1.73
        f = (1 + math.exp(-math.pi / xr)) / (1 + math.exp(-math.pi / txr))
    return max(1.0, f)


# ---------------------------------------------------------------------------------------------
# Load flow (Newton-Raphson, polar) with constant-power loads; slack = source node at 1.0 pu
# behind nothing (the utility/generator Thevenin is not part of the load-flow network).
# ---------------------------------------------------------------------------------------------
def bus_loads(net, extra=None):
    P = {b: 0.0 for b in net.nodes}
    Q = {b: 0.0 for b in net.nodes}
    for name, bus, hp, fla, starter, contrib, lf in net.motors:
        p = hp * 0.746 * lf / S.MOTOR_EFF / 1000.0  # MW
        q = p * math.tan(math.acos(S.MOTOR_PF))
        P[bus] += p / SBASE
        Q[bus] += q / SBASE
    for name, bus, kva, pf, service in net.loads:
        P[bus] += kva * pf / 1000.0 / SBASE
        Q[bus] += kva * math.sin(math.acos(pf)) / 1000.0 / SBASE
    for bus, p, q in (extra or []):
        P[bus] += p
        Q[bus] += q
    return P, Q


def load_flow(net, extra_loads=None, shunts=None, slack=None, slack_v=1.0, Ybus=None, tol=1e-7):
    slack = slack or net.source
    if Ybus is None:
        # network only (no source/motor shunts) plus constant-impedance shunts given
        n = len(net.nodes)
        Ybus = np.zeros((n, n), dtype=complex)
        for name, f, t, z1, z0, kind in net.branches:
            y = 1 / z1
            a = net.taps.get(name, 1.0) if kind == "xfmr" else 1.0
            i, j = net.index[f], net.index[t]
            Ybus[i, i] += y / (a * a)
            Ybus[j, j] += y
            Ybus[i, j] -= y / a
            Ybus[j, i] -= y / a
        for bus, z in (shunts or []):
            Ybus[net.index[bus], net.index[bus]] += 1 / z
    P, Q = bus_loads(net, extra_loads)
    n = len(net.nodes)
    s = net.index[slack]
    V = np.ones(n, dtype=complex) * slack_v
    pq = [i for i in range(n) if i != s]
    Pspec = np.array([-P[b] for b in net.nodes])
    Qspec = np.array([-Q[b] for b in net.nodes])
    for it in range(50):
        Sc = V * np.conj(Ybus @ V)
        dP = Pspec - Sc.real
        dQ = Qspec - Sc.imag
        mis = np.concatenate([dP[pq], dQ[pq]])
        if np.max(np.abs(mis)) < tol:
            break
        # numerical Jacobian in (theta, |V|)
        th = np.angle(V)
        vm = np.abs(V)
        x0 = np.concatenate([th[pq], vm[pq]])

        def f(x):
            th2 = th.copy()
            vm2 = vm.copy()
            th2[pq] = x[:len(pq)]
            vm2[pq] = x[len(pq):]
            V2 = vm2 * np.exp(1j * th2)
            S2 = V2 * np.conj(Ybus @ V2)
            return np.concatenate([(Pspec - S2.real)[pq], (Qspec - S2.imag)[pq]])

        J = np.zeros((len(x0), len(x0)))
        f0 = f(x0)
        h = 1e-7
        for c in range(len(x0)):
            x1 = x0.copy()
            x1[c] += h
            J[:, c] = (f(x1) - f0) / h
        dx = np.linalg.solve(J, -f0)
        x0 = x0 + dx
        th[pq] = x0[:len(pq)]
        vm[pq] = x0[len(pq):]
        V = vm * np.exp(1j * th)
    else:
        raise RuntimeError("load flow did not converge")
    # branch flows
    flows = {}
    for name, f_, t, z1, z0, kind in net.branches:
        i, j = net.index[f_], net.index[t]
        a = net.taps.get(name, 1.0) if kind == "xfmr" else 1.0
        I = (V[i] / a - V[j]) / z1 / a   # current at the from (primary) terminals
        Sij = V[i] * np.conj(I)
        flows[name] = {"from": f_, "to": t, "mva": abs(Sij) * SBASE, "mw": Sij.real * SBASE,
                       "mvar": Sij.imag * SBASE, "amps": abs(I) * ibase_ka(net.kv[f_]) * 1000.0}
    Ss = V[s] * np.conj((Ybus @ V)[s])
    return {"V": {b: V[net.index[b]] for b in net.nodes}, "flows": flows, "source_mva": Ss * SBASE,
            "iterations": it}
