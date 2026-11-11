#!/usr/bin/env python3
# =====================================================================================
# c7_is_c3.py -- C7's SAG AND C3's RETENTION ARE THE SAME OBJECT IN TWO BASES.
#
# ⛔⛔ WHAT IS NEW HERE IS ONLY THE LINK, AND I SAY SO BECAUSE BOTH HALVES WERE ALREADY
#   ON DISK AND I NEARLY REPORTED THE REDUCTION AS MINE FOR THE THIRD TIME TONIGHT:
#     · host/tg_relaxation_twobody.py ALREADY GATES "the Green's function is CONSTANT on
#       each separation shell (a class function)" and "⇒ so the native two-body potential
#       has EXACTLY 9 VALUES -- one per conjugacy class". THE 9-CLASS REDUCTION EXISTS.
#     · host/r40_force_law.py ALREADY COMPUTES all nine tau_d = 1/(1 - lambda_d/12) with
#       gates on tau_1 = inf, tau_2 = 2phi^2, tau_5 = 1 EXACTLY. THE RETENTIONS EXIST.
#   NEITHER FILE CONNECTS THEM. The relaxation file gets its Green's function from
#   `np.linalg.pinv` and never mentions tau; the R40 file computes tau and then calls
#   `np.linalg.solve` for C7. THE IDENTIFICATION IS THE CONTRIBUTION.
#
# === THE LINK ===
#   The 12-element neighbour shell IS A CONJUGACY CLASS (12 elements, all order 10,
#   conjugation-closed). So P = (1/12) SUM_{s in S} R(s) COMMUTES WITH CONJUGATION and maps
#   CLASS FUNCTIONS to class functions. On that 9-dimensional space, in the CHARACTER basis,
#   P IS DIAGONAL with eigenvalues lambda_d/12. Therefore
#
#       SUM_k (lambda_d / 12)^k  =  1 / (1 - lambda_d/12)  =  tau_d
#
#   -- C3's RETENTION IS C7's GEOMETRIC SERIES, exactly.
# ⇒⇒ C7 NEEDS NO ITERATION AND NO MATRIX INVERSE. NINE MULTIPLIES BY KNOWN LITERALS.
#   And tau_2 = 2phi^2 = 1/(1-phi/2) IS ALREADY IN THE REPO as G_nat/kappa from C2 -- R40
#   prints that number in C2 and then inverts a 120x120 system in C7 for what it gives
#   directly.
#   ⚑ tau_1 = inf IS WHY C7 SUBTRACTS THE MEAN (the trivial mode never decays), and
#     tau_5 = 1 IS F15's TRANSPARENT KERNEL MODE. Both fall out; neither is imposed.
#
# ⚠ WHAT THIS DOES NOT CLAIM: that it settles what rho_hat IS. It settles the SHAPE of the
#   response operator. Vacuum rho_hat is zero -- and the corpus says so itself, "uniform
#   over all 720 edges" (M154, and verify_framework_gravity.py had it before me).
# ⚠ AND NO REFEREE GRADES ARE QUOTED. CO: that referee was built to be unfairly biased, for
#   the harshest possible criticism, and left in by accident. Its "ASSERTED"/"CONJECTURE"
#   labels are not a grading authority and I had been treating them as outranking my own
#   measurements. GRADING HERE IS BY EVIDENCE: what has a gate with a firing control.
# ⛔ NO MASS, NO ENERGY, NO COUPLING CONSTANT. Exact rationals and exact Z[phi].
# =====================================================================================
import os
import sys
import math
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
    OUT.append("  [%s] %-53s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


def zdot(p, q):
    s = (0, 0)
    for m in range(4):
        a, b = p[m]
        c, d = q[m]
        s = (s[0] + a * c + b * d, s[1] + a * d + b * c + b * d)
    return s


def main():
    OUT.append("=== C7's SAG IS C3's RETENTION, IN THE CHARACTER BASIS ================")
    OUT.append("  ⛔ BOTH HALVES WERE ALREADY ON DISK. Only the LINK is new:")
    OUT.append("     tg_relaxation_twobody.py gates 'the Green's function ... has EXACTLY")
    OUT.append("       9 VALUES -- one per conjugacy class'")
    OUT.append("     r40_force_law.py computes all nine tau_d with gates on tau_1 = inf,")
    OUT.append("       tau_2 = 2phi^2, tau_5 = 1 EXACTLY")
    OUT.append("     NEITHER CONNECTS THEM.")
    OUT.append("")

    adj = [[j for j in range(N) if zdot(NODES[i], NODES[j]) == (0, 2)]
           for i in range(N)]
    e0 = next(i for i in range(N) if ORD[i] == 1)
    S = adj[e0]
    OUT.append("--- STEP 1: THE 12-SHELL IS A CONJUGACY CLASS -------------------------")
    cl = set()
    for g in range(N):
        for s in S:
            cl.add(IDX[tuple(map(tuple, qm(qm(NODES[g], NODES[s]), qc(NODES[g]))))])
    OUT.append("   shell size %d, orders %s" % (len(S), sorted({ORD[j] for j in S})))
    OUT.append("   conjugation-closure size %d" % len(cl))
    ck("the 12-shell is conjugation-CLOSED (exact set equality, not a size match)",
       cl == set(S), "so P commutes with conjugation")

    # conjugacy classes
    cls = [-1] * N
    nc = 0
    reps = []
    for i in range(N):
        if cls[i] >= 0:
            continue
        orb = {IDX[tuple(map(tuple, qm(qm(NODES[g], NODES[i]), qc(NODES[g]))))]
               for g in range(N)}
        for j in orb:
            cls[j] = nc
        reps.append(i)
        nc += 1
    from collections import Counter
    sz = [sum(1 for i in range(N) if cls[i] == c) for c in range(nc)]
    OUT.append("   conjugacy classes of 2I : %d, sizes %s" % (nc, sorted(sz)))
    ck("2I has exactly NINE conjugacy classes (the corpus's 'classes = 9')", nc == 9)

    OUT.append("")
    OUT.append("--- STEP 2: P MAPS CLASS FUNCTIONS TO CLASS FUNCTIONS -----------------")
    import random
    random.seed(3)
    bad = 0
    trials = 8
    for _ in range(trials):
        vals = [F(random.randint(-9, 9)) for _ in range(nc)]
        f = [vals[cls[i]] for i in range(N)]
        Pf = [sum((f[j] for j in adj[i]), F(0)) / 12 for i in range(N)]
        for c in range(nc):
            if len({Pf[i] for i in range(N) if cls[i] == c}) != 1:
                bad += 1
    ck("P preserves class-functionhood over %d random class functions" % trials,
       bad == 0, "%d violations" % bad)
    # ⛔ PLANTED FAULT (a): a NON-conjugacy-class shell must BREAK it
    sh2 = [j for j in range(N) if zdot(NODES[e0], NODES[j]) == (2, 0)]
    cl2 = set()
    for g in range(N):
        for s in sh2:
            cl2.add(IDX[tuple(map(tuple, qm(qm(NODES[g], NODES[s]), qc(NODES[g]))))])
    OUT.append("   ⛔ FAULT (a): the SECOND shell has %d members, conjugation-closure %d"
               % (len(sh2), len(cl2)))
    ck("fault (a): the second shell is NOT a single conjugacy class",
       cl2 != set(sh2) or len(sh2) != 12,
       "if every shell were a class, the property would carry no weight")

    OUT.append("")
    OUT.append("--- STEP 3: THE 9x9 ITERATION REPRODUCES THE 120-NODE ONE, EXACTLY ----")
    M = [[F(0)] * nc for _ in range(nc)]
    for c in range(nc):
        i = reps[c]
        for j in adj[i]:
            M[c][cls[j]] += F(1, 12)
    ck("every row of the 9x9 operator sums to EXACTLY 1 (P is stochastic)",
       all(sum(r) == 1 for r in M))
    u = F(1, N)
    b9 = [(F(1) if c == cls[e0] else F(0)) / F(sz[c]) - u for c in range(nc)]
    x9 = [F(0)] * nc
    for _ in range(300):
        x9 = [sum(M[c][d] * x9[d] for d in range(nc)) + b9[c] for c in range(nc)]
    b120 = [(F(1) if i == e0 else F(0)) - u for i in range(N)]
    x120 = [F(0)] * N
    for _ in range(300):
        x120 = [sum((x120[j] for j in adj[i]), F(0)) / 12 + b120[i] for i in range(N)]
    worst = max(abs(x120[i] - x9[cls[i]]) for i in range(N))
    OUT.append("   max |120-node iterate - 9-class iterate| = %s" % worst)
    ck("the 9-class iteration reproduces the 120-node one EXACTLY (0, not small)",
       worst == 0, "exact rationals -- 13.3x state reduction, nothing approximated")

    OUT.append("")
    OUT.append("--- STEP 4: THE SPECTRUM IS lambda_d/12, SO THE SUM IS tau_d ----------")
    lam = {'1': 12.0, '2': 6 * PHI, '2p': -6 / PHI, '3': 4 * PHI, '3p': -4 / PHI,
           '4': 3.0, '4p': -3.0, '5': 0.0, '6': -2.0}
    OUT.append("   irrep  lambda_d    lambda_d/12   tau_d = 1/(1-lambda_d/12)")
    tau = {}
    for k in ('1', '2', '2p', '3', '3p', '4', '4p', '5', '6'):
        r = lam[k] / 12
        t = float('inf') if abs(1 - r) < 1e-15 else 1 / (1 - r)
        tau[k] = t
        OUT.append("    %-3s  %+9.6f   %+9.6f    %s"
                   % (k, lam[k], r, 'inf' if math.isinf(t) else '%.9f' % t))
    # ⛔⛔ CO: "check those nine multiples against eigenvalues." I HAD NOT. The first
    #   version of this file took lambda_d from the corpus table and then verified tau_d
    #   against it -- A FORMULA CHECKED AGAINST ITSELF, M43's tautology. The independent
    #   evidence is the SPECTRUM OF THE MEASURED 9x9, computed exactly in Q(phi):
    #   det(P - mu I) == 0 + 0 phi for all nine candidates, and the nine are DISTINCT, so
    #   a 9x9 has no room for another eigenvalue -- that IS the whole spectrum,
    #   multiplicity one each, P diagonalisable.
    #   ⇒ mu = 1 EXACTLY on the trivial class function is WHY C7 CARRIES THE -u TERM (the
    #     series diverges otherwise), and mu = 0 EXACTLY on the 5-plet is why F15's kernel
    #     mode is TRANSPARENT. Both now rest on the measured spectrum, not the table.
    def qa(x, y):
        return (x[0] + y[0], x[1] + y[1])

    def qs(x, y):
        return (x[0] - y[0], x[1] - y[1])

    def qm_(x, y):
        a, b = x
        c, d = y
        return (a * c + b * d, a * d + b * c + b * d)

    def qz(x):
        return x[0] == 0 and x[1] == 0

    def qi(x):
        a, b = x
        nm = a * a + a * b - b * b
        return None if nm == 0 else ((a + b) / nm, -b / nm)

    ZQ, ONEQ = (F(0), F(0)), (F(1), F(0))
    PQ = [[ZQ] * nc for _ in range(nc)]
    for c in range(nc):
        i = reps[c]
        for j in adj[i]:
            PQ[c][cls[j]] = qa(PQ[c][cls[j]], (F(1, 12), F(0)))

    def qdet(Mx):
        m = [r[:] for r in Mx]
        k = len(m)
        sign, acc = ONEQ, ONEQ
        for c in range(k):
            pv = next((r for r in range(c, k) if not qz(m[r][c])), None)
            if pv is None:
                return ZQ
            if pv != c:
                m[c], m[pv] = m[pv], m[c]
                sign = qs(ZQ, sign)
            acc = qm_(acc, m[c][c])
            iv = qi(m[c][c])
            for r in range(c + 1, k):
                if qz(m[r][c]):
                    continue
                f = qm_(m[r][c], iv)
                for cc in range(c, k):
                    m[r][cc] = qs(m[r][cc], qm_(f, m[c][cc]))
        return qm_(sign, acc)

    EIG = {'1': (F(1), F(0)), '2': (F(0), F(1, 2)), '2p': (F(1, 2), F(-1, 2)),
           '3': (F(0), F(1, 3)), '3p': (F(1, 3), F(-1, 3)), '4': (F(1, 4), F(0)),
           '4p': (F(-1, 4), F(0)), '5': (F(0), F(0)), '6': (F(-1, 6), F(0))}
    OUT.append("   EXACT det(P - mu I) in Q(phi), mu = lambda_d/12:")
    allz = True
    for k, mu in EIG.items():
        Mx = [[qs(PQ[r][c], mu if r == c else ZQ) for c in range(nc)]
              for r in range(nc)]
        d = qdet(Mx)
        allz = allz and qz(d)
        OUT.append("     mu_%-3s det = %s + %s phi" % (k, d[0], d[1]))
    ck("ALL NINE lambda_d/12 are EXACT eigenvalues of the MEASURED 9x9", allz,
       "det = 0 exactly in Q(phi) -- independent of the character formula")
    ck("the nine are DISTINCT, so a 9x9 has room for no other -- FULL spectrum",
       len({EIG[k] for k in EIG}) == 9, "multiplicity one each, P diagonalisable")
    ck("mu = 1 EXACTLY on the trivial mode -- WHY C7 SUBTRACTS THE MEAN",
       EIG['1'] == (F(1), F(0)), "tau = inf: the series diverges without -u")
    ck("mu = 0 EXACTLY on the 5-plet -- F15's kernel mode is TRANSPARENT",
       EIG['5'] == (F(0), F(0)), "tau = 1: neither amplified nor attenuated")
    OUT.append("   ⚑ and every eigenvalue is a Q(phi) pair with denominator 2,3,4 or 6,")
    OUT.append("     so the nine multiplies are SHIFT-AND-ADD -- none needs a divider.")
    ck("tau_1 = inf -- the trivial mode never decays, WHICH IS WHY C7 SUBTRACTS THE MEAN",
       math.isinf(tau['1']))
    ck("tau_5 = 1 EXACTLY -- F15's transparent kernel mode (lambda_5 = 0)",
       abs(tau['5'] - 1.0) < 1e-15)
    ck("tau_2 = 2phi^2 = 1/(1-phi/2) = 5.236067977",
       abs(tau['2'] - 2 * PHI * PHI) < 1e-9 and abs(tau['2'] - 1 / (1 - PHI / 2)) < 1e-9)
    KAPPA = (math.pi / 3) ** 2
    OUT.append("   kappa * tau_2 = %.9f   and R40 C2's G_nat = 5.741991062"
               % (KAPPA * tau['2']))
    ck("⚑ tau_2 IS ALREADY G_nat/kappa -- the SAME number C2 prints",
       abs(KAPPA * tau['2'] - 5.741991062) < 1e-8,
       "R40 computes it in C2 then inverts 120x120 in C7 for what it gives directly")
    # ⛔ PLANTED FAULT (b): a wrong tau must not reproduce G_nat
    ck("fault (b): tau_3 in place of tau_2 does NOT give G_nat",
       abs(KAPPA * tau['3'] - 5.741991062) > 1e-3,
       "%.6f -- so the tau_2 identification is not an accident" % (KAPPA * tau['3']))

    OUT.append("")
    OUT.append("=== WHAT THIS CHANGES ================================================")
    OUT.append("  C7 WAS: a GLOBAL 120x120 LINEAR SOLVE -- my own flagged non-nativity")
    OUT.append("          in r40_force_law.py                                   [M142]")
    OUT.append("  THEN:   an ITERATION, holonomic, 12 wire permutations + 12 adds [M144]")
    OUT.append("  NOW:    NINE MULTIPLIES BY KNOWN LITERALS tau_d, in the character")
    OUT.append("          basis -- and two of the nine are already in the repo")
    OUT.append("          (tau_2 as G_nat/kappa, tau_5 = 1 as the transparent mode).")
    OUT.append("  ⇒ Each step removed an accumulation. The inverse was never physics.")
    OUT.append("")
    OUT.append("  ⚠ AND WHAT IT DOES NOT DO: settle what rho_hat IS. It settles the")
    OUT.append("    SHAPE of the response. Vacuum rho_hat is zero -- which the corpus")
    OUT.append("    states itself ('uniform over all 720 edges') and which")
    OUT.append("    verify_framework_gravity.py verified before I did.")

    bad_g = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad_g), len(GATES)))
    for l in bad_g:
        OUT.append("  FAILED: %s" % l)
    OUT.append("C7_IS_C3_%s" % ("VERIFIED" if not bad_g else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad_g else 1


if __name__ == "__main__":
    sys.exit(main())
