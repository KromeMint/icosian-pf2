#!/usr/bin/env python3
"""magnetic_current.py -- MAGNETISM EXISTS UNDER MOTION, AND IT SPLITS 3:1.

CO: "isnt charge and magnetism just perpendicular fields" then "dont stall". pf/em_split.py
ended by naming the next measurement -- a CURRENT, hop and tick both advancing -- and then I
stopped to report instead of taking it. This takes it.

=== THE SETUP, WHICH IS FORCED RATHER THAN CHOSEN ===
pf/magnetic_flux.py: the STATIC face loop q_ij.q_jk.q_ki is the IDENTITY on all 1200 faces,
because q_ab = conj(a).b TELESCOPES. B = 0 in the rest frame.
pf/em_split.py: the TIME-SPACE plaquette is never flat, because the tick C(q) = g5.q.g6 is
TWO-SIDED and no generator commutes with g6. E != 0.
⇒ B = 0 with E != 0 is a STATIC CHARGE, so the carrier's vacuum is a REST FRAME and magnetism
  requires MOTION. The moving-frame transport on an edge is the hop SEEN THROUGH ONE TICK:
      T_ab = g5 . (conj(a).b) . g6
and the face loop becomes T_ij . T_jk . T_ki. Writing h = g6.g5,
      T_ij T_jk T_ki = g5 . u1 . h . u2 . h . u3 . g6      with u1 u2 u3 = 1
so it telescopes ONLY IF h IS CENTRAL. The centre of 2I is {+-1} ONLY (R27), and h is not in
it -- MEASURED. THE INTERLEAVED TICK IS WHAT BREAKS THE TELESCOPING.

=== MEASURED ===
    STATIC face loop   : ORDER {1: 1200}                      flat, identity everywhere
    MOVING face loop   : ORDER {10: 300, 4: 900}              identity on 0 of 1200
                         w-limb {(1,-1): 300, (0,0): 900}
    h = g6.g5          : order 5, NOT central
    CONTROL tick -> 1  : collapses to 1200 of 1200 identity
⇒⇒ THE MAGNETIC FIELD OF A CURRENT IS NON-ZERO ON EVERY PLAQUETTE, AND IT TAKES EXACTLY TWO
  VALUES BY ORDER, SPLIT 900 : 300 = 3 : 1.
⚑ w-limb (0,0) means Re = 0, i.e. a 90-degree element: THE ORDER-4 CLIFFORD BELT, which is the
  ZERO-CURRENCY set. 900 of 1200 faces carry zero-currency flux.
⚑ w-limb (1,-1) means w = (1-phi)/2 = -1/(2phi) = -cos 72 deg: THE MINOR CURRENCY, negated.
  300 of 1200.
⇒ AND THE CONTENT DIFFERS FROM BOTH EARLIER SECTORS AGAIN: the static face COMMUTATOR was
  order 10 / w-limb (0,1) = MAJOR, uniformly; the time-space holonomy was {10:6, 6:6} = MAJOR
  and THIRD. The moving face loop is ZERO-CURRENCY and MINOR. Three plaquette objects, three
  different currency contents, all measured by limb tuple and order.

=== AND THE SPATIAL VARIATION IS THE RIGHT WAY ROUND ===
The time-space holonomy is NODE-INDEPENDENT (0 mismatches of 1440 in pf/em_split.py) -- a
uniform object. The moving face loop is NOT: it takes many distinct values across the faces.
A magnetic field must vary over space while a uniform boost does not, so the contrast is the
expected one rather than an embarrassment.

⛔⛔ INTERPRETATION, FLAGGED NOT SMUGGLED. "Magnetic", "current" and "rest frame" are MY words
  by the lattice-gauge analogy. THE CORPUS HAS NO NOUN "FORCE" -- every instance is the verb.
  WHAT IS MEASURED: the static face loop is the identity, the tick-composed face loop is never
  the identity, and its holonomy census is exactly {10:300, 4:900}. Strip my labels and that
  stands.
⛔ NO FIELD STRENGTH, NO MAGNETIC MOMENT, NO PHYSICAL UNITS. No corpus value exists to compare
  against.
⚠ ONE TICK, ONE PAIR: g5 and g6 are the first order-5 and order-6 elements found. Invariance
  under a different (g5, g6) choice is NOT MEASURED, here or in pf/em_split.py.
⚠ DECLARED: exact in Z[phi]. Elements compared by LIMB TUPLE and ORDER, never by a
  reconstructed angle. No mass, no charge value, no SM token, no fitted constant.
⛔ NO RTL, NO DATAPATH, NO SILICON, NO ORBIT.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.gate import Registry                                         # noqa: E402


def faces(NS):
    n = len(NS)
    adj = [[False] * n for _ in range(n)]
    nbr = [[] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and NS[i].adjacent(NS[j]):
                adj[i][j] = True
                nbr[i].append(j)
    out = []
    for i in range(n):
        for j in nbr[i]:
            if j <= i:
                continue
            for k in nbr[j]:
                if k <= j or not adj[i][k]:
                    continue
                out.append((i, j, k))
    return out


def main():
    R = Registry("pf/magnetic_current.py -- B = 0 AT REST, NON-ZERO UNDER MOTION, SPLIT 3:1")
    NS = carrier()
    e = identity(NS)
    g5 = next(n for n in NS if n.order() == 5)
    g6 = next(n for n in NS if n.order() == 6)
    FS = faces(NS)

    def q(a, b):
        return NS[a].conj() * NS[b]

    def T(a, b):
        """the hop SEEN THROUGH ONE TICK -- the moving-frame transport"""
        return g5 * q(a, b) * g6

    # ---- 0. THE TELESCOPING BREAKS BECAUSE h IS NOT CENTRAL -----------------------------
    h = g6 * g5
    centre = [x.q for x in NS if all((x * y).q == (y * x).q for y in NS)]
    R.note("h = g6.g5", "order %d, w-limb %s" % (h.order(), h.q[0]))
    R.note("centre of 2I", "%d elements" % len(centre))
    R.check("the centre of 2I is {+-1} ONLY and h is NOT in it ⇒ the tick-composed loop "
            "CANNOT telescope",
            len(centre) == 2 and h.q not in centre and h.order() == 5,
            fault=(h.q in centre),
            detail="T_ij T_jk T_ki = g5.u1.h.u2.h.u3.g6 with u1u2u3 = 1, so it telescopes "
                   "ONLY IF h is central. |Z(2I)| = %d (R27: Z/2 only), h has order %d. "
                   "⇒ the INTERLEAVED TICK is what breaks the telescoping, and this is an "
                   "algebraic reason rather than a numerical observation. (Control: if h "
                   "were central the whole result would be vacuous.)" % (len(centre), h.order()))

    # ---- 1. STATIC IS FLAT, MOVING IS NEVER FLAT ---------------------------------------
    stat = Counter((q(i, j) * q(j, k) * q(k, i)).order() for (i, j, k) in FS)
    mov_id = sum(1 for (i, j, k) in FS if (T(i, j) * T(j, k) * T(k, i)).q == e.q)
    # ⛔ THE CONTROL THAT MATTERS: set the tick to the identity and the moving loop MUST
    #   collapse back to flat. Otherwise the non-flatness is my formula, not the tick.
    notick = sum(1 for (i, j, k) in FS if (q(i, j) * q(j, k) * q(k, i)).q == e.q)
    R.check("STATIC face loop is the IDENTITY on 1200/1200; MOVING face loop on 0/1200",
            dict(stat) == {1: 1200} and mov_id == 0 and notick == 1200,
            fault=(notick != 1200),
            detail="static ORDER census %s, moving identity count %d of %d. ⇒ B = 0 AT REST "
                   "AND NON-ZERO UNDER MOTION, on EVERY plaquette. (Control: with the tick "
                   "set to the identity the moving loop collapses to %d of 1200 flat, so the "
                   "non-flatness is caused BY THE TICK and not by the formula.)"
                   % (dict(stat), mov_id, len(FS), notick))

    # ---- 2. THE CENSUS: EXACTLY TWO VALUES, SPLIT 3:1 ----------------------------------
    ords = Counter()
    wlimb = Counter()
    for (i, j, k) in FS:
        H = T(i, j) * T(j, k) * T(k, i)
        ords[H.order()] += 1
        wlimb[H.q[0]] += 1
    R.note("MOVING loop ORDER census", dict(ords))
    R.note("MOVING loop w-limb census", dict(wlimb))
    R.check("the moving flux takes EXACTLY TWO values: ORDER {10:300, 4:900}, a 3:1 split",
            dict(ords) == {10: 300, 4: 900} and sum(ords.values()) == 1200,
            fault=(len(ords) == 1),
            detail="900 + 300 = 1200 and 900/300 = 3 exactly. Exact counts on structure, no "
                   "inequalities. (Control: a single value would mean a uniform flux and "
                   "there would be no split to report.)")

    # ---- 3. WHICH CURRENCIES, AND THEY ARE NOT THE ONES THE OTHER SECTORS CARRIED -------
    # w-limb (0,0)  => Re = 0 => a 90 deg element => the ORDER-4 CLIFFORD belt = ZERO CURRENCY
    # w-limb (1,-1) => w = (1-phi)/2 = -1/(2phi) = -cos 72 => the MINOR currency, negated
    zero_curr = wlimb.get((0, 0), 0)
    minor = wlimb.get((1, -1), 0)
    static_w = Counter((lambda u1, u2: u1.conj() * u2.conj() * u1 * u2)(
        NS[i].conj() * NS[j], NS[j].conj() * NS[k]).q[0] for (i, j, k) in FS)
    R.note("STATIC face COMMUTATOR w-limb census (for contrast)", dict(static_w))
    R.check("⚑⚑⚑ the moving flux is ZERO-CURRENCY (order 4, Re=0) x900 and MINOR x300 -- "
            "NEITHER is what the other two sectors carried",
            zero_curr == 900 and minor == 300 and dict(wlimb) == {(0, 0): 900, (1, -1): 300}
            and dict(static_w) == {(0, 1): 1200},
            fault=(wlimb.get((0, 1), 0) > 0),
            detail="moving: (0,0) x900 [Re = 0, the ORDER-4 CLIFFORD belt = the ZERO-CURRENCY "
                   "set] and (1,-1) x300 [w = (1-phi)/2 = -1/(2phi), the MINOR currency "
                   "negated]. For contrast the STATIC face commutator is (0,1) x1200 [MAJOR] "
                   "and the time-space holonomy was {10:6, 6:6} [MAJOR and THIRD]. ⇒ THREE "
                   "PLAQUETTE OBJECTS, THREE DIFFERENT CURRENCY CONTENTS. (Control: the MAJOR "
                   "limb (0,1) must be ABSENT from the moving census, or the sectors would "
                   "not be distinguishable by content.)")

    # ---- 4. AND THE SPATIAL VARIATION IS THE RIGHT WAY ROUND ----------------------------
    distinct = len({(T(i, j) * T(j, k) * T(k, i)).q for (i, j, k) in FS})
    R.note("distinct moving-loop elements over all 1200 faces", distinct)
    R.check("the moving flux VARIES over the faces, while the time-space holonomy did NOT",
            distinct > 1,
            fault=(distinct == 1),
            detail="%d distinct holonomy elements. pf/em_split.py measured the time-space "
                   "holonomy as NODE-INDEPENDENT (0 mismatches of 1440) -- a uniform object. "
                   "A magnetic field must vary over space while a uniform boost need not, so "
                   "the contrast is the expected one. (Control: a single value would make "
                   "this a boost, not a field.)" % distinct)

    # ---- 5. what is interpretation ------------------------------------------------------
    R.note("⛔⛔ 'MAGNETIC', 'CURRENT' AND 'REST FRAME' ARE MY WORDS",
           "the lattice-gauge analogy, not a corpus derivation -- THE CORPUS HAS NO NOUN "
           "'FORCE', every instance is the verb. WHAT IS MEASURED: the static face loop is "
           "the identity on 1200/1200, the tick-composed face loop is the identity on 0/1200, "
           "and its census is exactly {10:300, 4:900}. Strip my labels and that stands.")
    R.note("⛔ NO FIELD STRENGTH, NO MAGNETIC MOMENT, NO PHYSICAL UNITS",
           "no corpus value exists to compare against; what is derived is STRUCTURE and a "
           "COUNT")
    R.note("⚠ ONE TICK, ONE PAIR",
           "g5 and g6 are the first order-5 and order-6 elements found. Invariance of the "
           "census under a different (g5, g6) choice is NOT MEASURED, here or in em_split.")
    R.note("⚠ AND THE 3:1 SPLIT IS NOT EXPLAINED",
           "900 zero-currency and 300 minor is measured, not derived. Which faces land in "
           "which class, and why the ratio is exactly 3, is OPEN.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON, NO ORBIT", "limb tuples and orders only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
