#!/usr/bin/env python3
"""magnetic_current.py -- MAGNETISM EXISTS UNDER MOTION. (AND MY "3:1 SPLIT" IS RETRACTED.)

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
    MOVING face loop   : identity on 0 of 1200, ORDER SET {4, 10}, LIMB SET {(0,0),(1,-1)}
                         (the COUNTS are orientation-dependent -- see the retraction below)
    h = g6.g5          : order 5, NOT central
    CONTROL tick -> 1  : collapses to 1200 of 1200 identity
⇒⇒ THE MAGNETIC FIELD OF A CURRENT IS NON-ZERO ON EVERY PLAQUETTE. That survives any
  orientation choice, because reversal maps a holonomy to its inverse and the inverse of a
  non-identity is a non-identity.
⛔⛔⛔ BUT THE "900 : 300 = 3 : 1 SPLIT" IS RETRACTED. It was an artifact of MY face
  orientation (index order i<j<k). Random orientations give order-10 counts 303, 272, 275,
  ... -- THE CENSUS MOVES. Reversing ALL faces reproduces 300/900 only because ORDER IS
  INVERSION-INVARIANT, so that check could never have caught it. WHAT SURVIVES IS THE ORDER
  SET {4, 10} AND THE LIMB SET, NOT THE COUNTS.
⚑ w-limb (0,0) means Re = 0, a 90-degree element: THE ORDER-4 CLIFFORD BELT, the ZERO-CURRENCY
  set. ⚑ w-limb (1,-1) means w = (1-phi)/2 = -1/(2phi) = -cos 72 deg: THE MINOR CURRENCY.
  The SET of limbs is orientation-free (these values are closed under inversion); the COUNTS
  are not.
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
  WHAT IS MEASURED: the static face loop is the identity on 1200/1200, the tick-composed face
  loop is the identity on 0/1200, and its ORDER SET is {4,10} with LIMB SET {(0,0),(1,-1)}.
  Strip my labels and that stands. The COUNTS do not.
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
    R = Registry("pf/magnetic_current.py -- B = 0 AT REST, NON-ZERO UNDER MOTION; 3:1 RETRACTED")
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

    # ---- 2. ⛔⛔⛔ RETRACTED: THE 3:1 SPLIT WAS AN ORIENTATION ARTIFACT ----------------
    # I committed "the flux splits 900:300 = 3:1" as a structural result. IT IS NOT. The
    # face orientation was mine -- index order i<j<k -- and the census MOVES when the
    # orientation is chosen differently:
    #     index order i<j<k      : {10: 300, 4: 900}
    #     RANDOM orientation s=1 : {10: 303, 4: 897}
    #     RANDOM orientation s=2 : {10: 272, 4: 928}
    #     RANDOM orientation s=3 : {10: 275, 4: 925}
    # Reversing ALL faces reproduces 300/900 only because ORDER is inversion-invariant, so
    # that check could never have caught it. A MIXED orientation is the control that can.
    # ⇒ WHAT SURVIVES IS THE ORDER SET {4, 10} AND THE NON-IDENTITY, NOT THE COUNTS.
    # ⇒ The "1:3 in every node-class bucket" reading inherits the same defect. RETRACTED.
    ords = Counter()
    wlimb = Counter()
    for (i, j, k) in FS:
        H = T(i, j) * T(j, k) * T(k, i)
        ords[H.order()] += 1
        wlimb[H.q[0]] += 1
    import random as _rnd
    spreads = []
    for seed in (1, 2, 3, 4, 5):
        _rnd.seed(seed)
        c = Counter()
        for (i, j, k) in FS:
            f = (i, k, j) if _rnd.random() < 0.5 else (i, j, k)
            c[(T(f[0], f[1]) * T(f[1], f[2]) * T(f[2], f[0])).order()] += 1
        spreads.append(c.get(10, 0))
    R.note("MOVING loop ORDER census, MY index orientation", dict(ords))
    R.note("order-10 count under 5 RANDOM orientations", spreads)
    R.check("⛔ RETRACTED: the COUNTS are orientation-dependent -- only the ORDER SET {4,10} "
            "and the NON-IDENTITY survive",
            len(set(spreads)) > 1 and set(ords) == {4, 10},
            fault=(len(set(spreads)) == 1),
            detail="my index orientation gives %s, but random orientations give order-10 "
                   "counts %s -- THE CENSUS MOVES. So '900:300 = 3:1' is A CONVENTION "
                   "ARTIFACT AND IS RETRACTED, as is the '1:3 in every node-class bucket' "
                   "reading built on it. Reversing ALL faces reproduces 300/900 only because "
                   "ORDER IS INVERSION-INVARIANT, so that check could never have caught it; "
                   "a MIXED orientation is the control that can, and I did not run it before "
                   "committing. (Control: if the counts were orientation-INDEPENDENT this "
                   "gate must fail, because then the split would be real.)"
                   % (dict(ords), spreads))

    # ---- 3. WHICH CURRENCIES, AND THEY ARE NOT THE ONES THE OTHER SECTORS CARRIED -------
    # w-limb (0,0)  => Re = 0 => a 90 deg element => the ORDER-4 CLIFFORD belt = ZERO CURRENCY
    # w-limb (1,-1) => w = (1-phi)/2 = -1/(2phi) = -cos 72 => the MINOR currency, negated
    zero_curr = wlimb.get((0, 0), 0)
    minor = wlimb.get((1, -1), 0)
    static_w = Counter((lambda u1, u2: u1.conj() * u2.conj() * u1 * u2)(
        NS[i].conj() * NS[j], NS[j].conj() * NS[k]).q[0] for (i, j, k) in FS)
    R.note("STATIC face COMMUTATOR w-limb census (for contrast)", dict(static_w))
    R.check("the moving flux's limb SET is {(0,0), (1,-1)} and the static commutator's is "
            "{(0,1)} -- DISJOINT, and that is orientation-free",
            set(wlimb) == {(0, 0), (1, -1)} and set(static_w) == {(0, 1)},
            fault=((0, 1) in wlimb),
            detail="moving limbs {(0,0) = Re 0, THE ORDER-4 CLIFFORD BELT / ZERO-CURRENCY; "
                   "(1,-1) = (1-phi)/2 = -1/(2phi), THE MINOR CURRENCY}. Static face "
                   "commutator: {(0,1) = MAJOR} only. Time-space holonomy (em_split): MAJOR "
                   "and THIRD. ⇒ THREE PLAQUETTE OBJECTS, THREE DISJOINT CURRENCY SETS. "
                   "⚑ THE *SET* IS ORIENTATION-FREE because reversal maps an element to its "
                   "inverse and these limb values are closed under inversion -- unlike the "
                   "COUNTS, which are not and which I just retracted. (Control: the MAJOR "
                   "limb (0,1) must be ABSENT from the moving set.)")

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
           "with ORDER SET {4,10} and LIMB SET {(0,0),(1,-1)}. Strip my labels and that "
           "stands -- THE COUNTS DO NOT, and are retracted above.")
    R.note("⛔ NO FIELD STRENGTH, NO MAGNETIC MOMENT, NO PHYSICAL UNITS",
           "no corpus value exists to compare against; what is derived is STRUCTURE -- and "
           "NOT a count, since the counts turned out to be orientation-dependent")
    R.note("⚠ ONE TICK, ONE PAIR",
           "g5 and g6 are the first order-5 and order-6 elements found. Invariance of the "
           "census under a different (g5, g6) choice is NOT MEASURED, here or in em_split.")
    R.note("⛔⛔⛔ THE 3:1 SPLIT IS RETRACTED, NOT OPEN",
           "I committed '900:300 = 3:1' as structure and it is an ORIENTATION ARTIFACT. The "
           "lesson is sharper than the loss: MY FIRST CONTROL WAS REVERSING EVERY FACE, AND "
           "THAT CONTROL CANNOT FIRE because order is inversion-invariant. A control that is "
           "blind to the defect by construction is not a control -- same shape as checking a "
           "formula against itself. The MIXED orientation is what caught it.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON, NO ORBIT", "limb tuples and orders only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
