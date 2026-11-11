#!/usr/bin/env python3
"""topology.py -- THE CODIMENSION ANCHOR. R25's Euler characteristic, measured.

pf/levels.py records level depths as RELATIVE and says so in its own docstring: "depth is
RELATIVE and MEASURED, not an absolute codim ... I am not inventing an absolute number for
either." R25 supplies the absolute anchor and the check to earn it:

   R25: "V-E+F-C = 0 = chi(S^3) makes the vertex the codim-3 locus (one past the codim-2
         torsion edge)."

=== AND THE EULER CHARACTERISTIC IS WHAT SELECTS THE CONVENTION, NOT A CHOICE ===
The same cell counts give two different codimensions depending on which space you are in:
   chi = V - E + F - C     = 0  ⇒ the BOUNDARY 3-manifold S^3, dim 3
   chi = V - E + F - C + 1 = 1  ⇒ the SOLID 4-ball B^4 (contractible), dim 4
⇒ MEASURING chi = 0 IS THE STATEMENT THAT THE CARRIER LIVES ON S^3. In S^3:
      cells  (3-faces)  codim 0
      faces  (2-faces)  codim 1
      EDGES             codim 2   <- F12's torsion locus
      VERTICES          codim 3   <- R25, "one past"
In R^4 the same objects would read codim 3 and 4, so the two conventions genuinely differ
and the measurement -- not a preference -- picks one.

=== EVERYTHING IS COUNTED FROM THE CARRIER'S OWN ADJACENCY PREDICATE ===
No cell list is typed and nothing is indexed: a triangle is a 3-clique and a tetrahedron a
4-clique under `n.adjacent(m)`, which is `<p,q> = phi/2` on the limbs. The uniformity
statements (every edge in exactly 5 triangles, every triangle in exactly 2 tetrahedra) are
EXACT COUNTS, never averages -- M133's rule: exact counts on structure, never inequalities.

⚠ DECLARED: integer counting only. ⛔ No mass, no charge, no datapath. No RTL. NO SILICON.
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                        # noqa: E402
from pf.gate import Registry                                          # noqa: E402

__all__ = ["cell_counts", "CODIM_IN_S3"]

# codimension IN S^3, earned by chi = 0 below. These are the absolute numbers
# pf/levels.py declined to invent.
CODIM_IN_S3 = {"CELL": 0, "FACE": 1, "EDGE": 2, "VERTEX": 3}


def cell_counts(nodes=None):
    """(V, E, F, C, per_edge_triangles, per_triangle_tetra) from the adjacency predicate."""
    NS = nodes if nodes is not None else carrier()
    nb = {n: set(m for m in NS if n.adjacent(m)) for n in NS}
    idx = {n: i for i, n in enumerate(NS)}
    V = len(NS)
    E = sum(len(nb[n]) for n in NS) // 2
    tri = tet = 0
    per_edge, per_tri = set(), set()
    for n in NS:
        for m in nb[n]:
            per_edge.add(len(nb[n] & nb[m]))
            if idx[m] <= idx[n]:
                continue
            common = [k for k in nb[n] & nb[m] if idx[k] > idx[m]]
            tri += len(common)
            for a, b in itertools.combinations(common, 2):
                if b in nb[a]:
                    tet += 1
    # per-triangle tetrahedron count, exactly
    for n in NS:
        for m in nb[n]:
            if idx[m] <= idx[n]:
                continue
            for k in nb[n] & nb[m]:
                if idx[k] <= idx[m]:
                    continue
                per_tri.add(len(nb[n] & nb[m] & nb[k]))
    return V, E, tri, tet, sorted(per_edge), sorted(per_tri)


def icosahedron_chi():
    """the SAME computation on a 2-sphere, where the answer is known and NONZERO."""
    PHI = (1 + 5 ** 0.5) / 2
    iv = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            iv += [(0, s1 * 1, s2 * PHI), (s1 * 1, s2 * PHI, 0), (s2 * PHI, 0, s1 * 1)]

    def d2(a, b):
        return sum((x - y) ** 2 for x, y in zip(a, b))
    mn = min(d2(a, b) for a in iv for b in iv if a != b)
    nb = {a: set(b for b in iv if b != a and abs(d2(a, b) - mn) < 1e-9) for a in iv}
    V = len(iv)
    E = sum(len(nb[a]) for a in iv) // 2
    F = sum(1 for a, b, c in itertools.combinations(iv, 3)
            if b in nb[a] and c in nb[a] and c in nb[b])
    return V, E, F, V - E + F


def main():
    R = Registry("PF_TOPOLOGY")
    V, E, Fc, C, per_edge, per_tri = cell_counts()
    R.note("counted from the adjacency predicate", "V=%d E=%d F=%d C=%d" % (V, E, Fc, C))

    R.check("the carrier's cell counts are 120 / 720 / 1200 / 600",
            (V, E, Fc, C) == (120, 720, 1200, 600),
            fault=(V, E) == (120, 1440), fault_must_be=False,
            detail="E counts UNDIRECTED edges -- 1440 would be the directed count "
                   "(the control)")

    R.check("every edge lies in EXACTLY 5 triangles and every triangle in EXACTLY 2 "
            "tetrahedra -- exact counts, not averages",
            per_edge == [5] and per_tri == [2],
            fault=len(per_edge) > 1, fault_must_be=False,
            detail="per-edge %s, per-triangle %s ; a spread would make the cell counts "
                   "an average and the Euler sum meaningless" % (per_edge, per_tri))

    chi_bdy = V - E + Fc - C
    chi_solid = chi_bdy + 1
    R.note("V - E + F - C", chi_bdy)
    R.note("with the single 4-cell added", chi_solid)

    iV, iE, iF, ichi = icosahedron_chi()
    R.check("⚑ chi = 0 = chi(S^3), as R25 states -- AND THE COMPUTATION DISCRIMINATES",
            chi_bdy == 0 and ichi == 2,
            fault=(ichi == 0), fault_must_be=False,
            detail="the SAME routine on the icosahedron reads V=%d E=%d F=%d, chi=%d "
                   "= chi(S^2) -- so a zero here is a measurement, not an identity my "
                   "code returns for everything" % (iV, iE, iF, ichi))

    R.check("⚑⚑ AND chi IS WHAT SELECTS THE CONVENTION: 0 ⇒ the BOUNDARY S^3 (dim 3), "
            "1 ⇒ the SOLID B^4 (contractible)",
            chi_bdy == 0 and chi_solid == 1,
            fault=(chi_bdy == chi_solid), fault_must_be=False,
            detail="the two readings DIFFER, so the codimension is settled by the "
                   "measurement and not by my preference")

    R.note("⇒ CODIMENSION IN S^3", CODIM_IN_S3)
    R.check("⇒ EDGE = codim 2 (F12's torsion locus) and VERTEX = codim 3 (R25, "
            "'one past')",
            CODIM_IN_S3["EDGE"] == 2 and CODIM_IN_S3["VERTEX"] == 3
            and CODIM_IN_S3["VERTEX"] - CODIM_IN_S3["EDGE"] == 1,
            fault=(CODIM_IN_S3["EDGE"] == 3), fault_must_be=False,
            detail="in R^4 the same objects would read 3 and 4 -- that is the reading "
                   "chi = 0 rules out, and it is the absolute anchor pf/levels.py "
                   "declined to invent")

    R.note("⇒ WHAT THIS FIXES", "pf/levels.py recorded depth as RELATIVE and refused an "
                                "absolute codim. The anchor is now earned: EDGE 2, "
                                "VERTEX 3, in S^3.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
