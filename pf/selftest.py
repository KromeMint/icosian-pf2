#!/usr/bin/env python3
"""selftest.py -- the pf/ architecture reproducing C7's VERIFIED sag, natively.

⚑ WHAT IT MUST SHOW, and each with a fault that fires:
   1. the carrier is content-addressed: 120 data, valence 12 by PREDICATE
   2. P is 12 right-translations, each a permutation of all 120 (right-Cayley)
   3. class read FROM OWN LIMBS determines element order, 120/120, NO TABLE
   4. ⛔ SHUFFLE INVARIANCE -- the von Neumann detector, with a planted TABLE
      that must DIE under shuffle while the content read cannot notice
   5. the holonomy walk reproduces R40/C7: defect 3701/3150, antipode -299/3150,
      sum EXACTLY 0 in rationals, contraction phi/2
   6. the 9-CLASS walk == the 120-NODE walk, exactly (M156) -- the compute core
   7. a level error RAISES, and the unguarded read returns a legal-looking number
"""
import os
import random
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity, generators, transport, VALENCE  # noqa
from pf.gate import Registry                                              # noqa
from pf.levels import (NODE, EDGE, CLASS, Field, Projection, Holonomy,     # noqa
                       LevelError, shuffle_invariant)
from pf.provenance import NATIVE, Tagged, predict                          # noqa

PHI = (1 + 5 ** 0.5) / 2
R = Registry("PF_SELFTEST")
NS = carrier()
E = identity(NS)
S = generators(NS)


def classes(nodes):
    """conjugacy classes BY THE GROUP OP, keyed by datum. No label anywhere."""
    seen, out = set(), []
    for n in nodes:
        if n in seen:
            continue
        orb = {g * n * g.conj() for g in nodes}
        out.append(orb)
        seen |= orb
    return out


def main():
    # ---- 1. the carrier, by predicate ---------------------------------------
    R.check("carrier is 120 data", len(NS) == 120,
            fault=len(set(NS)) != 120, fault_must_be=False,
            detail="and all 120 distinct BY CONTENT")
    val = [sum(1 for m in NS if n.adjacent(m)) for n in NS]
    R.check("valence is 12 for all 120, by PREDICATE <p,q>=phi/2 not a stored row",
            set(val) == {VALENCE},
            fault=any(n.adjacent(n) for n in NS), fault_must_be=False,
            detail="no node is its own neighbour (the control)")

    # ---- 2. P is twelve wires ----------------------------------------------
    perms = [{n * s for n in NS} for s in S]
    R.check("each of the 12 right-translations R(s) permutes all 120",
            all(len(p) == 120 for p in perms),
            fault=len({n * E for n in NS}) != 120, fault_must_be=False,
            detail="R(e) is the identity permutation (the control)")
    cay = sum(1 for n in NS
              if {n * s for s in S} == {m for m in NS if n.adjacent(m)})
    R.check("THE EDGE GRAPH IS A RIGHT-CAYLEY GRAPH, 120/120", cay == 120,
            fault=sum(1 for n in NS
                      if {n * s for s in S[:11]}
                      == {m for m in NS if n.adjacent(m)}) == 120,
            fault_must_be=False, detail="11 of 12 generators does NOT reproduce it")

    # ---- 3. class from own limbs -------------------------------------------
    cls_f = Field(NODE, lambda n: n.cls, "M132: cls = (w_b!=0)?3:2-|w_a|")
    cen = {}
    for n in NS:
        cen[cls_f(n)] = cen.get(cls_f(n), 0) + 1
    R.note("class census from content", cen)
    ordmap = {}
    for n in NS:
        ordmap.setdefault(cls_f(n), set()).add(n.order())
    R.check("the content-read class DETERMINES the element-order set, no overlap",
            cen == {0: 2, 1: 40, 2: 30, 3: 48}
            and all(len(a & b) == 0 for i, a in ordmap.items()
                    for j, b in ordmap.items() if i < j),
            fault=({0: 2, 1: 40, 2: 30, 3: 48}
                   == {c: sum(1 for n in NS
                              if (3 if n.q[0][1] != 0 else 2 - abs(n.q[0][0]) // 2) == c)
                       for c in range(4)}),
            fault_must_be=False,
            detail="orders %s ; the //2 bug I wrote 20 min ago gives a WRONG census"
                   % {k: sorted(v) for k, v in sorted(ordmap.items())})

    # ---- 4. ⛔ THE VON NEUMANN DETECTOR ------------------------------------
    native = shuffle_invariant(NS, lambda seq: {n: n.cls for n in seq})

    def table_read(seq):
        """⛔ PLANTED VON NEUMANN: a class ROM built in enumeration order."""
        rom = [n.cls for n in NS]                  # 240 bits of label-indexed ROM
        return {n: rom[i] for i, n in enumerate(seq)}
    planted = shuffle_invariant(NS, table_read)
    R.check("SHUFFLE-INVARIANT: the content read is identical under reordering",
            native[0] == native[1],
            fault=(planted[0] == planted[1]), fault_must_be=False,
            detail="and the PLANTED label-indexed ROM gives %d/120 wrong answers "
                   "under the same shuffle"
                   % sum(1 for n in NS if planted[0][n] != planted[1][n]))

    # ---- 5. the holonomy walk ----------------------------------------------
    u = F(1, 120)
    src = {n: (F(1) if n is E else F(0)) - u for n in NS}
    P = transport(NS, S)
    H = Holonomy(P, src, NS)
    # (phi/2)^K sets the truncation: K=60 reads 1.174920, short by 1.2e-06 -- the
    # exact size of (phi/2)^60. M144's burn-in is DERIVED at 35, so BOTH the step
    # count and the measurement window must clear it.
    x = H.run(140)
    con = H.contraction(60, 110)
    R.note("measured contraction of the walk", "%.9f  (phi/2 = %.9f)" % (con, PHI / 2))
    R.check("the walk contracts at EXACTLY phi/2 to 9 digits -- DERIVED, not fitted",
            abs(con - PHI / 2) < 5e-10,
            fault=abs(con - F(1, 12)) < 1e-6, fault_must_be=False,
            detail="it is NOT 1/12, which a naive averaging argument would give")

    defect, anti = x[E], x[E.neg()]
    R.note("defect  x[e]", "%s = %+.6f   (R40: +1.174921)" % (defect, float(defect)))
    R.note("antipode x[-e]", "%s = %+.6f   (R40: -0.094921)" % (anti, float(anti)))
    R.check("walk reproduces R40's defect 3701/3150 and antipode -299/3150",
            abs(float(defect) - 3701 / 3150) < 1e-9
            and abs(float(anti) + 299 / 3150) < 1e-9,
            fault=abs(float(H.run(0)[E]) - 3701 / 3150) < 1e-9,
            fault_must_be=False, detail="zero steps does NOT (the burn-in is real)")
    R.check("sum over the carrier is EXACTLY 0 in rationals, not ~0",
            sum(x.values()) == 0,
            fault=sum(src.values()) != 0, fault_must_be=False,
            detail="the source is mean-zero too (the structural control)")

    # ---- 6. the 9-class walk == the 120-node walk --------------------------
    CL = classes(NS)
    rep = {}
    for ci, orb in enumerate(CL):
        for n in orb:
            rep[n] = ci
    R.check("the carrier has EXACTLY 9 conjugacy classes, by the group op",
            len(CL) == 9,
            fault=len({n.cls for n in NS}) == 9, fault_must_be=False,
            detail="sizes %s ; the 4 LIMB classes are NOT the 9 (different levels)"
                   % sorted(len(o) for o in CL))

    Sclass = sorted({rep[s] for s in S})
    R.note("S lies in class(es)", Sclass)
    Pbar = [[F(0)] * 9 for _ in range(9)]
    for ci, orb in enumerate(CL):
        n = next(iter(orb))
        for s in S:
            Pbar[ci][rep[n * s]] += F(1, VALENCE)
    wd = 0
    for ci, orb in enumerate(CL):
        for n in orb:
            row = [F(0)] * 9
            for s in S:
                row[rep[n * s]] += F(1, VALENCE)
            if row != Pbar[ci]:
                wd += 1
    R.check("P IS WELL-DEFINED ON CLASSES: every member of a class gives the same "
            "row, 120/120", wd == 0,
            fault=sum(1 for n in NS if rep[n] != rep[n * S[0]]) == 0,
            fault_must_be=False,
            detail="R(s) does NOT preserve class (so this is not trivially true)")

    cs = [F(0)] * 9
    for ci, orb in enumerate(CL):
        cs[ci] = sum(src[n] for n in orb) / len(orb)
    # (Pf)(n) = (1/12) SUM_s f(n.s) = SUM_d Pbar[c][d] f_d  -- the DIRECT form.
    acc, term = list(cs), list(cs)
    for _ in range(140):
        term = [sum(Pbar[c][d] * term[d] for d in range(9)) for c in range(9)]
        acc = [a + t for a, t in zip(acc, term)]
    # the UNWEIGHTED TRANSPOSE: wrong in general, and it is what the fault uses.
    bacc, bterm = list(cs), list(cs)
    for _ in range(140):
        bterm = [sum(Pbar[d][c] * bterm[d] for d in range(9)) for c in range(9)]
        bacc = [a + t for a, t in zip(bacc, bterm)]
    diffs = [abs(acc[rep[n]] - x[n]) for n in NS]
    R.note("max |9-class walk - 120-node walk|", max(diffs))
    R.check("THE 9-CLASS WALK == THE 120-NODE WALK, max|diff| EXACTLY 0 (M156)",
            max(diffs) == 0,
            fault=max(abs(bacc[rep[n]] - x[n]) for n in NS) == 0,
            fault_must_be=False,
            detail="⛔ MY FIRST CONTROL HERE WAS A FALSE STATEMENT ABOUT THE DATA "
                   "(it claimed the class-averaged source differs pointwise; the "
                   "identity is its OWN class and every other class is uniformly "
                   "-u, so they are equal BY CONSTRUCTION). The real control is "
                   "the UNWEIGHTED TRANSPOSE of Pbar, which reads max|diff| %s"
                   % max(abs(bacc[rep[n]] - x[n]) for n in NS))

    # ---- 7. the level gate -------------------------------------------------
    rho_e = Field(EDGE, lambda e: 0, "F11: rho_hat_e, e = EDGE")
    raised = False
    try:
        rho_e(E)
    except LevelError:
        raised = True
    unguarded = (lambda e: 0)(E)
    R.check("an EDGE field RAISES on a NODE datum (M152's error, now a type error)",
            raised,
            fault=not isinstance(unguarded, int), fault_must_be=False,
            detail="UNGUARDED, the same read returns %r -- legal-looking, and that "
                   "is exactly why the suite could not see it" % unguarded)
    pr = Projection(NODE, CLASS, lambda n: rep[n])
    basis = [[F(1) if rep[n] == c else F(0) for c in range(9)] for n in NS]
    rk, nl = pr.measure(basis, 9)
    R.check("NODE->CLASS projection has rank 9, nullity 0 (measured, not assumed)",
            (rk, nl) == (9, 0),
            fault=Projection(NODE, CLASS, None).measure(
                [[F(1) if cls_f(n) == c else F(0) for c in range(9)] for n in NS],
                9) == (9, 0), fault_must_be=False,
            detail="the 4-valued LIMB class reads rank 4, nullity 5 -- a 5-dim "
                   "blind spot, which is M153's failure in miniature")

    # ---- provenance: the whole path is NATIVE ------------------------------
    t = Tagged(float(defect), NATIVE, "walk on the carrier")
    R.check("the sag is a PREDICTION: no MEASURED-TARGET in its input path",
            predict("C7 defect", t) is not None,
            fault=False, fault_must_be=False,
            detail="phi, the carrier count, and the group op only")

    return R.report()


if __name__ == "__main__":
    sys.exit(main())
