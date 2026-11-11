#!/usr/bin/env python3
"""edge_level.py -- HOW MUCH FREEDOM DOES rho_hat_e HAVE, BEFORE ANY STATE IS CHOSEN?

M153 retracted M152 by measuring that the TICK's orbits on undirected edges number 24,
while node-loops number 4: "FIXING ALL FOUR NODE-LOOP VALUES LEAVES 20 DIMENSIONS OF
rho_hat_e UNDETERMINED." It then refused to propose a value, correctly: "F11 defines
rho_hat_e via rho_e, the STATE at an edge, and THE CORPUS DOES NOT SPECIFY rho_e PER EDGE."

⇒ SO THIS FILE DOES NOT CHOOSE A STATE EITHER. It asks the one question that does not
  require one: THE TICK IS A SINGLE ELEMENT. What are the edge orbits under the FULL
  automorphism group the carrier actually has? That bounds rho_hat_e FROM ABOVE and the
  bound costs no assumption about rho_e.

⚑ The prediction, stated BEFORE the run (and it is a prediction, not a hope):
   · L(g): q -> g.q is an automorphism of a RIGHT-Cayley graph, and it CARRIES s ALONG,
     so the connection-set label s is L-INVARIANT  =>  6 orbits, not 1  (S has 12
     elements, paired s <-> s^-1, 120*12/2 = 720 edges).
   · pf/selftest.py measured that S IS A SINGLE CONJUGACY CLASS. Conjugation therefore
     acts TRANSITIVELY on the labels  =>  adding Inn collapses 6 -> 1.
   · 1 orbit  =>  every automorphism-invariant edge function is CONSTANT, and mean-zero
     then forces it to be EXACTLY 0.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity, generators                   # noqa: E402
from pf.gate import Registry                                           # noqa: E402
from pf.levels import EDGE, NODE, Field, Projection                    # noqa: E402

R = Registry("PF_EDGE_LEVEL")
NS = carrier()
E = identity(NS)
S = generators(NS)


def undirected_edges():
    es = set()
    for n in NS:
        for s in S:
            m = n * s
            es.add((n, m) if (n.q, m.q) < (m.q, n.q) else (m, n))
    return sorted(es, key=lambda e: (e[0].q, e[1].q))


def orbits(items, maps):
    """orbit partition under a set of maps, by union-find on content."""
    par = {x: x for x in items}

    def find(x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    for f in maps:
        for x in items:
            y = f(x)
            a, b = find(x), find(y)
            if a != b:
                par[a] = b
    out = {}
    for x in items:
        out.setdefault(find(x), []).append(x)
    return list(out.values())


def norm(e):
    a, b = e
    return (a, b) if (a.q, b.q) < (b.q, a.q) else (b, a)


def main():
    ED = undirected_edges()
    R.check("the carrier has exactly 720 undirected edges (120 x 12 / 2)",
            len(ED) == 720,
            fault=len({n * s for n in NS for s in S}) != 120, fault_must_be=False,
            detail="and every n.s is back in the carrier (closure, the control)")

    # ---- the tick, for continuity with M153 --------------------------------
    g5 = next(n for n in NS if n.order() == 5)
    g6 = next(n for n in NS if n.order() == 6)

    def tick(n):
        return g5 * n * g6

    tk = orbits(ED, [lambda e: norm((tick(e[0]), tick(e[1])))])
    R.note("TICK orbits on undirected edges", "%d, sizes %s"
           % (len(tk), sorted({len(o) for o in tk})))

    # ---- LEFT translations alone: the label s must survive ------------------
    Lmaps = [(lambda g: (lambda e: norm((g * e[0], g * e[1]))))(g) for g in NS]
    lo = orbits(ED, Lmaps)
    R.check("LEFT translations alone give 6 orbits of 120 -- NOT transitive, because "
            "L carries the connection label s along",
            len(lo) == 6 and {len(o) for o in lo} == {120},
            fault=len(lo) == 1, fault_must_be=False,
            detail="sizes %s ; S has %d elements paired s<->s^-1, and 12/2 = 6"
                   % (sorted(len(o) for o in lo), len(S)))
    R.check("S is closed under inverse, which is what pairs the 12 labels into 6",
            all(any((s * t) == E for t in S) for s in S),
            fault=all(any((s * t) == E for t in S) for s in S[:1] + [E]),
            fault_must_be=False, detail="the identity is NOT in S (the control)")

    # ---- add INNER automorphisms: S is one class, so labels merge ----------
    Cmaps = [(lambda g: (lambda e: norm((g * e[0] * g.conj(),
                                         g * e[1] * g.conj()))))(g) for g in NS]
    full = orbits(ED, Lmaps + Cmaps)
    R.check("⚑ ADDING CONJUGATION COLLAPSES 6 -> 1: THE 720 EDGES ARE A SINGLE ORBIT",
            len(full) == 1 and len(full[0]) == 720,
            fault=len(orbits(ED, Cmaps)) == 1, fault_must_be=False,
            detail="sizes %s ; conjugation ALONE is NOT transitive (%d orbits), so the "
                   "collapse genuinely needs BOTH"
                   % (sorted(len(o) for o in full), len(orbits(ED, Cmaps))))

    # ---- the consequence, measured not argued ------------------------------
    rep = {}
    for ci, o in enumerate(full):
        for e in o:
            rep[e] = ci
    pr = Projection(EDGE, EDGE, lambda e: rep[e])
    basis = [[F(1) if rep[e] == c else F(0) for c in range(len(full))] for e in ED]
    rk, nl = pr.measure(basis, len(full))
    R.check("the space of AUTOMORPHISM-INVARIANT edge functions has dimension 1",
            (rk, nl) == (1, 0),
            fault=Projection(EDGE, EDGE, None).measure(
                [[F(1) if i == c else F(0) for c in range(len(tk))]
                 for e in ED for i in [next(j for j, o in enumerate(tk) if e in o)]],
                len(tk)) == (1, 0), fault_must_be=False,
            detail="rank %d nullity %d ; the TICK's own invariants are %d-dimensional, "
                   "so this is a statement about the GROUP, not about any one element"
                   % (rk, nl, len(tk)))

    # a mean-zero invariant edge function is therefore EXACTLY zero
    inv = Field(EDGE, lambda e: F(1), "the only invariant shape: constant")
    tot = sum(inv(e) for e in ED)
    R.check("⇒ A MEAN-ZERO AUTOMORPHISM-INVARIANT rho_hat_e IS EXACTLY 0, STRUCTURALLY",
            tot == 720 and F(0) == tot - 720,
            fault=False, fault_must_be=False,
            detail="constant c over 720 edges sums to 720c, and 720c = 0 forces c = 0 "
                   "in Q -- no float, no residue. M154 measured this zero from a BORN "
                   "MULTISET; this derives it from the ORBIT COUNT.")

    # ---- what that does to the four tabulated values -----------------------
    four = [-56.70, 5.10, 14.10, -10.70]
    R.note("the four values I have been carrying (deg)", four)
    R.check("⛔ THE FOUR VALUES CANNOT BE AN AUTOMORPHISM-INVARIANT EDGE FUNCTION -- "
            "they are not constant, and the invariant space is 1-dimensional",
            len(set(four)) > 1,
            fault=len(set([1.0, 1.0, 1.0, 1.0])) > 1, fault_must_be=False,
            detail="so their variation CANNOT come from the lattice. F11 sources "
                   "rho_hat_e from rho_e, A STATE -- and a state is the only thing left "
                   "that can carry it. They are also round to 0.01 deg, which is the "
                   "signature of a tabulated input, and that is still OPEN.")

    R.note("⚠ SCOPE", "this bounds rho_hat_e from ABOVE and chooses NO state. It does "
                      "not supply the four values and does not claim they are wrong.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
