#!/usr/bin/env python3
# =====================================================================================
# rho_hat_carrier_retraction.py -- A RETRACTION, WITH THE MEASUREMENTS THAT FORCE IT.
#
# CO: "you need to relook and compare against corpus, don't use SM gravity concepts."
# He was right on both counts and the structural half is worse than the vocabulary half.
#
# === VOCABULARY: THE SMALLER HALF ===
# THE NOUN "force" DOES NOT APPEAR IN C-PrimeFramework_FieldEquationsV_3. Every occurrence
# is the VERB -- "A4+A5 force H4", "value forced", "Schur forces Y". There is no "four
# forces", no "strong force", no "force law". F11 is titled "Native Regge-Einstein equation
# (THREE-FIELD coupling)" and its meaning row reads: "A defining relation among the THREE
# NATIVE FIELDS, not an independent law." The three fields are the three objects IN it:
#     curv_e   the development / curvature
#     G_nat    a SUSCEPTIBILITY, kappa/gap   (NOT a gravitational constant)
#     rho_hat_e  an INFORMATION DENSITY, S(rho_e || Haar) - <S>
# ⛔ M151's "ALL FOUR FORCES" IS THE SM's TAXONOMY IMPORTED WHOLESALE. "GRAVITY" is not a
#   field here: F12 calls the edge the CODIM-2 TORSION LOCUS, so the order-3 sector is the
#   metric/torsion development theta_dev. And rho_hat is NOT a "source term" -- that is
#   stress-energy language for what the corpus defines as a departure from Haar.
# ⛔ M142's commit title says "R40 IS the force law". The VERIFICATION stands; the WORDS
#   are mine and are not the corpus's.
#
# === STRUCTURAL: THE HALF THAT RETRACTS A RESULT ===
# F11 writes rho_hat with subscript e -- THE EDGE. M132 established that. M145 and M152
# built rho_hat as a FOUR-VALUED NODE-LOOP FUNCTION. Measured below:
#     tick orbits on DIRECTED edges   : 48   all size 30
#     tick orbits on UNDIRECTED edges : 24   all size 30
#     node tick-loops                 :  4
#     node-projection                 : rank 4, NULLITY 20 of 24
# ⇒⇒ FIXING ALL FOUR NODE-LOOP VALUES LEAVES 20 DIMENSIONS OF rho_hat_e UNDETERMINED.
#   **M152's "PARAMETER-FREE" IS RETRACTED.** I determined 2 coefficients of a
#   4-dimensional NODE space and reported it as determining rho_hat.
# ⚠ THE SAME CATEGORY ERROR IS IN THE LIVE force_class.vh: a per-NODE 4-valued table for
#   an EDGE quantity. That is a THIRD defect, independent of its kernel illegality (696/5)
#   and its false precision (59,016x).
# ⚠ AND my kernel argument used F15's NODE-walk kernel, which is not obviously the right
#   constraint for an edge quantity. I over-reached there too.
#
# ⛔ WHAT THIS FILE DOES NOT DO: propose a replacement value. F11 defines rho_hat_e via
#   rho_e, the STATE at an edge, and THE CORPUS DOES NOT SPECIFY rho_e PER EDGE. Naming
#   that gap is the result. Filling it by choosing a state would be the same fitting error
#   one level deeper -- the shape of F14's "CONDITIONAL on content".
# =====================================================================================
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "plate"))

import io
import contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import zphi
    NODES = zphi.build_2I()

N = len(NODES)
PHI = (1 + 5 ** 0.5) / 2
qm, qc = zphi.qmul, zphi.qconj
IDX = {tuple(map(tuple, q)): i for i, q in enumerate(NODES)}
ORD = [zphi.qorder(q) for q in NODES]
OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-54s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


def zdot(p, q):
    s = (0, 0)
    for m in range(4):
        a, b = p[m]
        c, d = q[m]
        s = (s[0] + a * c + b * d, s[1] + a * d + b * c + b * d)
    return s


def main():
    OUT.append("=== RETRACTION: rho_hat_e IS AN EDGE QUANTITY, AND I BUILT A NODE ONE ===")
    OUT.append("")
    OUT.append("--- THE CORPUS'S OWN FRAMING, BESIDE MINE ------------------------------")
    OUT.append("  CORPUS  F11 'Native Regge-Einstein equation (THREE-FIELD coupling)'")
    OUT.append("          'A defining relation among the THREE NATIVE FIELDS, not an")
    OUT.append("           independent law.'   fields: curv_e | G_nat | rho_hat_e")
    OUT.append("          G_nat is a SUSCEPTIBILITY (kappa/gap). rho_hat_e is an")
    OUT.append("          INFORMATION DENSITY. The edge is the CODIM-2 TORSION locus.")
    OUT.append("  MINE    M151 'ALL FOUR FORCES' with 'GRAVITY' as one of them;")
    OUT.append("          M142 'R40 IS the force law'; rho_hat called a 'SOURCE TERM'.")
    OUT.append("  ⛔ THE NOUN 'force' DOES NOT OCCUR IN THE FIELD EQUATIONS DOCUMENT.")
    OUT.append("    Every occurrence is the VERB. The taxonomy is mine, from the SM.")

    # ---- the edge structure
    OUT.append("")
    OUT.append("--- THE CARRIER, MEASURED ----------------------------------------------")
    adj = [[j for j in range(N) if zdot(NODES[i], NODES[j]) == (0, 2)]
           for i in range(N)]
    ck("valence 12 at <p,q> = phi/2 exactly", all(len(a) == 12 for a in adj))
    dir_e = [(i, j) for i in range(N) for j in adj[i]]
    und = sorted(set(frozenset((i, j)) for (i, j) in dir_e), key=lambda s: sorted(s))
    OUT.append("   directed edges %d   undirected %d" % (len(dir_e), len(und)))
    ck("1440 directed / 720 undirected, as F11 and M132 have it",
       len(dir_e) == 1440 and len(und) == 720)

    g5 = next(i for i in range(N) if ORD[i] == 5)
    g6 = next(i for i in range(N) if ORD[i] == 6)
    TICK = [IDX[tuple(map(tuple, qm(qm(NODES[g5], v), NODES[g6])))] for v in NODES]
    des = set(dir_e)
    ck("CONTROL: the tick MAPS EDGES TO EDGES (a carrier isometry)",
       all((TICK[i], TICK[j]) in des for (i, j) in dir_e),
       "if this failed, 'edge classes' would be meaningless")

    # orbits
    def orbits(items, step):
        seen = {}
        nc = 0
        sizes = []
        for e in items:
            if e in seen:
                continue
            cur, L = e, 0
            while cur not in seen:
                seen[cur] = nc
                cur = step(cur)
                L += 1
            sizes.append(L)
            nc += 1
        return seen, nc, sizes

    _, nd, sd = orbits(dir_e, lambda e: (TICK[e[0]], TICK[e[1]]))
    ecls, nu, su = orbits(und, lambda e: frozenset((TICK[tuple(e)[0]],
                                                    TICK[tuple(e)[1]])))
    loop = [-1] * N
    nl = 0
    for i in range(N):
        if loop[i] >= 0:
            continue
        x = i
        while loop[x] < 0:
            loop[x] = nl
            x = TICK[x]
        nl += 1
    OUT.append("   tick orbits on DIRECTED edges   : %d  (all size %d)" % (nd, sd[0]))
    OUT.append("   tick orbits on UNDIRECTED edges : %d  (all size %d)" % (nu, su[0]))
    OUT.append("   tick orbits on NODES            : %d  (all size 30)" % nl)
    ck("48 directed / 24 undirected edge classes, all of size 30",
       nd == 48 and nu == 24 and set(sd) == {30} and set(su) == {30})
    ck("and only 4 NODE loops -- a SIX-FOLD coarser carrier", nl == 4)

    # ---- the projection, and its nullity
    OUT.append("")
    OUT.append("--- ⛔ THE PROJECTION: HOW MUCH DOES A NODE FUNCTION PIN DOWN? ---------")
    M = [[F(0)] * nu for _ in range(nl)]
    for e in und:
        a, b = tuple(e)
        M[loop[a]][ecls[e]] += 1
        M[loop[b]][ecls[e]] += 1
    rs = [sum(r) for r in M]
    OUT.append("   projection row sums : %s" % [str(x) for x in rs])
    ck("CONTROL: every row sums to 360 (30 per class x 12 valence accounting)",
       all(x == 360 for x in rs), "a conservation check on the matrix I built")
    rows = [r[:] for r in M]
    piv, r = [], 0
    for c in range(nu):
        pr = next((rr for rr in range(r, nl) if rows[rr][c] != 0), None)
        if pr is None:
            continue
        rows[r], rows[pr] = rows[pr], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for rr in range(nl):
            if rr != r and rows[rr][c] != 0:
                fa = rows[rr][c]
                rows[rr] = [a - fa * b for a, b in zip(rows[rr], rows[r])]
        piv.append(c)
        r += 1
    OUT.append("   rank %d of %d node dims ; NULLITY %d of %d edge dims"
               % (r, nl, nu - r, nu))
    ck("the projection is SURJECTIVE onto the node-loop space", r == nl)
    ck("⛔ 20 EDGE DIMENSIONS PROJECT TO ZERO -- the node function cannot pin them",
       nu - r == 20, "exact rational rank, not a float rank (M133)")

    OUT.append("")
    OUT.append("=== WHAT IS RETRACTED, AND WHAT SURVIVES ==============================")
    OUT.append("  ⛔ RETRACTED -- M152's \"PARAMETER-FREE\":")
    OUT.append("     a tick-invariant UNDIRECTED edge function has %d free values;" % nu)
    OUT.append("     fixing ALL FOUR node-loop values leaves %d UNDETERMINED." % (nu - r))
    OUT.append("     I determined 2 coefficients of a 4-dimensional NODE space and")
    OUT.append("     reported it as determining rho_hat. IT DOES NOT.")
    OUT.append("  ⛔ RETRACTED -- M151's \"ALL FOUR FORCES\" as a taxonomy, and the word")
    OUT.append("     \"GRAVITY\" for the order-3 metric/torsion development.")
    OUT.append("  ⛔ RETRACTED -- rho_hat as a \"SOURCE TERM\". It is an INFORMATION")
    OUT.append("     DENSITY: a mean-subtracted relative entropy against Haar.")
    OUT.append("")
    OUT.append("  ⚑ WHAT SURVIVES, UNCHANGED, BECAUSE IT WAS MEASURED NOT FRAMED:")
    OUT.append("     · the four node-loops, their exact Z[phi] curvatures, the chirality")
    OUT.append("       pairing and its phi^2 ratio                        [M145/M151]")
    OUT.append("     · the two curvature differences ARE phi/2 and 1-phi/2 exactly, as")
    OUT.append("       integer pairs summing to (2,0)/2 = 1               [M152]")
    OUT.append("       -- a TRUE fact about the four node-loops; NOT a determination of")
    OUT.append("          rho_hat_e")
    OUT.append("     · the pairing discriminant: only one of three pairings is distinct")
    OUT.append("     · C7 holonomic, the geometric series at phi/2       [M144]")
    OUT.append("     · su(2)_L = C^6 and su(2)_R = C^25, exactly         [M150/M151]")
    OUT.append("     · su(3) over Z[omega], 81/81, the ramified prime    [M149]")
    OUT.append("     · the recorded force_class.vh is ILLEGAL (kernel weight 696/5) AND")
    OUT.append("       falsely precise (59,016x) AND on the WRONG CARRIER -- three")
    OUT.append("       independent defects, the third one new this watch")
    OUT.append("")
    OUT.append("  ⇒ THE REAL OPEN ITEM, NAMED NOT FILLED: F11 defines rho_hat_e via")
    OUT.append("    rho_e, THE STATE AT AN EDGE, and THE CORPUS DOES NOT SPECIFY rho_e")
    OUT.append("    PER EDGE. Until it does, rho_hat_e is a %d-dimensional unknown with" % nu)
    OUT.append("    %d dimensions invisible to any node-level measurement. Choosing a" % (nu - r))
    OUT.append("    state to fill it would be the fitting error one level deeper -- the")
    OUT.append("    same shape as F14's \"CONDITIONAL on content\".")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("RHO_HAT_CARRIER_%s" % ("RETRACTED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
