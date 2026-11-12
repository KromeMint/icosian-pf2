#!/usr/bin/env python3
"""shadow.py -- THE SHADOW CENSUS: where the antiparticle sits. Confirmed exhaustively, and
one claim comes out STRONGER than the corpus states it.

CO 112300Z: "we should be doing charge, and magnetism, and forces." This is the charge-
conjugation half: not what a quark's charge is, but WHERE ITS SHADOW LIVES on the carrier.

=== WHAT THE CORPUS CLAIMS (section 4, THEOREM, exhaustive) ===
    "Every quark seat's twelve neighbours split identically: 4 belt, 2 north-dodeca,
     2 south-dodeca, 2 into the particle floor D+, 2 into the antiparticle floor D- --
     PERFECTLY BILATERAL COUPLING. The antipode is NEVER ADJACENT (belt antipodes sit at
     graph distance 5, maximal), and a seat's southern doors are DISJOINT from its
     antipode's southern doors: QUARK AND ANTI-STRUCTURE USE DIFFERENT GATES INTO D-; no
     conflict. This seats the hunter's parable -- THE ANTIPARTICLE IS NOT AT THE ANTIPODAL
     SEAT BUT ADJACENT-BELOW, influenced by way of the coupling."

=== THE STRATA, AND WHY THEY ARE NOT A CHOICE ===
Measured from a pole, the overlap 4<e,n> IS the quaternion trace, so it is a CLASS FUNCTION:
the strata are the conjugacy classes, not a construction of mine. From the pole:
    (4,0) x1   (2,0) x20   (0,2) x12   (-2,2) x12   (0,0) x30
    (0,-2) x12  (2,-2) x12  (-2,0) x20  (-4,0) x1          total 120
    pole 1 | north-dodeca 20 | BELT 30 | south-dodeca 20 | antipode 1 | four 12-shells
The belt (0,0) is the order-4 shell, which pf/currency.py showed is EXACTLY the zero-currency
set because 4 does not divide the tick's order 30. The quark hexad lives there.

=== ⚑⚑⚑ ALL FOUR CLAIMS CONFIRMED, EXACTLY, NO EXCEPTIONS ===
    every belt seat's 12 neighbours   {belt 4, N-dodeca 2, S-dodeca 2, D+ 2, D- 2}   x30
    the antipode is ever adjacent     0 / 30
    southern doors disjoint from the antipode's                                      30 / 30
    graph distance to the antipode    5, for all 30
⇒ "SPLIT IDENTICALLY" IS LITERAL: one signature, thirty seats, zero variation. The 2+2 into
  the two floors is the "perfectly bilateral coupling", and the disjoint southern doors are
  why quark and anti-structure do not collide on the way down.

=== ⚑⚑ AND ONE CLAIM IS STRONGER THAN STATED ===
The corpus says the antipode sits "at graph distance 5, MAXIMAL". Measured: every belt seat's
ECCENTRICITY is exactly 5, and THE ANTIPODE IS THE UNIQUE SEAT AT THAT DISTANCE (reached once).
⇒ So the antipode is not merely as-far-as-anything-gets; it is THE UNIQUE FARTHEST POINT. That
  is a sharper statement than "maximal" and it is what makes "not AT the antipode but
  adjacent-below" a well-posed distinction rather than a loose one.

⛔ WHAT IS NOT CLAIMED. This locates the shadow; it does NOT compute a charge, and it does not
  identify which floor is "particle" and which "anti" -- that is an orientation, and
  pf/doublet.py measured that no internal operation fixes it (the corpus's own free Z2 torsor).
  The two 12-shells here are SYMMETRIC under the fold; calling one D+ is a label, not a result.
⛔ NO MAGNETISM. NO ELECTRIC CHARGE (F14's Q = T3 + Y is mass-founded; ENGINE RULE 2 closes
  that route). No RTL, no datapath, NO SILICON. Exact Z[phi] overlaps and integer counting.
"""
import os
import sys
from collections import Counter, deque

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.gate import Registry                                         # noqa: E402

__all__ = ["ADJ", "strata", "neighbour_split", "graph_dist"]

ADJ = (0, 2)          # the carrier adjacency: the SINGLE +phi/2 shell, 12-regular
BELT = (0, 0)         # the order-4 belt, the zero-currency stratum
N_DODECA = (2, 0)
S_DODECA = (-2, 0)
FLOORS = {(-2, 2), (2, -2)}


def strata(NS, pole):
    """Overlap with the pole IS the trace, hence a class function -- so these are the
    conjugacy classes, not a construction."""
    return Counter(n.dot4(pole) for n in NS)


def neighbour_split(q, NS, pole):
    nb = [n for n in NS if q.dot4(n) == ADJ]
    assert len(nb) == 12, "adjacency is 12-regular; got %d -- did a SIGN get merged?" % len(nb)
    return Counter(n.dot4(pole) for n in nb)


def graph_dist(src, A):
    d, qu = {src: 0}, deque([src])
    while qu:
        c = qu.popleft()
        for m in A[c]:
            if m not in d:
                d[m] = d[c] + 1
                qu.append(m)
    return d


def main():
    R = Registry("PF_SHADOW")
    NS = carrier()
    e = identity(NS)
    belt = [n for n in NS if n.order() == 4]

    st = strata(NS, e)
    R.note("strata from the pole (4<e,n> -> count)",
           {str(k): v for k, v in sorted(st.items())})
    R.check("the strata from a pole ARE the conjugacy classes, because the overlap with the "
            "pole IS the trace -- so they are not a construction of mine: "
            "1 | 20 | 30 | 20 | 1 plus four 12-shells = 120",
            sum(st.values()) == 120 and st[BELT] == 30
            and st[N_DODECA] == 20 and st[S_DODECA] == 20
            and all(st[f] == 12 for f in FLOORS),
            fault=(st[BELT] != 30), fault_must_be=False,
            detail="the belt (0,0) is the order-4 shell, which pf/currency.py showed is "
                   "EXACTLY the zero-currency set because 4 does not divide 30")

    # ---- the split ----------------------------------------------------------------------
    sigs = Counter(tuple(sorted(neighbour_split(q, NS, e).items())) for q in belt)
    R.note("neighbour-split signatures over the belt",
           {str({str(a): b for a, b in k}): v for k, v in sigs.items()})
    want = {BELT: 4, N_DODECA: 2, S_DODECA: 2}
    k0 = dict(next(iter(sigs)))
    R.check("⚑⚑⚑ 'SPLIT IDENTICALLY' IS LITERAL: every one of the %d belt seats has the SAME "
            "12-neighbour signature -- 4 belt, 2 north-dodeca, 2 south-dodeca, 2 into one "
            "floor, 2 into the other. One signature, thirty seats, ZERO variation"
            % len(belt),
            len(sigs) == 1 and sum(sigs.values()) == 30
            and all(k0.get(a) == b for a, b in want.items())
            and all(k0.get(f) == 2 for f in FLOORS),
            fault=(len(sigs) > 1), fault_must_be=False,
            detail="signature %s. The 2+2 into the two 12-shells is the 'perfectly bilateral "
                   "coupling'. (Control: more than one signature would refute 'identically'.)"
                   % {str(a): b for a, b in k0.items()})

    # ---- the antipode is never adjacent, and the doors are disjoint ----------------------
    adj_anti = sum(1 for q in belt if q.dot4(q.neg()) == ADJ)
    disj = sum(1 for q in belt
               if not ({n for n in NS if q.dot4(n) == ADJ and n.dot4(e) == S_DODECA}
                       & {n for n in NS if q.neg().dot4(n) == ADJ
                          and n.dot4(e) == S_DODECA}))
    R.check("⚑⚑ THE ANTIPODE IS NEVER ADJACENT (%d/%d) AND A SEAT'S SOUTHERN DOORS ARE "
            "DISJOINT FROM ITS ANTIPODE'S (%d/%d) -- quark and anti-structure use DIFFERENT "
            "gates downward, so they do not collide" % (adj_anti, len(belt), disj, len(belt)),
            adj_anti == 0 and disj == 30,
            fault=(adj_anti > 0), fault_must_be=False,
            detail="⇒ this is what makes the corpus's parable well-posed: THE ANTIPARTICLE IS "
                   "NOT AT THE ANTIPODAL SEAT BUT ADJACENT-BELOW. (Control: an adjacent "
                   "antipode would put the shadow next door and collapse the distinction.)")

    # ---- and the distance claim is stronger than stated ---------------------------------
    A = {n: [m for m in NS if n.dot4(m) == ADJ] for n in NS}
    dists = [graph_dist(q, A) for q in belt]
    to_anti = Counter(d[q.neg()] for q, d in zip(belt, dists))
    ecc = Counter(max(d.values()) for d in dists)
    uniq = Counter(sum(1 for v in d.values() if v == max(d.values())) for d in dists)
    R.note("distance to the antipode / eccentricity / #seats at max distance",
           "%s / %s / %s" % (dict(to_anti), dict(ecc), dict(uniq)))
    R.check("⚑⚑ AND THE DISTANCE CLAIM COMES OUT STRONGER THAN THE CORPUS STATES IT: the "
            "antipode is at graph distance 5 for all 30, every belt seat's ECCENTRICITY is "
            "exactly 5, AND THE ANTIPODE IS THE UNIQUE SEAT AT THAT DISTANCE",
            dict(to_anti) == {5: 30} and dict(ecc) == {5: 30}
            and dict(uniq) == {1: 30},
            fault=(dict(uniq) != {1: 30}), fault_must_be=False,
            detail="'maximal' would allow ties; there are none. The antipode is THE UNIQUE "
                   "FARTHEST POINT, which is what makes 'not AT the antipode but "
                   "adjacent-below' a sharp distinction rather than a loose one. (Control: "
                   "ties at max distance would weaken it back to merely 'maximal'.)")

    R.note("⛔ WHAT IS NOT CLAIMED",
           "this locates the shadow; it does NOT compute a charge, and it does NOT identify "
           "which 12-shell is 'particle' and which is 'anti'. That is an ORIENTATION, and "
           "pf/doublet.py measured that no internal operation fixes it -- the corpus's own "
           "free Z2 torsor. The two floors are symmetric under the fold; calling one D+ is a "
           "LABEL, not a result.")
    R.note("⛔ NO MAGNETISM, NO ELECTRIC CHARGE, NO RTL, NO SILICON",
           "F14's Q = T3 + Y is mass-founded and ENGINE RULE 2 closes that route")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
