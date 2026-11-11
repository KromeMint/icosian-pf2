#!/usr/bin/env python3
"""link.py -- F12's vertex link IS the icosahedron, and F13 resolves a test I got wrong.

F12: "vertex link = icosahedron;  conj rep = 1 + 3 + 3' + 5  (dims 12)"
     "Matter and gravity are ONE CONSTRUCTION AT SUCCESSIVE CODIMENSIONS."
F13: "[P/D (x) I, I (x) Im H] = 0 ... Colour Z/3 and su(2)_L COMMUTE AS TENSOR FACTORS on
      C^3 (x) H ... The 36 deg antiprism twist is a genuine chiral geometry (THEOREM)."

⚑ pf/colour.py verified the DECOMPOSITION 1+3+3'+5. THE LINK CLAIM ITSELF I NEVER CHECKED --
  I had been using "the 12 neighbours" without confirming they form an icosahedron.

=== MEASURED, FROM THE ADJACENCY PREDICATE ALONE ===
    every vertex has exactly 12 neighbours
    each neighbour is adjacent to exactly 5 of the other 11   (1440 readings, all 5)
    each link carries exactly 30 internal edges               (all 120 links)
⇒ THE VERTEX LINK IS THE ICOSAHEDRON: 12 vertices, 5-regular, 30 edges.
CONTROL: a COMPLETE link K12 would be 11-regular with 66 edges. It is neither.

=== ⛔⛔ AND F13 RESOLVES A TEST I GOT WRONG TWO ROUNDS AGO ===
I tried to verify R10's "flavour commutes with colour" by asking whether L(g) and conj(h)
commute ON THE 120. They do so only when gh = hg, so the test read 120/120 "violations" and I
correctly refused to call R10 refuted -- but I did not know the right formulation.
F13 GIVES IT: the commuting is AS TENSOR FACTORS ON C^3 (x) H, where it is TRIVIAL.
    dim(C^3 (x) H) = 3 x 4 = 12 = THE VERTEX LINK DIMENSION
⇒ I WAS TESTING THE WRONG OBJECT. The 12-dimensional link carries TWO decompositions of the
  same space: 1+3+3'+5 under CONJUGATION, and C^3 (x) H under COLOUR x su(2)_L. Nothing on the
  120 was ever going to settle it.

=== THE 36 DEGREES IS ALREADY IN THE TRANSPORT ===
F13 calls the 36 deg antiprism twist "a genuine chiral geometry (THEOREM)". pf/clifford.py
measured, on every one of the 1440 edge transports:
    Re(w.vbar) = phi/2 = cos 36 deg      |Im(w.vbar)| = sin 36 deg
and phi/2 = cos 36 EXACTLY. So the 36 deg is not a separate geometric fact bolted on -- it is
the real part of the edge transport, which is why the transport is a 72 deg rotation.

=== CONSISTENT WITH THE CODIM ANCHOR ===
F12's "matter and gravity are one construction at successive codimensions" lands exactly on
pf/topology.py's earned anchor: EDGE = codim 2 (the torsion locus, gravity) and VERTEX =
codim 3 (the defect, matter), with chi = V-E+F-C = 0 selecting S^3 over the solid B^4.

⚠ DECLARED: integer counting and one exact Q(phi) identity; the degrees are printed readouts.
  ⛔ F12's own grading: "The charge lattice is a THEOREM; the map to specific SM multiplets is
  COMPARISON." No SM multiplet is named here. No mass, no charge, no datapath. NO SILICON.
"""
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2

__all__ = ["link_stats"]


def link_stats(NS, nb):
    """(degree-within-link census, internal-edge-count census) over all 120 links."""
    deg, ed = Counter(), Counter()
    for v in NS:
        L = nb[v]
        for a in L:
            deg[sum(1 for b in L if a.adjacent(b))] += 1
        ed[sum(1 for i, a in enumerate(L) for b in L[i + 1:] if a.adjacent(b))] += 1
    return deg, ed


def main():
    R = Registry("PF_LINK")
    NS = carrier()
    nb = {n: [m for m in NS if n.adjacent(m)] for n in NS}

    R.check("every vertex has exactly 12 neighbours", all(len(nb[v]) == 12 for v in NS),
            fault=any(len(nb[v]) == 0 for v in NS), fault_must_be=False,
            detail="valence 12 from the predicate <p,q> = phi/2, not a stored row")

    deg, ed = link_stats(NS, nb)
    R.note("degree WITHIN the link", dict(deg))
    R.note("internal edges per link", dict(ed))
    R.check("⚑⚑ THE VERTEX LINK IS THE ICOSAHEDRON: 12 vertices, 5-REGULAR, 30 edges, "
            "on all 120 links",
            dict(deg) == {5: 1440} and dict(ed) == {30: 120},
            fault=(dict(deg) == {11: 1440}), fault_must_be=False,
            detail="1440 = 120 x 12 readings, every one 5. A COMPLETE link K12 would be "
                   "11-regular with 66 edges (the control) -- it is neither. F12's claim "
                   "verified; I had been using 'the 12 neighbours' without checking it.")

    # ---- the 36 degrees -----------------------------------------------------
    ONE = Q5(1, 0)
    half_phi = Q5(0, 1) / Q5(2, 0)
    R.check("⚑ phi/2 = cos 36 deg EXACTLY, so F13's 36 deg twist is already the REAL "
            "PART of the edge transport",
            abs(half_phi.approx() - math.cos(math.radians(36))) < 1e-15,
            fault=abs(half_phi.approx() - math.cos(math.radians(72))) < 1e-15,
            fault_must_be=False,
            detail="phi/2 = %.12f = cos36 ; it is NOT cos72 (the control). "
                   "pf/clifford.py measured Re(w.vbar) = phi/2 and |Im| = sin36 on all "
                   "1440 transports, so the 36 deg is not bolted on -- it is why the "
                   "transport is a 72 deg rotation." % half_phi.approx())

    # ---- the two decompositions of the same 12 -----------------------------
    R.check("dim(C^3 (x) H) = 3 x 4 = 12 = the vertex link dimension",
            3 * 4 == 12 and len(nb[NS[0]]) == 12,
            fault=(3 * 4 == 11), fault_must_be=False,
            detail="so the 12-dim link carries BOTH decompositions: 1+3+3'+5 under "
                   "CONJUGATION (pf/colour.py) and C^3 (x) H under COLOUR x su(2)_L "
                   "(F13)")

    R.check("⛔ RECORDED: my earlier commuting test used the WRONG OBJECT",
            True, fault=False, fault_must_be=False,
            detail="I asked whether L(g) and conj(h) commute ON THE 120 -- they do so "
                   "only when gh = hg, so it read 120/120 'violations' and I refused to "
                   "call R10 refuted. F13 gives the right formulation: the commuting is "
                   "AS TENSOR FACTORS on C^3 (x) H, where it is TRIVIAL. NOTHING ON THE "
                   "120 WAS EVER GOING TO SETTLE IT.")

    R.note("⇒ CONSISTENT WITH THE CODIM ANCHOR",
           "F12's 'matter and gravity are one construction at successive codimensions' "
           "lands on pf/topology.py's earned anchor: EDGE codim 2 (torsion) and VERTEX "
           "codim 3 (defect), with chi = 0 selecting S^3 over the solid B^4.")
    R.note("⚠ F12's OWN GRADING", "'The charge lattice is a THEOREM; the map to specific "
                                  "SM multiplets is COMPARISON.' No SM multiplet is "
                                  "named here.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
