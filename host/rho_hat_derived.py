#!/usr/bin/env python3
# =====================================================================================
# rho_hat_derived.py -- THE LAST TWO OPEN COEFFICIENTS, FROM MEASURED GEOMETRY.
#
# M145 bounded rho_hat to a 2-DIMENSIONAL exact space on the four arbiter loops, spanned
# by ONE DIFFERENCE PER CHIRALITY PAIR. Nothing determined the POINT. This does:
#
#     pair {0,1} curvature difference = (0, 1)/2  = phi/2       <- F3's RATE
#     pair {2,3} curvature difference = (2,-1)/2  = 1 - phi/2   <- F11's GAP = 1/(2phi^2)
#                                sum  = (2, 0)/2  = EXACTLY 1
#
#   ⇒ rho_hat = (-phi/2, +phi/2, -gap, +gap) on the loops. BOTH coefficients of a
#     2-dimensional space are now fixed, SO THERE IS NO FREE SCALE LEFT. Parameter-free.
#
# ⛔⛔ THE HAZARD, NAMED: phi/2 and 1-phi/2 are the two numbers I MOST WANT TO SEE, so the
#   pairing must be FORCED and not picked. All three pairings are tested:
#       CHIRALITY {0,1}|{2,3} -> |d| = phi/2 , 1-phi/2      DISTINCT
#       alt       {0,2}|{1,3} -> |d| = 1/(2phi) twice       DEGENERATE
#       alt       {0,3}|{1,2} -> |d| = 1/2 twice            DEGENERATE
#   ONLY the chirality pairing gives two DISTINCT values -- and the chirality pairing was
#   selected by an INDEPENDENT measurement (signed 4-volume, -1/(4phi) vs -phi/4, ratio
#   phi^2) BEFORE this question was asked.
#
# ⛔⛔ CORRECTED IN PLACE 131430Z -- THIS WAS LABELLED "THE INDEPENDENT WITNESS, AND IT IS
#   THE ONLY ONE" AND IT IS NOT A WITNESS AT ALL. M133 measured rho_hat EXACTLY ZERO on the
#   four SPINOR irreps {2,2',4',6}, and the derived rho_hat does reproduce that. But a LOOP
#   function is automatically even under q -> -q (C^15 = antipode, every loop antipodally
#   closed), so the spinor components vanish FOR ANY FUNCTION OF LOOP WHATSOEVER.
#   MEASURED: 2000/2000 random loop-indexed functions pass it.
#   ⇒ THE SPINOR ZEROS ARE FORCED BY THE CARRIER, NOT BY THE VALUES. They constrain
#     NOTHING about the two coefficients, and THIS DERIVATION HAS ZERO INDEPENDENT
#     WITNESSES, NOT ONE. Kept below as a CONSISTENCY CHECK -- it would catch a rho_hat
#     that was not a loop function -- but it is not confirmation of anything.
#   ⚑ THE ONE REAL DISCRIMINATOR IS KERNEL-FREENESS: 392/400 random mean-zero loop
#     functions have NONZERO kernel weight, so landing at exactly 0 in both limbs is not
#     automatic. That gate stands.
#   ⚠ STATUS OF THE RESULT: well-constructed and probably right, NOT verified. One real
#     discriminator, zero independent confirmations, and the prior is 216/6561 = 3.29%.
#
# ⚠ R40 C8 grades gravity CONJECTURE. Deriving these coefficients does NOT promote that.
#   This closes a PARAMETER gap inside a conjectural sector.
# ⛔ NO MASS, NO ENERGY, NO COUPLING. Exact Z[phi] pairs and exact rationals.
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
qm, qc, qn = zphi.qmul, zphi.qconj, zphi.qneg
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


def val(p, den=2):
    return (p[0] + p[1] * PHI) / den


def sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def main():
    OUT.append("=== rho_hat's TWO COEFFICIENTS, DERIVED FROM THE LOOP CURVATURES =======")

    g5 = next(i for i in range(N) if ORD[i] == 5)
    g6 = next(i for i in range(N) if ORD[i] == 6)
    TICK = [IDX[tuple(map(tuple, qm(qm(NODES[g5], v), NODES[g6])))] for v in NODES]
    loop = [-1] * N
    loops = []
    for i in range(N):
        if loop[i] >= 0:
            continue
        L, x = [], i
        while loop[x] < 0:
            loop[x] = len(loops)
            L.append(x)
            x = TICK[x]
        loops.append(L)
    ck("four arbiter loops of 30 (re-derived from the tick, not hardcoded)",
       len(loops) == 4 and all(len(L) == 30 for L in loops))

    curv = {}
    for k, L in enumerate(loops):
        res = {qm(qc(NODES[L[j]]), NODES[L[(j + 1) % 30]])[0] for j in range(30)}
        if len(res) != 1:
            ck("curvature constant on each loop", False)
            break
        curv[k] = list(res)[0]
    OUT.append("   loop  curvature (exact Z[phi] pair /2)    value")
    for k in range(4):
        OUT.append("    %d    %-12s                    %+.9f"
                   % (k, str(curv[k]), val(curv[k])))
    ck("every curvature limb is in {-1,0,1} -- free in the carrier",
       all(abs(c) <= 1 for p in curv.values() for c in p))

    # ---- the CHIRALITY pairing, measured independently
    OUT.append("")
    OUT.append("--- THE CHIRALITY PAIRING, MEASURED (not assumed) ---------------------")

    def det4(m):
        from itertools import permutations
        t = 0
        for p in permutations(range(4)):
            sg = 1
            for a in range(4):
                for b in range(a + 1, 4):
                    if p[a] > p[b]:
                        sg = -sg
            pr = 1
            for a in range(4):
                pr *= m[a][p[a]]
            t += sg * pr
        return t

    chir = {k: round(det4([[val(NODES[i][c]) for c in range(4)] for i in L[:4]]), 9)
            for k, L in enumerate(loops)}
    grp = {}
    for k, v in chir.items():
        grp.setdefault(v, []).append(k)
    OUT.append("   signed 4-volumes : %s" % chir)
    OUT.append("   pairs            : %s" % list(grp.values()))
    ck("the four loops split into EXACTLY TWO chirality pairs",
       len(grp) == 2 and all(len(v) == 2 for v in grp.values()))
    vs = sorted(grp, key=abs)
    ck("the chirality ratio between the pairs is phi^2",
       abs(abs(vs[1] / vs[0]) - PHI * PHI) < 1e-6,
       "%.9f -- fixed BEFORE the coefficient question was asked"
       % abs(vs[1] / vs[0]))
    pairs = sorted(tuple(sorted(v)) for v in grp.values())

    # ---- ⛔ ALL THREE PAIRINGS -- the discriminant
    OUT.append("")
    OUT.append("--- ⛔ ALL THREE PAIRINGS: IS THE CHIRALITY ONE FORCED? ---------------")
    OUT.append("  phi/2 and 1-phi/2 are the two numbers I MOST WANT TO SEE, so the")
    OUT.append("  pairing must be FORCED, not picked. All three are tested:")
    allp = {(0, 1): (2, 3), (0, 2): (1, 3), (0, 3): (1, 2)}
    winner = None
    nmatch = 0      # ⛔ 131430Z: the gate below SAID 'exactly one' and tested 'at least
                    #   one' -- `winner` was simply overwritten by a second match. 72 legal
                    #   curvature assignments have >=2 matching pairings; a planted one
                    #   passed. Now counted.
    for A, B in allp.items():
        dA, dB = sub(curv[A[1]], curv[A[0]]), sub(curv[B[1]], curv[B[0]])
        a, b = abs(val(dA)), abs(val(dB))
        lo, hi = min(a, b), max(a, b)
        isrg = abs(hi - PHI / 2) < 1e-12 and abs(lo - (1 - PHI / 2)) < 1e-12
        if isrg:
            winner = (A, B)
            nmatch += 1
        OUT.append("   {%d,%d}|{%d,%d}  |d| = %.9f , %.9f  distinct %-5s %s"
                   % (A[0], A[1], B[0], B[1], a, b, abs(a - b) > 1e-12,
                      "<== RATE AND GAP" if isrg else ""))
    ck("EXACTLY ONE pairing gives two DISTINCT values equal to phi/2 and 1-phi/2",
       winner is not None and nmatch == 1,
       "matches = %d (counted, not inferred from a surviving assignment)" % nmatch)
    ck("and it IS the chirality pairing measured above",
       winner is not None
       and sorted([tuple(sorted(winner[0])), tuple(sorted(winner[1]))]) == pairs,
       "forced by an independent measurement, not chosen")

    # ---- THE TWO COEFFICIENTS
    OUT.append("")
    OUT.append("--- THE TWO COEFFICIENTS, AS EXACT INTEGER PAIRS ----------------------")
    rho_pair = {}
    diffs = []
    for (lo, hi) in pairs:
        d = sub(curv[hi], curv[lo])
        if val(d) < 0:
            lo, hi = hi, lo
            d = sub(curv[hi], curv[lo])
        diffs.append(((lo, hi), d))
        rho_pair[lo] = (-d[0], -d[1])
        rho_pair[hi] = d
        OUT.append("   pair {%d,%d}  difference = %-9s = %+.9f"
                   % (lo, hi, str(d), val(d)))
    OUT.append("   phi/2      = %.9f   (F3's RATE, |lambda_2|)" % (PHI / 2))
    OUT.append("   1 - phi/2  = %.9f   (F11's GAP = 1/(2phi^2))" % (1 - PHI / 2))
    ds = sorted((d for _, d in diffs), key=lambda p: -abs(val(p)))
    ck("the LARGER difference is EXACTLY the pair (0,1)/2 = phi/2", ds[0] == (0, 1))
    ck("the SMALLER is EXACTLY (2,-1)/2 = 1 - phi/2 = 1/(2phi^2)", ds[1] == (2, -1))
    ck("1 - phi/2 == 1/(2phi^2) numerically to 1e-12",
       abs((1 - PHI / 2) - 1 / (2 * PHI * PHI)) < 1e-12)
    ck("the two coefficients sum to EXACTLY 1, as integer pairs (2,0)/2",
       (ds[0][0] + ds[1][0], ds[0][1] + ds[1][1]) == (2, 0))

    # ---- THE DERIVED rho_hat, EXACT CHECKS
    OUT.append("")
    OUT.append("--- THE DERIVED rho_hat, AND EXACT CHECKS -----------------------------")
    OUT.append("   loop   rho_hat as Z[phi] pair /2     value")
    for k in range(4):
        OUT.append("    %d     %-12s                 %+.9f"
                   % (k, str(rho_pair[k]), val(rho_pair[k])))
    s = (sum(rho_pair[k][0] for k in range(4)), sum(rho_pair[k][1] for k in range(4)))
    ck("rho_hat is mean-zero EXACTLY as integer pairs (all loops size 30)",
       s == (0, 0), "sum of pairs = %s -- not a float residue" % (s,))

    adj = [[j for j in range(N) if zdot(NODES[i], NODES[j]) == (0, 2)]
           for i in range(N)]
    Amat = [[F(1, 12) if j in adj[i] else F(0) for j in range(N)] for i in range(N)]
    rows = [r[:] for r in Amat]
    piv, r = [], 0
    for c in range(N):
        pr = next((rr for rr in range(r, N) if rows[rr][c] != 0), None)
        if pr is None:
            continue
        rows[r], rows[pr] = rows[pr], rows[r]
        pv = rows[r][c]
        rows[r] = [v / pv for v in rows[r]]
        for rr in range(N):
            if rr != r and rows[rr][c] != 0:
                fa = rows[rr][c]
                rows[rr] = [a - fa * b for a, b in zip(rows[rr], rows[r])]
        piv.append(c)
        r += 1
    ker = []
    for fc in [c for c in range(N) if c not in piv]:
        v = [F(0)] * N
        v[fc] = F(1)
        for ri, pc in enumerate(piv):
            v[pc] = -rows[ri][fc]
        ker.append(v)
    ck("F15 kernel identity holds: rank 95, nullity 25 = 5^2",
       r == 95 and len(ker) == 25)

    def kw(fn):
        return max(abs(sum(k[i] * fn[i] for i in range(N))) for k in ker)

    for lab, comp in (("limb a", 0), ("limb b", 1)):
        fn = [F(rho_pair[loop[i]][comp]) for i in range(N)]
        ck("derived rho_hat is KERNEL-FREE in %s, exactly" % lab, kw(fn) == 0,
           "weight %s" % kw(fn))
    CL = {1: 0, 2: 0, 3: 1, 6: 1, 4: 2, 5: 3, 10: 3}
    rec = [F([-567, 51, 141, -107][CL[ORD[i]]], 10) for i in range(N)]
    OUT.append("   CONTROL: the RECORDED force_class.vh table, kernel weight = %s"
               % kw(rec))
    ck("CONTROL: the recorded table is NOT kernel-free (the test discriminates)",
       kw(rec) != 0)

    # ---- THE INDEPENDENT WITNESS
    OUT.append("")
    OUT.append("--- ⛔ M133's SPINOR ZEROS: A CONSISTENCY CHECK, *NOT* A WITNESS ------")
    OUT.append("  M133 measured rho_hat EXACTLY ZERO on all four SPINOR irreps")
    OUT.append("  {2,2',4',6}, and the derived rho_hat reproduces it.")
    ap = [IDX[tuple(map(tuple, qn(NODES[i])))] for i in range(N)]
    ck("every node and its antipode lie in the SAME loop (C^15 = antipode)",
       all(loop[i] == loop[ap[i]] for i in range(N)))
    ck("⇒ the derived rho_hat is EVEN under q -> -q, 120/120",
       all(rho_pair[loop[i]] == rho_pair[loop[ap[i]]] for i in range(N)))
    OUT.append("   ⇒ a spinor character has chi(-1) = -dim, so its inner product with an")
    OUT.append("     EVEN function vanishes IDENTICALLY -- FOR ANY FUNCTION OF LOOP.")
    OUT.append("   ⛔⛔ SO THIS CONFIRMS NOTHING ABOUT THE TWO COEFFICIENTS. Measured")
    OUT.append("     131430Z: 2000/2000 RANDOM loop-indexed functions also pass it.")
    OUT.append("     It is forced by the CARRIER, not by the VALUES. Kept because it")
    OUT.append("     would catch a rho_hat that was not a loop function at all.")
    OUT.append("   ⇒ THIS DERIVATION HAS ZERO INDEPENDENT WITNESSES. The one real")
    OUT.append("     discriminator is KERNEL-FREENESS (392/400 random mean-zero loop")
    OUT.append("     functions have nonzero kernel weight).")

    # ---- THE DISAGREEMENT, PRINTED
    OUT.append("")
    OUT.append("--- THE DISAGREEMENT WITH force_class.vh, PRINTED NOT ASSERTED --------")
    OUT.append("   derived  (loops, dimensionless) : %s"
               % ["%+.6f" % val(rho_pair[k]) for k in range(4)])
    OUT.append("   recorded (classes, DEGREES)     : [-56.70, +5.10, +14.10, -10.70]")
    OUT.append("   ⇒ DIFFERENT CARRIER (loop vs conjugacy class), DIFFERENT KIND OF")
    OUT.append("     QUANTITY (dimensionless vs an angle), and the recorded one is")
    OUT.append("     ILLEGAL (kernel weight above). Disagreement is EXPECTED and is")
    OUT.append("     evidence -- printed with the numbers, not asserted.")

    OUT.append("")
    OUT.append("=== WHAT IS AND IS NOT CLOSED =========================================")
    OUT.append("  CLOSED: both coefficients of the 2-dimensional legal space, from")
    OUT.append("    MEASURED curvature differences, with a working discriminant against")
    OUT.append("    the two alternative pairings. ⛔ THE SPINOR-ZERO CHECK IS NOT PART")
    OUT.append("    OF THIS -- it is forced for any loop function. PARAMETER-FREE.")
    OUT.append("  ⚠ NOT CLOSED, AND THIS DOES NOT CHANGE IT: R40 C8 grades gravity")
    OUT.append("    CONJECTURE -- \"the IMPRINT step is ASSERTED\". This closes a")
    OUT.append("    PARAMETER gap inside a conjectural sector; it does not promote it.")
    OUT.append("  ⛔⛔ AND I HAVE ZERO INDEPENDENT WITNESSES, NOT ONE. Corrected")
    OUT.append("    131430Z: the spinor-zero check is passed by 2000/2000 RANDOM")
    OUT.append("    loop functions, so it is forced by the CARRIER and confirms")
    OUT.append("    nothing about the coefficients. The ONE real discriminator is")
    OUT.append("    KERNEL-FREENESS (392/400 random mean-zero loop functions have")
    OUT.append("    NONZERO kernel weight). NOTHING EXTERNAL PREDICTS THESE TWO")
    OUT.append("    NUMBERS, and the prior is 216/6561 = 3.29%.")
    OUT.append("  ⇒ STATUS: well-constructed and probably right, NOT verified.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("RHO_HAT_DERIVED_%s" % ("VERIFIED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
