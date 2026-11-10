#!/usr/bin/env python3
# =====================================================================================
# c7_sag_iteration.py -- IS R40 C7's SOURCE HOLONOMIC?
#
# Work order 081200Z item 1: DERIVE, do not FIT. Pointed at the one non-nativity I
# flagged in R40 myself, in r40_force_law.py's own words:
#
#     "⚠ AND ONE NON-NATIVITY I AM FLAGGING RATHER THAN DRESSING UP: C7 is a GLOBAL
#      LINEAR SOLVE, (I - P + Pi)^-1 over 120 nodes. That is not holonomic."
#
# A 120x120 inverse needs every node's value at once. That is the address-decoding
# error in a different coat, and it cost 92.9% of a chip the last time.
#
# THE HYPOTHESIS, FROM THE FIELD EQUATIONS' OWN RATE:
#   x is mean-zero, so Pi.x = 0 and the equation collapses to (I - P) x = e - u, hence
#
#       x = SUM_{k>=0} P^k (e - u)
#
#   -- A GEOMETRIC SERIES IN THE WALK, converging at F3's |lambda_2| = phi/2.
#   That is the SAME mechanism as C2's G_nat = kappa/(1 - phi/2). If it holds, then the
#   coupling and the source are the same kind of object: integrated persistence.
#
# AND IF P IS A CAYLEY OPERATOR the iteration is native in the tick's own cost model:
#   P = (1/12) SUM_{s in S} R(s) over the 12-element nearest shell, each R(s) a FIXED
#   WIRE PERMUTATION. Twelve wire shuffles and twelve adds -- no inverse, no index.
#   ⛔ THAT IS TESTED HERE, NOT ASSUMED. If adj is not a right-Cayley graph, the
#     iteration is still a solve and this file says so.
#
# ⛔ NO MASS, NO ENERGY, NO COUPLING. Exact rationals and integers only.
# ⛔ NO numpy, NO scipy -- CO: "dont import shortcuts ... find the translation in our
#   concept." fractions.Fraction is EXACT INTEGER ARITHMETIC, the opposite of a
#   shortcut, and the iteration is ALSO run in pure integers scaled by 12^n to prove
#   the hardware form needs no divider.
# =====================================================================================
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "plate"))
sys.path.insert(0, HERE)

import io
import contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import zphi
    NODES = zphi.build_2I()

N = len(NODES)
OUT = []
GATES = []
PHI = 1.6180339887498949


def ck(label, value):
    """Record a gate. value MUST be computed from a measurement.
    ⛔ Three times I have written ck(label, True) and printed a conclusion past a
      failing gate. The exit code is the AND of this list and nothing else."""
    GATES.append((label, bool(value)))
    OUT.append("  %-62s %s" % (label, "PASS" if value else "**FAIL**"))
    return bool(value)


# ---------------------------------------------------------------------------
# phi exactly, as a pair over Z: a + b.phi, phi^2 = phi + 1. The carrier.
# ---------------------------------------------------------------------------
def zadd(p, q):
    return (p[0] + q[0], p[1] + q[1])


def zmul(p, q):
    a, b = p
    c, d = q
    return (a * c + b * d, a * d + b * c + b * d)


def dot_pair(p, q):
    """4.<p,q> as an EXACT Z[phi] pair, for two quaternions stored as
    numerator-over-2 limb pairs (the 4 is the two /2 denominators)."""
    s = (0, 0)
    for i in range(4):
        s = zadd(s, zmul(p[i], q[i]))
    return s


def main():
    OUT.append("=== C7 SAG PROFILE: SOLVE vs ITERATION ===================================")
    OUT.append("")

    # -----------------------------------------------------------------------
    # 1. THE EDGE GRAPH, IN INTEGERS.
    # -----------------------------------------------------------------------
    self_dot = dot_pair(NODES[0], NODES[0])
    shells = {}
    for j in range(N):
        shells.setdefault(dot_pair(NODES[0], NODES[j]), []).append(j)

    ordered = sorted(shells, key=lambda z: z[0] + z[1] * PHI, reverse=True)
    nn_key, second_key = ordered[1], ordered[2]
    OUT.append("  self 4<q,q>          = %s   (= 4, unit quaternions)" % (self_dot,))
    OUT.append("  nearest shell 4<p,q> = %s   size %d" % (nn_key, len(shells[nn_key])))
    OUT.append("  second shell  4<p,q> = %s   size %d"
               % (second_key, len(shells[second_key])))
    ck("self-dot is exactly (4,0)", self_dot == (4, 0))
    ck("nearest shell 4<p,q> == (0,2), i.e. <p,q> = phi/2 EXACTLY", nn_key == (0, 2))
    ck("nearest shell has exactly 12 members (valence 12)", len(shells[nn_key]) == 12)

    adj = [[j for j in range(N) if dot_pair(NODES[i], NODES[j]) == nn_key]
           for i in range(N)]
    ck("every node has valence exactly 12", all(len(a) == 12 for a in adj))
    ck("adjacency symmetric over all 120x12",
       all(i in adj[j] for i in range(N) for j in adj[i]))

    # -----------------------------------------------------------------------
    # 2. ⛔ IS THE HOP A WIRE? The Cayley test. TESTED, NOT ASSUMED.
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- IS THE HOP A WIRE? the Cayley test -----------------------------------")
    idx = {tuple(map(tuple, q)): i for i, q in enumerate(NODES)}
    e0 = next(i for i in range(N) if zphi.qorder(NODES[i]) == 1)
    S = adj[e0]
    OUT.append("  identity is node %d ; S = its 12 neighbours" % e0)

    perms, cayley_hits = [], 0
    for s in S:
        p = [idx[tuple(map(tuple, zphi.qmul(NODES[i], NODES[s])))] for i in range(N)]
        perms.append(p)
        if sorted(p) == list(range(N)):
            cayley_hits += 1
    ck("each of the 12 right-translations R(s) permutes all 120", cayley_hits == 12)

    cayley_rows = sum(1 for i in range(N)
                      if sorted(pp[i] for pp in perms) == sorted(adj[i]))
    OUT.append("  adj[i] == { i.s : s in S } for %d of %d nodes" % (cayley_rows, N))
    ck("THE EDGE GRAPH IS A RIGHT-CAYLEY GRAPH, 120/120", cayley_rows == N)
    OUT.append("  ⇒ P = (1/12) SUM_s R(s): TWELVE FIXED WIRE PERMUTATIONS, TWELVE ADDS.")
    OUT.append("    The tick's own cost model. No inverse, no index, no table.")

    # -----------------------------------------------------------------------
    # 3. POSITIVE CONTROL: the global solve, in EXACT RATIONALS.
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- POSITIVE CONTROL: the global solve, EXACT RATIONALS -------------------")
    u = F(1, N)
    A = [[F(0)] * (N + 1) for _ in range(N)]
    for i in range(N):
        for j in range(N):
            A[i][j] += u                       # Pi = 1.u^T
        A[i][i] += F(1)
        for j in adj[i]:
            A[i][j] -= F(1, 12)
        A[i][N] = (F(1) if i == 0 else F(0)) - u

    for c in range(N):
        p = next(r for r in range(c, N) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for r in range(N):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    x_solve = [A[r][N] for r in range(N)]

    ap = idx[tuple(map(tuple, zphi.qneg(NODES[0])))]
    OUT.append("  defect   x[0]  = %-12s = %+.6f   R40 states +1.174921"
               % (x_solve[0], float(x_solve[0])))
    OUT.append("  antipode x[ap] = %-12s = %+.6f   R40 states -0.094921"
               % (x_solve[ap], float(x_solve[ap])))
    ck("solve reproduces R40's printed defect  +1.174921",
       abs(float(x_solve[0]) - 1.174921) < 1e-6)
    ck("solve reproduces R40's printed antipode -0.094921",
       abs(float(x_solve[ap]) + 0.094921) < 1e-6)
    ck("solve is mean-zero EXACTLY in rationals (sum == 0, not ~0)", sum(x_solve) == 0)
    OUT.append("  ⚑ The sum is EXACTLY 0 as a rational. My reported 5.77e-15 was a FLOAT")
    OUT.append("    RESIDUE, not a property of C7 -- M133's two kinds of zero, again.")

    # -----------------------------------------------------------------------
    # 4. ⛔⛔ THE ZERO CONTROL. Known in closed form: x == 0.
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- ZERO CONTROL: no defect, answer known EXACTLY ------------------------")
    z = [F(0)] * N
    for _ in range(40):
        z = [sum((z[j] for j in adj[i]), F(0)) / 12 for i in range(N)]
    ck("e-u = 0  ⇒  every iterate EXACTLY 0 after 40 hops", all(v == 0 for v in z))
    OUT.append("  ⇒ the iteration has no source but the one I put in it.")

    # -----------------------------------------------------------------------
    # 5. THE ITERATION. x_{n+1} = P x_n + (e - u).
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- THE ITERATION: x_{n+1} = P x_n + (e - u), ONE HOP PER TICK ------------")
    # ⚑ THE BURN-IN IS DERIVED, NOT TUNED. The two slowest non-trivial modes are
    #   |lambda_2|/12 = phi/2 and |lambda_3|/12 = phi/3, so the transient pollutes the
    #   measured ratio as (phi/3 ÷ phi/2)^n = (2/3)^n -- THE phi CANCELS, the
    #   contamination rate is the RATIONAL 2/3. For 1e-6 that needs
    #   ceil(log(1e-6)/log(2/3)) = 35 hops. First reported, then gated.
    BURN = 35
    b = [(F(1) if i == 0 else F(0)) - u for i in range(N)]
    x = [F(0)] * N
    ladder, prev, monotone = [], None, True
    locked, eligible = 0, 0
    for n in range(1, 121):
        x = [sum((x[j] for j in adj[i]), F(0)) / 12 + b[i] for i in range(N)]
        dev = max(abs(x[i] - x_solve[i]) for i in range(N))
        fdev = float(dev)
        ratio = (fdev / float(prev)) if (prev is not None and prev != 0) else None
        if prev is not None and fdev > float(prev):
            monotone = False
        if ratio is not None and n >= BURN:
            eligible += 1
            if abs(ratio - PHI / 2) < 1e-6:
                locked += 1
        if n <= 6 or n % 20 == 0:
            ladder.append((n, fdev, ratio))
        prev = dev
    OUT.append("   n   max|x_n - x_solve|   ratio to previous")
    for n, d, r in ladder:
        OUT.append("  %3d   %.6e         %s" % (n, d, "--" if r is None else "%.9f" % r))
    OUT.append("  predicted contraction = |lambda_2| = phi/2 = %.9f" % (PHI / 2))
    OUT.append("    (F3's rate, NAMED BEFORE THE MEASUREMENT, not read off the curve)")
    OUT.append("  ⚑ transient contamination falls as (phi/3 ÷ phi/2)^n = (2/3)^n -- THE phi")
    OUT.append("    CANCELS, so the burn-in is the RATIONAL 2/3 and 1e-6 needs n >= %d."
               % BURN)
    OUT.append("  ratio == phi/2 to 6 digits on %d of %d eligible iterates (n >= %d)"
               % (locked, eligible, BURN))
    ck("convergence is MONOTONE (a V-shape is a bug, not a result)", monotone)
    ck("ratio == phi/2 for EVERY iterate past the DERIVED burn-in (exact count)",
       locked == eligible and eligible > 0)
    ck("after 120 hops the iterate matches the solve to < 1e-9",
       max(abs(float(x[i] - x_solve[i])) for i in range(N)) < 1e-9)
    OUT.append("  ⇒⇒ THE SAG PROFILE IS SUM_k P^k (e-u): A GEOMETRIC SERIES IN THE WALK,")
    OUT.append("     CONTRACTING AT phi/2 -- THE SAME MECHANISM AS C2's 1/(1-phi/2).")
    OUT.append("     THE COUPLING AND THE SOURCE ARE BOTH INTEGRATED PERSISTENCE.")

    # -----------------------------------------------------------------------
    # 6. PURE-INTEGER FORM: no divider anywhere.
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- THE HARDWARE FORM: PURE INTEGERS, NO DIVIDER -------------------------")
    HOPS = 24
    # y_n := 12^n . N . x_n is an INTEGER vector, since
    #   12^(n+1).N.x_(n+1) = SUM_j y_n[j] + 12^(n+1).N.b
    # ⛔ MY FIRST VERSION SCALED THE SOURCE BY 12^n INSTEAD OF 12^(n+1) AND THE
    #   EXACTNESS GATE CAUGHT IT. One factor of 12 -- invisible to any float check,
    #   which is the whole argument for doing this in integers.
    srcN = [N * (1 if i == 0 else 0) - 1 for i in range(N)]       # N.(e - u), integers
    y, pw = [0] * N, 1
    for _ in range(HOPS):
        pw *= 12
        y = [sum(y[j] for j in adj[i]) + pw * srcN[i] for i in range(N)]
    allint = all(isinstance(v, int) for v in y)
    x_int = [F(y[i], pw * N) for i in range(N)]
    xr = [F(0)] * N
    for _ in range(HOPS):
        xr = [sum((xr[j] for j in adj[i]), F(0)) / 12 + b[i] for i in range(N)]
    ck("integer iterate stays INTEGER for 24 hops (no divider)", allint)
    ck("integer form == rational form EXACTLY at hop 24, 120/120", x_int == xr)
    OUT.append("  ⇒ 12 wire permutations + 12 adds per hop; the /12 is a SCALE CHOICE")
    OUT.append("    carried in the exponent, never an operation performed.")

    # -----------------------------------------------------------------------
    # 7. LINEARITY in the defect.
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- LINEARITY IN THE DEFECT ----------------------------------------------")

    def run(src, steps=90):
        v = [F(0)] * N
        for _ in range(steps):
            v = [sum((v[j] for j in adj[i]), F(0)) / 12 + src[i] for i in range(N)]
        return v

    b1 = b
    b2 = [(F(1) if i == ap else F(0)) - u for i in range(N)]
    r1, r2 = run(b1), run(b2)
    rs = run([b1[i] + 3 * b2[i] for i in range(N)])
    ck("superposition EXACT: run(b1+3.b2) == run(b1)+3.run(b2), 120/120",
       all(rs[i] == r1[i] + 3 * r2[i] for i in range(N)))

    # -----------------------------------------------------------------------
    # 8. PLANTED FAULTS. Both MUST fire.
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- PLANTED FAULTS ------------------------------------------------------")
    adj2 = [[j for j in range(N) if dot_pair(NODES[i], NODES[j]) == second_key]
            for i in range(N)]
    deg2 = len(adj2[0])
    v2 = [F(0)] * N
    for _ in range(90):
        v2 = [sum((v2[j] for j in adj2[i]), F(0)) / deg2 + b[i] for i in range(N)]
    hit_a = abs(float(v2[0]) - 1.174921) < 1e-6
    OUT.append("  (a) WRONG SHELL (size %d, 4<p,q> = %s): defect reads %+.6f  %s"
               % (deg2, second_key, float(v2[0]),
                  "*** DID NOT FIRE ***" if hit_a else "FIRES"))
    ck("fault (a) the WRONG SHELL fires", not hit_a)

    # ⛔ MY FIRST GATE DEMANDED "growth > 0.9 per 30 hops" -- AN INVENTED THRESHOLD, and
    #   it read FAIL on a divergence that is in fact EXACT: P is symmetric on a regular
    #   graph so it PRESERVES the mean, hence mean(w_n) = n/N with no remainder. The
    #   closed form is stronger than the threshold I made up. Gate on the closed form.
    be = [F(1) if i == 0 else F(0) for i in range(N)]
    w, mags, exact_form = [F(0)] * N, [], 0
    for n in range(1, 121):
        w = [sum((w[j] for j in adj[i]), F(0)) / 12 + be[i] for i in range(N)]
        m = sum(w, F(0)) / N
        if m == F(n, N):
            exact_form += 1
        if n in (30, 60, 90, 120):
            mags.append((n, m))
    OUT.append("  (b) NO MEAN-SUBTRACTION, mean of iterate: %s"
               % ", ".join("n=%d: %s" % (n, m) for n, m in mags))
    strict = all(mags[k + 1][1] > mags[k][1] for k in range(len(mags) - 1))
    OUT.append("      mean(w_n) == n/N EXACTLY on %d of 120 hops -- P preserves the mean,"
               % exact_form)
    OUT.append("      so the trivial component ACCUMULATES WITHOUT BOUND, linearly, forever.")
    OUT.append("      %s" % ("FIRES" if (exact_form == 120 and strict)
                             else "*** DID NOT FIRE ***"))
    ck("fault (b) NO MEAN-SUBTRACTION: mean == n/N exactly, 120/120, strictly rising",
       exact_form == 120 and strict)
    OUT.append("  ⚑ (b) IS THE PHYSICS, not merely a control: tau_1 = inf means the")
    OUT.append("    trivial mode NEVER decays, so a source with a net component cannot")
    OUT.append("    reach a stationary state AT ALL. THAT is why C7 subtracts the mean --")
    OUT.append("    and the divergence is not merely unbounded, it is EXACTLY n/N.")

    # -----------------------------------------------------------------------
    # 9. R40's OTHER PRINTED VALUES, from the ITERATE.
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- R40's OTHER PRINTED VALUES ------------------------------------------")
    # ⛔ MY FIRST VERSION GATED THE *ITERATE* ON EXACT RATIONAL EQUALITY TO -1 AND FAILED
    #   ITS OWN GATE -- a category error I made, not a defect in C7: a finite iterate is
    #   an APPROXIMANT, so of course its class sum is a 95-digit fraction near -1. The
    #   EXACT values are properties of the LIMIT. So: exact values from the solve, and
    #   the iterate is gated on CONVERGING TO THEM, which is the honest pair of claims.
    ORD = [zphi.qorder(q) for q in NODES]
    cls_nodes = {}
    for i in range(N):
        cls_nodes.setdefault(ORD[i], []).append(i)
    xi = run(b1, 200)
    OUT.append("  order : count : EXACT sum over the class (from the solve) : iterate err")
    sums = {}
    for o in sorted(cls_nodes):
        s = sum((x_solve[i] for i in cls_nodes[o]), F(0))
        si = sum((xi[i] for i in cls_nodes[o]), F(0))
        sums[o] = s
        OUT.append("   %4d :  %4d : %-14s : %.3e"
                   % (o, len(cls_nodes[o]), s, abs(float(si - s))))
    # ⛔ MY GATE SAID "every class sum's denominator divides 90" AND IT READ FAIL.
    #   R40 prints -127/90, +73/90 and -3/5, and I generalised THREE STATED VALUES TO
    #   ALL SEVEN CLASSES -- the SAME over-reading as C5, where I tested a Galois-pair
    #   law as universal and reported 4/8. The measurement is the correction: the
    #   common denominator is 3150 = 2.3^2.5^2.7, and only the order-3/6 walls land on
    #   90. Gate R40's ACTUAL claims, one at a time; report the rest as structure.
    ck("WALL (order 3) is EXACTLY -127/90, as R40 states", sums[3] == F(-127, 90))
    ck("WALL (order 6) is EXACTLY +73/90, as R40 states", sums[6] == F(73, 90))
    ck("WALL PAIR sums to EXACTLY -3/5, as R40 states", sums[3] + sums[6] == F(-3, 5))
    ck("Clifford class (order 4) sum is EXACTLY -1 as a rational", sums[4] == F(-1))
    ck("all seven class sums total EXACTLY 0 (mean-subtraction, in rationals)",
       sum(sums.values(), F(0)) == 0)
    from math import gcd
    den = 1
    for s in sums.values():
        den = den * s.denominator // gcd(den, s.denominator)
    OUT.append("  ⚑ COMMON DENOMINATOR OF ALL SEVEN CLASS SUMS = %d" % den)
    OUT.append("    = 2.3^2.5^2.7 -- so the order-3/6 WALLS are the only classes on /90,")
    OUT.append("    and a 7 enters through the order-5/10 classes (/1050). R40 printed the")
    OUT.append("    two that are on /90; I generalised that to all seven and was wrong.")
    ck("common denominator is exactly 3150 = 2.3^2.5^2.7", den == 3150)
    ck("the ITERATE reproduces every exact class sum to < 1e-9, all classes",
       all(abs(float(sum((xi[i] for i in cls_nodes[o]), F(0)) - sums[o])) < 1e-9
           for o in cls_nodes))

    OUT.append("")
    OUT.append("=== WHAT THIS DISPROVES =================================================")
    OUT.append("  MY OWN CAVEAT: \"C7 is a GLOBAL LINEAR SOLVE, not holonomic.\"")
    OUT.append("  ⇒ THE SOLVE IS AN OPTIMISATION, NOT THE DEFINITION. The source is")
    OUT.append("    SUM_k P^k (e-u): twelve wire permutations and twelve adds per hop,")
    OUT.append("    contracting at phi/2, landing on the same EXACT RATIONALS.")
    OUT.append("  ⇒ THE INVERSE WAS NEVER IN THE PHYSICS. IT WAS IN MY METHOD.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("C7_ITERATION_%s" % ("VERIFIED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
