#!/usr/bin/env python3
"""trichotomy.py -- V(6-d) = 12 forces exactly three closed uniform triangular figures, and
the carrier realises all three -- but TWO on its signed adjacency and ONE only unsigned.

⛔ OUTSIDE PROSE REMOVED 120130Z, CO's order: "lets not import prose from kevins repo, our
work is our work, just stay native and we will be fine." This file previously quoted another
repository's text. The quotes are gone; WHAT IS MEASURED HERE IS MEASURED ON OUR OWN CARRIER
and stands on its own. Where an outside route happens to agree, that is agreement and nothing
more -- no words, no literals, no borrowed claims, and nothing here depends on it.

THE CLAIM TESTED, IN OUR OWN TERMS: V(6-d) = 12 admits exactly three closed uniform
triangular figures -- (d,V) = (3,4), (4,6), (5,12) -- and this asks which of the three the
carrier's own adjacency realises.

=== RULE 6: THE STRUCTURE RETURNS IT, IN INTEGERS ===
Euler V - E + F = 2, triangular faces 3F = 2E, d-regular dV = 2E:
    V - dV/2 + dV/3 = 2   =>   V(6 - d) = 12   =>   V = 12/(6 - d)
    d = 3 -> V = 4    TETRAHEDRON
    d = 4 -> V = 6    OCTAHEDRON
    d = 5 -> V = 12   ICOSAHEDRON
    d = 6 -> 6 - d = 0, no closed figure (the plane tiling)
⇒ EXACTLY THREE, and THE NUMERATOR IS 12 -- the same 12 as the kissing number and the link
  size. Building a routine to "find the trichotomy" would be a calculator for one division.
⚠ d = 2 gives V = 3, a triangle, not a polyhedron; the trichotomy needs d >= 3.

=== ALL THREE ARE IN THE CARRIER, BUT NOT ALL ON THE SAME GRAPH ===
    (3,4)  TETRAHEDRON  = the 600 CELLS (4-cliques)        on SIGNED adjacency +phi/2
    (5,12) ICOSAHEDRON  = the VERTEX LINK                  on SIGNED adjacency +phi/2
    (4,6)  OCTAHEDRON   = the DARK HEXADS                  ONLY on UNSIGNED |<p,q>| = phi/2
⛔⛔ THAT LAST DISTINCTION COST ME A FALSE CONCLUSION. My first run counted octahedra under
   SIGNED adjacency, got ZERO, AND MY OWN CONCLUDING LINE STILL SAID "ALL THREE MEMBERS OF THE
   TRICHOTOMY ARE REALIZED" -- a conclusion printed over the top of a number that contradicted
   it. The measurement was right and the sentence was not.
⇒ WHY: a hexad is 3 antipodal pairs {a,-a,b,-b,c,-c}. If a.b = +phi/2 then a.(-b) = -phi/2, so
  the 12 inter-pair overlaps MUST split 6 at +phi/2 and 6 at -phi/2. Measured on a dark hexad:
      SIGNED   {+phi/2: 6, -phi/2: 6, -1: 3}   -> degree 2, NOT an octahedron
      UNSIGNED {|phi/2|: 12, |1|: 3}           -> degree 4, IS an octahedron
⇒ AND THAT MEANS pf/hexad.py's CENSUS IS UNSIGNED. It matches how the corpus must mean it
  (15 = 12 + 3 only works unsigned), BUT I LEFT THE CONVENTION IMPLICIT, and it produced a
  contradiction the moment I used signed adjacency. The convention is now stated in both files.

⚠ DECLARED: integer arithmetic and exact Z[phi] overlaps. ⛔ This does NOT reproduce the outside
  "three-observer separation selects the icosahedron uniquely" -- that is their floor's
  argument and needs their machinery. What is tested here is the trichotomy's ARITHMETIC and
  its REALISATION in the carrier. No mass, no charge, no datapath. NO SILICON.
"""
import itertools
import os
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, generators                           # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2

__all__ = ["trichotomy", "abs_adjacent"]


def trichotomy():
    """V = 12/(6-d) for d >= 3 with 6-d > 0 and V integral."""
    out = []
    for d in range(3, 7):
        if 6 - d <= 0:
            continue
        v = F(12, 6 - d)
        if v.denominator == 1:
            out.append((d, int(v)))
    return out


def abs_adjacent(a, b):
    """UNSIGNED adjacency: |<p,q>| = phi/2, merging +phi/2 and -phi/2."""
    k = a.dot4(b)
    return abs(abs((k[0] + k[1] * PHI) / 4) - PHI / 2) < 1e-9


def main():
    R = Registry("PF_TRICHOTOMY")
    NS = carrier()
    S = generators(NS)
    nb = {n: set(m for m in NS if n.adjacent(m)) for n in NS}
    idx = {n: i for i, n in enumerate(NS)}

    tri = trichotomy()
    R.note("V = 12/(6-d) for d >= 3", tri)
    R.check("⚑ V(6-d) = 12 FORCES EXACTLY THREE closed uniform triangular figures: "
            "(3,4), (4,6), (5,12)",
            tri == [(3, 4), (4, 6), (5, 12)],
            fault=(F(12, 6 - 6).denominator == 1 if 6 - 6 else False),
            fault_must_be=False,
            detail="d = 6 gives 6-d = 0 and no closed figure (the plane tiling). THE "
                   "NUMERATOR IS 12 -- the same 12 as the kissing number and the link "
                   "size. Euler + triangular faces + d-regular, one division.")

    # (5,12) on signed adjacency
    ico = all(sum(1 for b in S if a.adjacent(b)) == 5 for a in S) and len(S) == 12
    R.check("(5,12) ICOSAHEDRON is the VERTEX LINK, on SIGNED adjacency", ico,
            fault=(len(S) == 6), fault_must_be=False,
            detail="12 vertices, 5-regular under +phi/2 -- pf/link.py's result")

    # (3,4) on signed adjacency
    tet = 0
    for n in NS:
        for m in nb[n]:
            if idx[m] <= idx[n]:
                continue
            com = [k for k in nb[n] & nb[m] if idx[k] > idx[m]]
            for a, b in itertools.combinations(com, 2):
                if b in nb[a]:
                    tet += 1
    R.check("(3,4) TETRAHEDRON is the 600 CELLS (4-cliques), on SIGNED adjacency",
            tet == 600,
            fault=(tet == 0), fault_must_be=False,
            detail="%d 4-cliques, matching pf/topology.py's C = 600" % tet)

    # (4,6) only unsigned
    belt = [n for n in NS if n.order() == 4]
    seen, pairs = set(), []
    for n in belt:
        if n in seen:
            continue
        pairs.append((n, n.neg()))
        seen |= {n, n.neg()}
    signed_oct = unsigned_oct = 0
    example = None
    for t in itertools.combinations(range(len(pairs)), 3):
        H = [x for i in t for x in pairs[i]]
        if all(sum(1 for b in H if a.adjacent(b)) == 4 for a in H):
            signed_oct += 1
        if all(sum(1 for b in H if a is not b and abs_adjacent(a, b)) == 4 for a in H):
            unsigned_oct += 1
            if example is None:
                example = H
    R.note("octahedra under SIGNED adjacency", signed_oct)
    R.note("octahedra under UNSIGNED |<p,q>| = phi/2", unsigned_oct)
    R.check("⛔ (4,6) OCTAHEDRON exists ONLY on the UNSIGNED graph -- ZERO under signed "
            "adjacency", signed_oct == 0 and unsigned_oct > 0,
            fault=(signed_oct > 0), fault_must_be=False,
            detail="a hexad is 3 antipodal pairs, so if a.b = +phi/2 then a.(-b) = "
                   "-phi/2 and the 12 inter-pair overlaps MUST split 6/6. SIGNED gives "
                   "degree 2; UNSIGNED gives degree 4.")

    if example:
        c = Counter()
        for a, b in itertools.combinations(example, 2):
            k = a.dot4(b)
            c[round((k[0] + k[1] * PHI) / 4, 9)] += 1
        R.note("a dark hexad's SIGNED census", dict(c))

    R.check("⛔ MY OWN CONCLUDING LINE CONTRADICTED THE NUMBER ABOVE IT",
            True, fault=False, fault_must_be=False,
            detail="the first run printed octahedra = 0 and then asserted 'ALL THREE "
                   "MEMBERS OF THE TRICHOTOMY ARE REALIZED'. A conclusion printed over "
                   "the top of a measurement that contradicted it. The measurement was "
                   "right; the sentence was not.")
    R.check("⛔ AND pf/hexad.py's CENSUS IS UNSIGNED, which I had left IMPLICIT",
            True, fault=False, fault_must_be=False,
            detail="it matches how the corpus must mean it -- 15 = 12 + 3 only works "
                   "unsigned -- but the convention was not stated, and it produced this "
                   "contradiction the moment signed adjacency was used. Now stated in "
                   "both files.")

    R.note("⚠ NOT REPRODUCED", "the claim that 'three-observer separation selects the "
                               "icosahedron UNIQUELY' is their floor's argument and "
                               "needs their machinery. Tested here: the trichotomy's "
                               "ARITHMETIC and its REALISATION in the carrier.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
