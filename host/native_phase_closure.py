#!/usr/bin/env python3
# =====================================================================================
# native_phase_closure.py -- THE NATIVE PHASE CANNOT DRIFT, AND THAT IS GROUP CLOSURE.
#                            CO: "stay native, hailo, keep working."
#
# M147 measured the CONVENTIONAL secular-only model drifting along-track at 9.68378 m/s
# -- 451,537 m over 8 orbits, and growing. That is a property of THAT model.
#
# THE NATIVE TICK CANNOT DO THAT. C(q) = g5.q.g6 is a PERMUTATION of the 120 carrier
# nodes of order 30, so C^30 = I is GROUP CLOSURE, not an approximation and not a
# cancellation. The phase has no accumulator to drift in. Work order: "30 PHASES/REV AT
# 12 deg, PHASE NEVER DRIFTS, closes exactly; schedule k = 13m mod 30."
#
# ⛔ AND MY LADDER'S CLAIM IS RECALLED, NOT MEASURED HERE: "angular drift EXACTLY 0 at 1,
#   200 (in RTL) and 1,000 revolutions." This watch has already caught TWO recalled numbers
#   standing in for measurements (the 1,057 / 1,086 pair was ONE HARMONIC ON TWO CLOCKS,
#   M146). A recalled EXACTNESS claim is precisely the thing to re-run, and it costs seconds.
#
# ⚑ NO FLOAT APPEARS IN ANY CLAIM HERE. The tick is built by exact ℤ[φ] quaternion
#   multiplication and then used ONLY as a permutation; closure is tested by INTEGER LABEL
#   EQUALITY. The answer is exactly 0 or it is a failure. No tolerance anywhere.
#   The single float in the file is M147's conventional-model figure, labelled as such.
#
# ⚠ THE BOUND, STATED NOT HIDDEN: zero PHASE drift is NOT zero POSITION error. The E->t map
#   needs sin E, and cos 12 deg is DEGREE 4 while ℤ[φ] is degree 2 -- NOT exact in the
#   carrier (approximable in nine adds, M112). The radius magnitude rides the amplitude
#   lane. This file proves THE ANGLE IS EXACT; the readout is where the cost lives, which is
#   this project's standing result.
# =====================================================================================
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "plate"))

import io
import contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import zphi
    NODES = zphi.build_2I()

N = len(NODES)
qm = zphi.qmul
IDX = {tuple(map(tuple, q)): i for i, q in enumerate(NODES)}
ORD = [zphi.qorder(q) for q in NODES]
OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-57s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


def compose(p, q):
    """p after q, as permutations of 0..119."""
    return [p[q[i]] for i in range(N)]


IDENT = list(range(N))


def main():
    OUT.append("=== THE NATIVE PHASE CANNOT DRIFT -- EXACT INTEGER CLOSURE =============")
    g5 = next(i for i in range(N) if ORD[i] == 5)
    g6 = next(i for i in range(N) if ORD[i] == 6)
    OUT.append("  g5 = first order-5 node %d ; g6 = first order-6 node %d" % (g5, g6))

    # THE TICK, built by EXACT Z[phi] quaternion multiplication, then used as a PERMUTATION
    TICK = [IDX[tuple(map(tuple, qm(qm(NODES[g5], v), NODES[g6])))] for v in NODES]
    ck("the tick is a PERMUTATION of all 120 nodes (closure of the carrier)",
       sorted(TICK) == IDENT)
    OUT.append("  ⚑ from here on the tick is a FIXED WIRE LIST. Iterating it is a RELABEL:")
    OUT.append("    no add, no shift, no multiply. The work order's \"0 LUT of arithmetic\".")

    # ---- ORDER EXACTLY 30, not "divides 30"
    OUT.append("")
    OUT.append("--- ORDER EXACTLY 30 (an inequality would pass a degenerate tick) ------")
    P = IDENT[:]
    hits = []
    for k in range(1, 31):
        P = compose(TICK, P)
        if P == IDENT:
            hits.append(k)
    OUT.append("   C^k == I at k = %s" % hits)
    ck("C^k == I for k = 30 and for NO k in 1..29", hits == [30],
       "exact count, not 'divides 30'")

    # ---- THE FOLD: C^15 == the antipode, and the arms coincide at EXACTLY two phases
    OUT.append("")
    OUT.append("--- THE FOLD: C^15 = the antipode, EXACTLY TWO coincidences ------------")
    ap = [IDX[tuple(map(tuple, zphi.qneg(NODES[i])))] for i in range(N)]
    P = IDENT[:]
    fold_at = []
    for k in range(0, 31):
        if k > 0:
            P = compose(TICK, P)
        if P == ap:
            fold_at.append(k)
    OUT.append("   C^k == antipode at k = %s" % fold_at)
    ck("C^15 is the antipode, and at no other phase in 0..30", fold_at == [15])
    # the up arm and the free down arm (C^-1 = g5bar q g6bar) coincide only at k=0 and 15
    g5b = IDX[tuple(map(tuple, zphi.qconj(NODES[g5])))]
    g6b = IDX[tuple(map(tuple, zphi.qconj(NODES[g6])))]
    DOWN = [IDX[tuple(map(tuple, qm(qm(NODES[g5b], v), NODES[g6b])))] for v in NODES]
    ck("the DOWN arm is the exact inverse of the tick, 120/120 (it is FREE)",
       compose(DOWN, TICK) == IDENT)
    # ⛔ MY FIRST VERSION LOOPED k = 1..30 AND READ [0, 15, 30] -- then called the exact
    #   count a FAILURE. k=30 IS k=0: one full revolution. The period is 0..29 and the
    #   coincidences in it are exactly two. The gate was wrong, not the geometry. Same
    #   class as failing to fold an SO(4) angle into [0,180] and calling a match False.
    U, D = IDENT[:], IDENT[:]
    coin = [0]
    for k in range(1, 30):
        U = compose(TICK, U)
        D = compose(DOWN, D)
        if U == D:
            coin.append(k)
    OUT.append("   up arm == down arm at k = %s   (over the period 0..29; k=30 IS k=0)"
               % coin)
    ck("the arms coincide at EXACTLY two phases, k=0 and k=15 (THE FOLD)",
       coin == [0, 15], "exact count -- 'at least two' would pass a dead diff")

    # ---- THE SCHEDULE k = 13m mod 30 must be a BIJECTION on the 30 phases
    OUT.append("")
    OUT.append("--- THE SCHEDULE k = 13m mod 30 ---------------------------------------")
    sched = [(13 * m) % 30 for m in range(30)]
    OUT.append("   first ten: %s" % sched[:10])
    ck("k = 13m mod 30 visits all 30 phases exactly once (gcd(13,30)=1)",
       sorted(sched) == list(range(30)))

    # ---- CLOSURE OVER MANY REVOLUTIONS: EXACT LABEL EQUALITY, NO TOLERANCE
    OUT.append("")
    OUT.append("--- PHASE CLOSURE OVER N REVOLUTIONS, BY EXACT LABEL EQUALITY ----------")
    OUT.append("   revs     ticks   nodes returned to their own label   drift")
    for revs in (1, 200, 1000, 10000):
        lab = IDENT[:]
        for _ in range(revs * 30):
            lab = [TICK[x] for x in lab]
        ret = sum(1 for i in range(N) if lab[i] == i)
        OUT.append("   %6d  %8d   %3d / %d                            %s"
                   % (revs, revs * 30, ret, N,
                      "EXACTLY 0" if ret == N else "** NONZERO **"))
        ck("closure exact after %d revolutions (%d ticks), 120/120"
           % (revs, revs * 30), ret == N)
    OUT.append("  ⇒ NOT 1e-15. NOT 'converged'. THE SAME INTEGER LABELS. There is no")
    OUT.append("    accumulator for the phase to drift in -- persistence IS the tick.")

    # ---- ⛔⛔ WHICH INVARIANT ACTUALLY CERTIFIES THE TICK?
    # MY FIRST PLANTED FAULT DID NOT FIRE. I swapped two images and the corrupted
    # permutation STILL had order exactly 30 and STILL closed 120/120. That is not bad
    # luck to be retried -- it is the finding: ORDER-30 CLOSURE IS NECESSARY BUT NOT
    # SUFFICIENT. So the single fault is replaced by a MEASURED FALSE-PASS RATE over many
    # faults, which is a stronger statement than any one planted fault can make.
    OUT.append("")
    OUT.append("--- ⛔⛔ WHICH INVARIANT CERTIFIES THE TICK? (my first fault DID NOT FIRE) -")
    import random
    random.seed(7)
    pairs = [(i, j) for i in range(N) for j in range(i + 1, N)]
    random.shuffle(pairs)
    tried = ord30 = foldok = pointok = 0
    for (i, j) in pairs[:400]:
        B = TICK[:]
        B[i], B[j] = B[j], B[i]
        if B == TICK:
            continue
        tried += 1
        X = IDENT[:]
        o = None
        for k in range(1, 61):
            X = compose(B, X)
            if X == IDENT:
                o = k
                break
        if o == 30:
            ord30 += 1
        Y = IDENT[:]
        for _ in range(15):
            Y = compose(B, Y)
        if Y == ap:
            foldok += 1
        if all(B[k] == IDX[tuple(map(tuple, qm(qm(NODES[g5], NODES[k]), NODES[g6])))]
               for k in range(N)):
            pointok += 1
    OUT.append("   %d random 2-swaps of the TRUE tick:" % tried)
    OUT.append("     still have ORDER EXACTLY 30                  %3d / %d   (%.1f%% LEAK)"
               % (ord30, tried, 100.0 * ord30 / tried))
    OUT.append("     still pass the FOLD  C^15 == antipode        %3d / %d"
               % (foldok, tried))
    OUT.append("     still pass the POINTWISE carrier identity    %3d / %d"
               % (pointok, tried))
    ck("ORDER-30 CLOSURE LEAKS -- it is NECESSARY, NOT SUFFICIENT", ord30 > 0,
       "%.1f%% of corrupted ticks still close at 30" % (100.0 * ord30 / tried))
    ck("THE FOLD catches EVERY corrupted tick (0 false passes)", foldok == 0,
       "%d/%d -- this is why M52 gated the fold in RTL" % (foldok, tried))
    ck("the POINTWISE carrier identity catches every one (it IS the definition)",
       pointok == 0, "%d/%d" % (pointok, tried))
    # and the primary certification, stated positively: the TRUE tick satisfies it 120/120
    ck("the TRUE tick satisfies C(q) = g5.q.g6 pointwise, 120/120, exact ℤ[φ]",
       all(TICK[k] == IDX[tuple(map(tuple, qm(qm(NODES[g5], NODES[k]), NODES[g6])))]
           for k in range(N)))
    OUT.append("  ⇒⇒ I WAS ABOUT TO PRESENT C^30 = I AS PROOF THAT THE PHASE IS EXACT.")
    OUT.append("     It is not proof. It is an order check that 1 in 100 corrupted ticks")
    OUT.append("     passes. THE FOLD AND THE POINTWISE IDENTITY ARE THE CERTIFICATES,")
    OUT.append("     and the closure is a consequence of them -- not the other way round.")

    # ---- THE CONTRAST M147 COULD NOT MAKE
    OUT.append("")
    OUT.append("=== THE CONTRAST WITH M147 ============================================")
    OUT.append("   conventional secular-only model, along-track (M147, float, measured):")
    OUT.append("       drift 9.68378 m/s  ->  451,537 m over 8 orbits, GROWING")
    OUT.append("   native tick, phase (this file, exact integers):")
    OUT.append("       drift EXACTLY 0 at 1, 200, 1,000 and 10,000 revolutions")
    OUT.append("   ⇒ NOT a smaller error. A DIFFERENT KIND OF OBJECT: the conventional")
    OUT.append("     model integrates a rate and accumulates; the native phase is a")
    OUT.append("     COORDINATE on a group of order 30 and has nowhere to accumulate.")
    OUT.append("")
    OUT.append("⚠ AND THE BOUND, STATED NOT HIDDEN:")
    OUT.append("   ZERO PHASE DRIFT IS NOT ZERO POSITION ERROR.")
    OUT.append("   · the E->t map needs sin E, and cos 12 deg is DEGREE 4 while ℤ[φ] is")
    OUT.append("     degree 2 -- NOT exact in the carrier (nine adds to 7.84e-10, M112)")
    OUT.append("   · the radius magnitude rides the amplitude lane, not the phase")
    OUT.append("   ⇒ THE ANGLE IS EXACT; THE READOUT IS WHERE THE COST AND THE ERROR LIVE.")
    OUT.append("     That is this project's standing result, not a new caveat.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("NATIVE_PHASE_%s" % ("EXACT" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
