#!/usr/bin/env python3
# =====================================================================================
# rho_hat_freedom.py -- HOW MUCH FREEDOM DOES rho_hat HAVE *AFTER* A STATE IS CHOSEN?
#
# HAILO_PHYSICS_FIRST_ORDERING_READIN_2026-11-11 item 2, the handoff's own words:
#   "For defect-bearing F11 rho_e, give actual input/state dependence; M154 fixes only
#    vacuum."
#
# pf/edge_level.py answers the BEFORE question -- ZERO freedom, because the 720 edges are
# a single orbit under L x Inn so the invariant space is 1-D and mean-zero kills it.
# THIS FILE ANSWERS THE AFTER QUESTION:
#
#     stabiliser-invariant edge functions             18   {12:5, 30:4, 60:9} = 720
#     + mean-zero                                     17
#     + F15 kernel-freeness through the node bridge   16
#
# ⇒ rho_e's state-dependence is a 16-PARAMETER SPACE WITH A DERIVED BASIS, not an
#   unbounded free function on 720 edges. host/arbiter_loops.py's 2-dimensional legal
#   space is the SAME object after the much coarser four-loop projection; 16 vs 2 is what
#   that projection discards.
#
# ⚑⚑ AND THE SYMMETRY RESTRICTION IS EARNED, NOT ASSUMED. C7's own sag profile for a
#   point defect, x = (I-P+Pi)^-1 (e_d - u), is CONSTANT ON EVERY STABILISER ORBIT to
#   3e-16 -- nine values, one per conjugacy class -- while a random asymmetric source
#   spreads by ~6.9. The operator already makes the move I was going to assume.
#
# ⛔ NO VON NEUMANN. A 16-dim basis indexed by ORBIT NUMBER would be exactly a name
#   standing for a place (CO 110800Z, carried in pf/carrier.py). So this file GATES that
#   the orbits are content-addressable from the edge's own data -- and they are, from the
#   unordered pair of endpoint trace limb pairs alone. ⚠ The connection trace turned out
#   REDUNDANT: the control I built to show it was needed DID NOT FIRE, and that is
#   reported as a finding rather than a pass.
# ⚠ THE ORBIT STRUCTURE AND THE ADDRESS ARE EXACT INTEGER WORK. The kernel and sag checks
#   use numpy and are FLOAT -- which is why this file is in host/ and not pf/, where the
#   no-float-in-a-gate declaration must keep holding.
# ⛔ NO MASS, NO ENERGY, NO MASS-ENERGY EQUIVALENCE. No SM token. NO RTL, NO SILICON.
# ⛔ NO CLAIM THAT THIS DETERMINES rho_hat. It bounds the space and names a basis; the 16
#   coefficients are not computed and I WILL NOT FIT THEM.
# ⛔ NOT DISCHARGED FOR A GENERAL SOURCE -- the asymmetric-source control is exactly what
#   breaks the symmetry restriction.
# ⛔ THE EDGE->NODE BRIDGE IS MY CHOICE. F15's kernel statement is about NODE functions;
#   carrying it to edges via (S w)(v) = SUM over v's 12 incident edges is the corpus's own
#   bridge (M133) but applying it here is my decision, and another bridge could differ.
# =====================================================================================
import collections
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "plate"))
from pf.carrier import carrier                                        # noqa: E402
import zphi                                                           # noqa: E402

OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-56s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


def mul(a, b): return tuple(map(tuple, zphi.qmul(a, b)))
def inv(a):    return tuple(map(tuple, zphi.qconj(a)))


class DSU:
    def __init__(s, n): s.p = list(range(n))
    def find(s, x):
        while s.p[x] != x:
            s.p[x] = s.p[s.p[x]]
            x = s.p[x]
        return x
    def union(s, a, b):
        ra, rb = s.find(a), s.find(b)
        if ra != rb:
            s.p[ra] = rb


def main():
    nodes = carrier()
    N = len(nodes)
    byq = {tuple(n.q): i for i, n in enumerate(nodes)}
    adj = [[j for j in range(N) if nodes[i] is not nodes[j] and nodes[i].adjacent(nodes[j])]
           for i in range(N)]
    edges = sorted({(min(i, j), max(i, j)) for i in range(N) for j in adj[i]})
    E = len(edges)
    eidx = {e: k for k, e in enumerate(edges)}

    OUT.append("=== THE CARRIER AND ITS EDGES ======================================")
    ck("valence is 12 on every node and there are 720 undirected edges",
       set(len(a) for a in adj) == {12} and E == 720,
       "edges = %d" % E)

    # ---- the defect's stabiliser is CONJUGATION (all 120 fix the identity node)
    d = next(i for i, n in enumerate(nodes) if n.order() == 1)
    perms = []
    for g in nodes:
        gi = inv(g.q)
        perms.append([byq[mul(mul(g.q, nodes[i].q), gi)] for i in range(N)])
    ck("every conjugation fixes the defect node (the centre is central)",
       all(p[d] == d for p in perms), "120 of 120")

    # ---- EXACT: edge orbits under the stabiliser
    dsu = DSU(E)
    for p in perms:
        for k, (u, v) in enumerate(edges):
            a, b = p[u], p[v]
            dsu.union(k, eidx[(min(a, b), max(a, b))])
    orb = collections.defaultdict(list)
    for k in range(E):
        orb[dsu.find(k)].append(k)
    census = dict(sorted(collections.Counter(len(v) for v in orb.values()).items()))

    OUT.append("")
    OUT.append("=== rho_hat's FREEDOM, GIVEN A POINT DEFECT =========================")
    ck("stabiliser-invariant edge dimension === 18",
       len(orb) == 18, "orbits = %d" % len(orb))
    ck("orbit size census === {12: 5, 30: 4, 60: 9}, summing to 720",
       census == {12: 5, 30: 4, 60: 9} and sum(len(v) for v in orb.values()) == E,
       "census %s" % census)

    # ---- CONTROL 1: the FULL group must give ONE orbit (reproduces pf/edge_level.py)
    dsu2 = DSU(E)
    for g in nodes:
        p = [byq[mul(g.q, nodes[i].q)] for i in range(N)]
        for k, (u, v) in enumerate(edges):
            a, b = p[u], p[v]
            dsu2.union(k, eidx[(min(a, b), max(a, b))])
    for p in perms:
        for k, (u, v) in enumerate(edges):
            a, b = p[u], p[v]
            dsu2.union(k, eidx[(min(a, b), max(a, b))])
    full = len({dsu2.find(k) for k in range(E)})
    ck("⛔ CONTROL: the FULL group collapses the 720 edges to ONE orbit",
       full == 1,
       "orbits = %d -- independently reproduces pf/edge_level.py; if this failed, "
       "the union-find above would be wrong" % full)

    # ---- the reductions (FLOAT, labelled)
    reps = sorted(orb)
    Bas = np.zeros((E, len(reps)))
    for k in range(E):
        Bas[k, reps.index(dsu.find(k))] = 1.0
    A = np.zeros((N, N))
    for i in range(N):
        for j in adj[i]:
            A[i, j] = 1.0
    ev, V = np.linalg.eigh(A / 12.0)
    K = V[:, np.abs(ev) < 1e-9]
    S = np.zeros((N, E))
    for k, (u, v) in enumerate(edges):
        S[u, k] = 1.0
        S[v, k] = 1.0
    ck("F15 kernel nullity === 25 = 5^2 (FLOAT, tol 1e-9)",
       K.shape[1] == 25, "nullity = %d" % K.shape[1])
    r_mean = np.linalg.matrix_rank(np.ones((1, E)) @ Bas, tol=1e-9)
    r_kern = np.linalg.matrix_rank(K.T @ S @ Bas, tol=1e-9)
    r_all = np.linalg.matrix_rank(np.vstack([np.ones((1, E)) @ Bas, K.T @ S @ Bas]), tol=1e-9)
    OUT.append("   18 stabiliser-invariant  -  mean-zero(rank %d)  -  kernel(rank %d)"
               % (r_mean, r_kern))
    ck("⚑ SURVIVING FREE PARAMETERS === 16",
       len(reps) - r_all == 16,
       "18 -> %d -> %d ; and the 25-dim kernel imposes only RANK %d here, which is the "
       "surprising part and is not hidden inside the total"
       % (len(reps) - r_mean, len(reps) - r_all, r_kern))

    # ---- CONTROL 2: the kernel constraint must bite, and not be automatic on the basis
    rng = np.random.default_rng(11)
    bad = 0
    for _ in range(200):
        w = rng.normal(size=E)
        w -= w.mean()
        if np.linalg.norm(K.T @ S @ w) > 1e-9:
            bad += 1
    ck("⛔ CONTROL: random mean-zero edge functions have NONZERO kernel weight",
       bad == 200, "%d / 200" % bad)
    ck("⛔ CONTROL: kernel weight does NOT vanish identically on the 18 indicators",
       np.linalg.norm(K.T @ S @ Bas) > 1e-9,
       "without this, the 17 -> 16 step would be decoration, not a constraint")

    # ---- CONTROL 3: the symmetry restriction is EARNED
    OUT.append("")
    OUT.append("=== ⚑⚑ THE SYMMETRY RESTRICTION IS THE OPERATOR'S, NOT MINE =========")
    Pi = np.ones((N, N)) / N
    src = np.zeros(N)
    src[d] = 1.0
    src -= 1.0 / N
    x = np.linalg.solve(np.eye(N) - A / 12.0 + Pi, src)
    nd = DSU(N)
    for p in perms:
        for i in range(N):
            nd.union(i, p[i])
    norb = collections.defaultdict(list)
    for i in range(N):
        norb[nd.find(i)].append(i)
    spread = max(np.ptp(x[v]) for v in norb.values())
    OUT.append("   sag profile: defect %+.6f  min %+.6f  sum %.1e"
               % (x[d], x.min(), x.sum()))
    ck("node orbits under the stabiliser === 9, the conjugacy classes",
       len(norb) == 9 and sorted(len(v) for v in norb.values())
       == [1, 1, 12, 12, 12, 12, 20, 20, 30],
       "sizes %s" % sorted(len(v) for v in norb.values()))
    ck("⚑ the sag profile is CONSTANT on every stabiliser orbit",
       spread < 1e-9, "max within-orbit spread %.2e, nine distinct values" % spread)
    s2 = rng.normal(size=N)
    s2 -= s2.mean()
    y = np.linalg.solve(np.eye(N) - A / 12.0 + Pi, s2)
    sp2 = max(np.ptp(y[v]) for v in norb.values())
    ck("⛔ CONTROL: a random ASYMMETRIC source is NOT orbit-constant",
       sp2 > 1e-6,
       "spread %.3f -- so invariance is a property of the SOURCE's symmetry, not the "
       "operator smoothing everything. THIS is what earns the restriction." % sp2)

    # ---- CONTROL 4: the basis must be content-addressable, not an index
    OUT.append("")
    OUT.append("=== ⛔ NO VON NEUMANN: IS THE BASIS AN INDEX OR AN ADDRESS? =========")
    def wl(i): return tuple(nodes[i].q[0])
    keys = collections.defaultdict(set)
    for k, (u, v) in enumerate(edges):
        keys[tuple(sorted([wl(u), wl(v)]))].add(dsu.find(k))
    span = [k for k, v in keys.items() if len(v) > 1]
    ck("⚑ the endpoint TRACE LIMB PAIRS alone address all 18 orbits, bijectively",
       len(keys) == 18 and not span,
       "%d keys, %d spanning more than one orbit -- an edge names its own orbit from "
       "10 bits already riding with its endpoints (a in [-2,2], b in [-1,1])"
       % (len(keys), len(span)))
    trip = collections.defaultdict(set)
    for k, (u, v) in enumerate(edges):
        s = tuple(map(tuple, zphi.qmul(nodes[u].q, inv(nodes[v].q))))[0]
        trip[(tuple(sorted([wl(u), wl(v)])), tuple(s))].add(dsu.find(k))
    OUT.append("   ⚠ NON-FIRING CONTROL, INVESTIGATED: I proposed the TRIPLE (trace u,")
    OUT.append("     trace v, trace u.vbar) and expected the weaker endpoint-only key to")
    OUT.append("     COLLIDE. It did not (0 of 18). ⇒ THE CONNECTION TRACE IS REDUNDANT")
    OUT.append("     and the address is cheaper than I claimed. The triple gives %d keys."
               % len(trip))
    OUT.append("     A control that fails to fire must be INVESTIGATED -- sometimes it is")
    OUT.append("     telling you the thing you were about to pay for is free.")

    OUT.append("")
    OUT.append("=== WHAT IS AND IS NOT CLOSED =======================================")
    OUT.append("  CLOSED: rho_e's state-dependence for a POINT DEFECT is a 16-parameter")
    OUT.append("    space with a content-addressed basis. 720 -> 18 -> 17 -> 16.")
    OUT.append("  ⛔ NOT CLOSED: the 16 coefficients themselves. I will not fit them.")
    OUT.append("  ⛔ NOT CLOSED FOR A GENERAL SOURCE -- control 3 is what breaks it.")
    OUT.append("  ⚠ AND THE EDGE->NODE BRIDGE IS MY CHOICE; another could change rank.")

    bad_g = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad_g), len(GATES)))
    for l in bad_g:
        OUT.append("    FAIL: %s" % l)
    print("\n".join(OUT))
    print("RHO_HAT_FREEDOM_" + ("VERIFIED" if not bad_g else "FAIL"))
    return 1 if bad_g else 0


if __name__ == "__main__":
    sys.exit(main())
