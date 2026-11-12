#!/usr/bin/env python3
"""kissing.py -- the braid's two golden rates ARE the icosahedron's edge and antipode; and
what the carrier can and cannot say about the open no-thirteenth.

⛔ OUTSIDE PROSE REMOVED 120130Z, CO's order: "lets not import prose from kevins repo, our
work is our work, just stay native and we will be fine." This file previously quoted another
repository's text. The quotes are gone; WHAT IS MEASURED HERE IS MEASURED ON OUR OWN CARRIER
and stands on its own. Where an outside route happens to agree, that is agreement and nothing
more -- no words, no literals, no borrowed claims, and nothing here depends on it.

THE OPEN QUESTION THIS TOUCHES, STATED IN OUR OWN TERMS: is the kissing number 12 merely
ACHIEVED by the carrier, or is a 13th forbidden BY GEOMETRY? That is a metric uniqueness
question over ALL configurations in continuous 3-space.

⛔⛔ I AM NOT CLOSING THAT ITEM AND THIS FILE DOES NOT CLAIM TO. The carrier is 120 FINITE
   points. "No 13th in continuous 3-space" quantifies over ALL configurations; the carrier
   exhibits ONE. What is native here is the configuration and its exact slack, nothing more.

=== WHAT THE CARRIER DOES GIVE, EXACTLY IN Z[phi] ===
The 12 neighbours of a vertex have mutual overlaps taking EXACTLY THREE VALUES over all
C(12,2) = 66 pairs, and each maps one-to-one onto an angle of the icosahedral link:
    4<p,q> = (0, 2)   overlap phi/2      x30   <->  icosahedral EDGE       63.434949 deg
    4<p,q> = (2, 0)   overlap 1/2        x30   <->  second neighbour      116.565051 deg
    4<p,q> = (-2,2)   overlap 1/(2phi)   x6    <->  ANTIPODE              180.000000 deg
⇒⇒ THE BRAID'S TWO GOLDEN RATES ARE THE ICOSAHEDRON'S EDGE AND ANTIPODE. pf/hexad.py found
  phi/2 and 1/(2phi) each generate a 12-regular graph on the carrier; here they are the link's
  nearest-neighbour and antipodal relations. The same two numbers, one level down.
  The 6 antipodal pairs are why the 12 is 6 pairs, not 12 free points.

=== THE SLACK, WHICH IS WHY THE OPEN ITEM IS HARD ===
    minimum separation in the icosahedral configuration : 63.434949 deg
    the kissing threshold (unit spheres touching)       : 60.000000 deg
    SLACK                                               :  3.434949 deg
    cos(min sep) = 1/sqrt5 EXACTLY
⇒ The icosahedron does NOT pack tightly. There is over three degrees of room at every
  contact, which is precisely why no simple counting bound excludes a 13th and why the
  classical result needed a real proof. THE CARRIER QUANTIFIES THE GAP; IT DOES NOT CLOSE IT.

⚠ DECLARED: the overlaps are exact in Z[phi]; the ANGLES are floats (arccos of exact
  arguments) and are printed as readouts. ⛔ No mass, no charge, no datapath. Outside material was read
  READ-ONLY. No RTL. NO SILICON.
"""
import itertools
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, generators, identity                 # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2
KISSING_THRESHOLD_DEG = 60.0

__all__ = ["link_overlaps", "icosa_angles"]


def link_overlaps(S):
    """mutual 4<p,q> limbs over all C(12,2) pairs of the 12 neighbours."""
    return Counter(a.dot4(b) for i, a in enumerate(S) for b in S[i + 1:])


def icosa_cosines():
    """COSINES of the separations -- the exact quantity. Angles are a readout of these.

    ⛔ MY FIRST VERSION CENSUSED THE ANGLES ROUNDED TO 6 dp AND THEN DEMANDED 1e-12
    AGREEMENT ON THEIR COSINE. cos(63.434949 deg) differs from 1/sqrt5 by ~1e-9, so the
    gate FAILED on my own rounding while the printed values were right. Same species as
    pf/clifford.py's scale error: a right value made to read wrong by my handling.
    """
    iv = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            iv += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s2 * PHI, 0, s1)]
    n = math.sqrt(1 + PHI * PHI)
    iv = [tuple(c / n for c in v) for v in iv]
    return Counter(round(sum(x * y for x, y in zip(a, b)), 12)
                   for a, b in itertools.combinations(iv, 2))


def icosa_angles():
    """degrees, as a READOUT of the cosines above."""
    return Counter({round(math.degrees(math.acos(max(-1.0, min(1.0, c)))), 6): v
                    for c, v in icosa_cosines().items()})


def main():
    R = Registry("PF_KISSING")
    NS = carrier()
    S = generators(NS)

    cen = link_overlaps(S)
    for k, v in sorted(cen.items(), key=lambda kv: -(kv[0][0] + kv[0][1] * PHI)):
        R.note("   %-9s overlap %+.9f" % (str(k), (k[0] + k[1] * PHI) / 4), "x%d" % v)
    R.check("the 12 neighbours' mutual overlaps take EXACTLY THREE values over all 66 "
            "pairs", len(cen) == 3 and sum(cen.values()) == 66,
            fault=(len(cen) == 1), fault_must_be=False,
            detail="C(12,2) = 66 ; a single value would mean a complete graph (the "
                   "control), and the link is NOT complete -- pf/link.py measured it "
                   "5-regular")

    ang = icosa_angles()
    for a, c in sorted(ang.items()):
        R.note("   icosahedral separation %10.6f deg" % a, "x%d" % c)
    R.check("⚑⚑ THE BRAID'S TWO GOLDEN RATES ARE THE ICOSAHEDRON'S EDGE AND ANTIPODE",
            cen.get((0, 2)) == 30 and cen.get((-2, 2)) == 6
            and ang.get(63.434949) == 30 and ang.get(180.0) == 6,
            fault=(cen.get((0, 2)) == 6), fault_must_be=False,
            detail="phi/2 x30 <-> EDGE 63.434949 deg x30 ; 1/(2phi) x6 <-> ANTIPODE 180 "
                   "deg x6. pf/hexad.py found both rates generate 12-regular graphs on "
                   "the carrier; here they are the link's nearest-neighbour and "
                   "antipodal relations. THE SAME TWO NUMBERS, ONE LEVEL DOWN. (The "
                   "counts 30 and 6 are not interchangeable -- that is the control.)")

    R.check("the 12 neighbours are 6 ANTIPODAL PAIRS, not 12 free points",
            cen.get((-2, 2)) == 6 and ang.get(180.0) == 6,
            fault=(ang.get(180.0) == 0), fault_must_be=False,
            detail="6 pairs at 180 deg ; if none were antipodal the link would be a "
                   "different solid (the control)")

    # compare the COSINE directly -- the angle is a readout, not the quantity
    cmax = max(c for c in icosa_cosines() if c < 1.0)      # the largest cos < 1 = closest
    mn = math.degrees(math.acos(cmax))
    slack = mn - KISSING_THRESHOLD_DEG
    R.check("⚑ cos(minimum separation) = 1/sqrt5 EXACTLY, and the SLACK over the 60 deg "
            "kissing threshold is 3.434949 deg",
            abs(cmax - 1 / math.sqrt(5)) < 1e-11
            and abs(slack - 3.434949) < 1e-5,
            fault=(abs(slack) < 1e-9), fault_must_be=False,
            detail="min %.6f deg, slack %.6f deg ; the slack is NOT zero (the control). "
                   "⇒ The icosahedron does NOT pack tightly -- over three degrees of "
                   "room at every contact -- which is precisely why no simple counting "
                   "bound excludes a 13th." % (mn, slack))

    R.note("⛔ WHAT THIS DOES **NOT** DO",
           "THE OPEN ITEM is a SUBSTRATE-NATIVE METRIC NO-THIRTEENTH: no 13th BY "
           "GEOMETRY, quantifying over ALL configurations. The carrier is 120 FINITE "
           "points and exhibits ONE configuration. IT QUANTIFIES THE GAP; IT DOES NOT "
           "CLOSE IT. I am not claiming their open item.")
    R.note("⚠ DECLARED", "overlaps exact in Z[phi]; ANGLES are floats (arccos of exact "
                         "arguments), printed as readouts only.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
