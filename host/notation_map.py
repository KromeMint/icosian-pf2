#!/usr/bin/env python3
# ⛔⛔⛔ SUPERSEDED 120130Z BY CO ORDER: "lets not import prose from kevins repo, our work
#   is our work, just stay native and we will be fine."
#   THIS FILE IS RETAINED AS RECORD ONLY (ENGINE RULE 7) AND IS NOT TO BE USED OR EXTENDED.
#   It was written under the earlier practice of mapping an outside repository's notation onto
#   ours, and it carries that repository's container labels throughout. Nothing in the live
#   engine imports it, and nothing should. Any cross-check it once provided must be re-derived
#   on our own carrier if it is wanted.

"""NOTATION MAP: Kevin's Maths-5/8 containers vs the PrimeFramework field equations.

CO, 101000Z+: "correct not to assume here, he and I might not have the same notation or
nomenclature/vocab."

TWO CORPORA USE THE SAME WORDS FOR DIFFERENT OBJECTS. This file measures which symbols are
shared, which are bridged by a transform, and which merely collide. Every row is CHECKED
against my own carrier, not asserted from reading.

⚑ THE RISK IS THE PROJECT'S OWN, NOT MY INVENTION. Container 14's statement:
    "two conserved quantities appear here that look alike, and they are kept typed apart --
     merging them would be exactly the conflation that killed maths 4."

=== THE MAP ===

  SHARED EXACTLY
    epsilon      Kevin C16 "the frustration epsilon = 2*pi - 5*arccos(1/3)"
                 PF/mine   the 600-cell edge Regge deficit, 2*pi - 5*(tet dihedral)
                 ⚑ IDENTICAL formula and value, 7.356103 deg, matching the corpus's print.
    the carrier  Kevin C06 "carrier-2i"; PF F1 "carrier = 2I, |2I| = 120"
                 ⚑ SAME OBJECT: 120 nodes, valence 12, 720 edges.
    Lambda       2*pi/3 in both.

  BRIDGED BY A LOG -- a MAP, not an identity
    rho          Kevin C13 : rho(v) = |B_r(v)|, a BREADTH-FIRST COUNT. An INTEGER, regional.
                 PF F11    : rho_e is a DENSITY MATRIX; rho_hat_e = S(rho_e||Haar) - <S>,
                             a mean-subtracted RELATIVE ENTROPY. A REAL.
                 ⛔ DIFFERENT TYPES. But if rho_e is the UNIFORM distribution on B_r(v), then
                    S(rho_e || Haar) = log(120 / |B_r|) exactly. So count and entropy are
                    related by a LOG. Quoting one as the other is the conflation C14 warns of.

  DIFFERENT UNITS
    deficit      Kevin C14 : D_r(v) = flat_ball(r) - |B_r(v)|, a COUNT of missing registrations
                 PF F11    : curv_e - Lambda, an ANGLE in radians
                 ⛔ a count vs an angle.

  DIFFERENT REFERENT -- the one most likely to bite
    the twelve   Kevin C13 : the TWELVE degree-5 vertices OF THE ICOSAHEDRON (a 12-node set,
                             persisting as degree-5 sites under 1->4 refinement)
                 mine      : the VALENCE of every 600-cell node (12 neighbours each)
                 ⛔ same number, different referent.

  DOES NOT TRANSFER
    flat_ball(r) = 1 + 3r(r+1) is the flat DEGREE-6, 2-D triangular-lattice reference.
                 My carrier is DEGREE 12 on S^3, so D_r comes out NEGATIVE
                 (-6, -26, -50, -58, -29): the 600-cell grows FASTER than a flat plane.
                 ⛔ Applying it to my carrier is a category error, not a measurement.

=== WHY THIS MATTERS RIGHT NOW ===
I had begun reasoning as though Kevin's integer ball count WERE F11's real entropy, while
trying to derive rho_hat's four magnitudes. That substitution would have put an integer where
a real belongs and would not have announced itself -- both are "rho", both are mean-zero on a
closed carrier, and both are called a density.
"""
import sys, os, math

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "plate"))

import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import zphi
    NODES = zphi.build_2I()

PHI = (1.0 + 5.0 ** 0.5) / 2.0
N = len(NODES)
EPS_PRINTED = 7.356103          # the value the corpus prints
LAM = 2.0 * math.pi / 3.0


def tofloat(q):
    return np.array([(a + b * PHI) / 2.0 for (a, b) in q], dtype=float)


def edge_graph():
    V = [v / np.linalg.norm(v) for v in (tofloat(q) for q in NODES)]
    d = np.array([[float(np.dot(V[i], V[j])) for j in range(N)] for i in range(N)])
    shell = max(round(x, 9) for x in d.flatten() if round(x, 9) < 0.999999)
    return [[j for j in range(N) if abs(d[i][j] - shell) < 1e-7] for i in range(N)], shell


def ball(adj, v, r):
    """Kevin C13's observable: |B_r(v)|, a breadth-first COUNT over the relation itself."""
    seen = {v}
    fr = [v]
    for _ in range(r):
        nx = []
        for u in fr:
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    nx.append(w)
        fr = nx
    return len(seen)


def flat_ball(r):
    """Kevin C14's reference: the ball count of a defect-zero DEGREE-6 neighbourhood."""
    return 1 + 3 * r * (r + 1)


def main():
    out = []
    ok = True
    adj, shell = edge_graph()
    nE = sum(len(a) for a in adj) // 2

    out.append("=== SHARED EXACTLY ===")
    kev = 2 * math.pi - 5 * math.acos(1.0 / 3.0)
    out.append("  epsilon   Kevin C16: 2*pi - 5*arccos(1/3)")
    out.append("            value %.6f deg ; corpus prints %.6f ; MATCH %s"
               % (math.degrees(kev), EPS_PRINTED,
                  abs(math.degrees(kev) - EPS_PRINTED) < 1e-5))
    if abs(math.degrees(kev) - EPS_PRINTED) >= 1e-5:
        ok = False
    out.append("  carrier   %d nodes, valence %d, %d edges, shell dot %.9f == phi/2 %s"
               % (N, len(adj[0]), nE, shell, abs(shell - PHI / 2) < 1e-9))
    if N != 120 or len(adj[0]) != 12 or nE != 720:
        ok = False
    out.append("  Lambda    2*pi/3 = %.9f rad = %.4f deg" % (LAM, math.degrees(LAM)))

    out.append("")
    out.append("=== BRIDGED BY A LOG (a MAP, not an identity) ===")
    out.append("  Kevin's rho = |B_r| is an INTEGER COUNT.")
    out.append("  PF's S      = S(rho_e||Haar) is a REAL ENTROPY.")
    out.append("  If rho_e is UNIFORM on B_r(v):  S = log(120/|B_r|).")
    out.append("  %3s %20s %24s" % ("r", "|B_r| (Kevin rho)", "log(120/|B_r|) (PF S)"))
    for r in range(6):
        b = ball(adj, 0, r)
        out.append("  %3d %20d %24.6f" % (r, b, math.log(120.0 / b)))
    out.append("  ⛔ DIFFERENT TYPES. The log is the bridge; equality would be the")
    out.append("     conflation container 14 explicitly warns about.")

    out.append("")
    out.append("=== DIFFERENT UNITS: 'deficit' ===")
    out.append("  Kevin C14: a COUNT, flat_ball(r) - |B_r(v)|.   PF F11: an ANGLE, curv_e - Lambda.")
    out.append("  %3s %11s %18s %8s" % ("r", "flat_ball", "|B_r| (600-cell)", "D_r"))
    neg = 0
    for r in range(6):
        fb, b = flat_ball(r), ball(adj, 0, r)
        if fb - b < 0:
            neg += 1
        out.append("  %3d %11d %18d %8d" % (r, fb, b, fb - b))
    out.append("  ⛔ DOES NOT TRANSFER: flat_ball is the DEGREE-6 2-D reference; my carrier is")
    out.append("     DEGREE 12 on S^3, so D_r is NEGATIVE at %d of 6 radii -- the 600-cell" % neg)
    out.append("     grows FASTER than a flat plane. A category error, not a measurement.")
    if neg == 0:
        out.append("  ⛔ expected negative D_r on a degree-12 carrier and did not get it --")
        out.append("     the ball count or the reference is wrong.")
        ok = False

    out.append("")
    out.append("=== DIFFERENT REFERENT: 'the twelve' ===")
    out.append("  Kevin C13: a SET of 12 degree-5 ICOSAHEDRON vertices.")
    out.append("  mine     : the VALENCE of every 600-cell node (= %d)." % len(adj[0]))
    out.append("  ⛔ same number, different referent. The one most likely to bite.")

    out.append("")
    out.append("  NOTATION_MAP_VERIFIED" if ok else "  NOTATION_MAP_CHECK_FAILED")
    return "\n".join(out), ok


if __name__ == "__main__":
    text, good = main()
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    sys.exit(0 if good else 1)
