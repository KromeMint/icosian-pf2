#!/usr/bin/env python3
"""R40 -- THE COUPLING ANATOMY. THE FORCE LAW, AND IT VERIFIES.

CO, 101200Z+: "get a force law into it because I have already built them in the field
equations doc and proof ladder so lets get it in here too."

He was right and I had not found it. I had read F1-F17 and R9/R12/R14/R15/R27 and concluded
"there is no force law, only G_nat, which F11 calls a DEFINITION." The ladder goes to R40,
and R40 IS the force law:

    curv_e = Lambda + G_nat * rho_hat          (F11 / R15)
    G_nat  = kappa * tau_2 = kappa/(1 - phi/2) (R40 C2)  <- DERIVED, a GEOMETRIC SERIES
    rho_hat source = x = (I - P + Pi)^-1 (e_defect - u)  (R40 C7)  <- THE DEFECT RESPONSE

=== WHY G_nat IS NOT A DEFINITION (C2) ===

  tau_2 = 1/(1 - phi/2) = 2 phi^2

1/(1-r) is a GEOMETRIC SERIES SUM, with r = phi/2 the F3 relaxation rate. So the coupling is
THE INTEGRATED PERSISTENCE OF THE GAP MODE -- summed over all ticks, not asserted. R40's own
words: "the wall quantum times the integrated persistence of the uniquely-owned mode", and
"G9 is NARROWED -- the definition-by-fiat clause falls to computation."

MEASURED four ways, machine-identical:
    kappa * tau_2 = kappa / gap = (1/2) kappa (2phi)^2 = 2 phi^2 pi^2 / 9 = 5.741991062

=== WHY C7 IS THE SOURCE I SAID WAS MISSING ===

M138 proved rho_hat cannot come from the uniform 600-cell by ANY route: the Laplacian of a
ball count is IDENTICALLY ZERO on a vertex-transitive carrier, and the discrete Gauss law
holds trivially. R15 says why -- "in vacuum the deficit field takes its uniform value Lambda;
a SOURCE is a mean-subtracted information density." C7 IS that source: the stationary excess
of a unit information defect.

MEASURED against every value R40 prints:
    defect              +1.174921     antipode            -0.094921
    Clifford total      -1 EXACT      per vertex          -1/30
    walls               -127/90 and +73/90
    mirror-wall pair    -3/5 EXACT    (= -127/90 + 73/90)
    sum over 120        ~0            (mean-subtracted, measured +5.773e-15)

=== MY OWN MISREADING OF C5, RECORDED ===

I tested the golden pair law tau_d * tau_d^gal = d^2/(d^2-d-1) as a UNIVERSAL law over all
nine irreps and reported it failing 4/8. Measuring the Galois pairing from the FULL characters
(sigma: phi -> 1-phi) shows only {2,2'} and {3,3'} have a DISTINCT partner; 4, 4', 5 and 6 are
Galois-FIXED, so tau*tau^gal = tau^2 and the formula does not apply there. R40 names exactly
the two cases with their mechanisms -- "spinors = 4 via phi^3 = 2phi+1 exactly; triplets = 9/5
via (3-phi)(3phi+1) = 5phi exactly" -- and BOTH VERIFY EXACTLY. The claim is confirmed; my
reading was wider than the claim.

=== THE LIMITS, R40's OWN C8, CARRIED NOT DROPPED ===

  "WHAT REMAINS UNPROVEN: the IMPRINT step -- one kappa per retained unit -- is ASSERTED; the
   teleparallel/gravity reading remains CONJECTURE. G9 is NARROWED ... and NOT discharged."

So: a DERIVED coupling and a DERIVED source, with the step that joins them to gravity still
ASSERTED. No mass, no energy, no E=mc^2 -- C6's spectrum {12,6,4,3,0,2} are DIMENSIONLESS
irrep weights, and F15's audit row says "clean (NO MASS INPUT)".

⚠ AND ONE NON-NATIVITY I AM FLAGGING RATHER THAN DRESSING UP: C7 is a GLOBAL LINEAR SOLVE,
  (I - P + Pi)^-1 over 120 nodes. That is not holonomic. What RTL would carry is its RESULT
  (nine class values), not the solve. Whether the same stationary state can be reached by
  ITERATING THE TICK instead of inverting a matrix is OPEN and NOT MEASURED.
"""
import sys, os, math, collections

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "plate"))
sys.path.insert(0, HERE)

import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import zphi
    NODES = zphi.build_2I()
from rho_hat_moments import irreps, zfl, PHI, zsig

N = len(NODES)
KAPPA = (math.pi / 3.0) ** 2
GAP = 1.0 / (2.0 * PHI * PHI)
ORD = [zphi.qorder(q) for q in NODES]


def tofloat(q):
    return np.array([(a + b * PHI) / 2.0 for (a, b) in q], dtype=float)


def edge_graph():
    V = [v / np.linalg.norm(v) for v in (tofloat(q) for q in NODES)]
    d = np.array([[float(np.dot(V[i], V[j])) for j in range(N)] for i in range(N)])
    shell = max(round(x, 9) for x in d.flatten() if round(x, 9) < 0.999999)
    return [[j for j in range(N) if abs(d[i][j] - shell) < 1e-7] for i in range(N)]


def main():
    out, ok = [], True
    adj = edge_graph()
    chi, names = irreps(NODES)
    e0 = next(i for i in range(N) if ORD[i] == 1)
    nb = adj[e0][0]
    dim = {n: round(zfl(chi[n][0])) for n in names}
    lam = {n: 12.0 * zfl(chi[n][nb]) / dim[n] for n in names}
    tau = {n: (float('inf') if abs(1 - lam[n] / 12) < 1e-15 else 1.0 / (1.0 - lam[n] / 12))
           for n in names}

    out.append("=== R40 C1: GAP-MODE OWNERSHIP ===")
    want = [12, 6 * PHI, 4 * PHI, 3, 0, -2, -6 / PHI, -4 / PHI, -3]
    got = sorted(lam.values(), reverse=True)
    m1 = all(any(abs(g - w) < 1e-9 for w in want) for g in got)
    mult = sorted(dim[n] ** 2 for n in names)
    m2 = mult == sorted([1, 4, 9, 16, 25, 36, 4, 9, 16])
    out.append("  spectrum matches R40's {12, 6phi, 4phi, 3, 0, -2, -6/phi, -4/phi, -3}: %s" % m1)
    out.append("  multiplicities d^2 = %s  match: %s" % (mult, m2))
    owners = [n for n in names if abs(lam[n] / 12 - PHI / 2) < 1e-9]
    m3 = owners == ['2'] and dim['2'] == 2
    out.append("  gap eigenvalue phi/2 owned by %s, dim %s, mult %s -- spinor-2 alone: %s"
               % (owners, [dim[n] for n in owners], [dim[n] ** 2 for n in owners], m3))
    ok = ok and m1 and m2 and m3

    out.append("")
    out.append("=== R40 C2: THE COUPLING IDENTITY -- G_nat IS DERIVED ===")
    t2 = 1.0 / (1.0 - PHI / 2.0)
    forms = [KAPPA * t2, KAPPA / GAP, 0.5 * KAPPA * (2 * PHI) ** 2, 2 * PHI * PHI * math.pi ** 2 / 9]
    out.append("  tau_2 = 1/(1 - phi/2) = %.9f   2phi^2 = %.9f   equal: %s"
               % (t2, 2 * PHI * PHI, abs(t2 - 2 * PHI * PHI) < 1e-12))
    out.append("  G_nat four ways: %s" % [round(f, 9) for f in forms])
    m4 = max(abs(a - b) for a in forms for b in forms) < 1e-12
    out.append("  ALL MACHINE-IDENTICAL: %s" % m4)
    out.append("  ⇒ 1/(1-r) is a GEOMETRIC SERIES with r = phi/2: the coupling is the")
    out.append("    INTEGRATED PERSISTENCE of the gap mode, not a definition by fiat.")
    ok = ok and m4

    out.append("")
    out.append("=== R40 C3/C4/C6: STRESS TRIAGE, TRANSPARENCY, RETENTION ===")
    out.append("  %6s %5s %13s %14s" % ("irrep", "d", "lambda_d", "tau_d"))
    for n in names:
        out.append("  %6s %5d %13.6f %14s"
                   % (n, dim[n], lam[n], "inf" if math.isinf(tau[n]) else "%.6f" % tau[n]))
    checks = [("tau_1 = inf (conserved register)", math.isinf(tau['1'])),
              ("tau_2 = 2phi^2", abs(tau['2'] - 2 * PHI * PHI) < 1e-9),
              ("tau_3 = 3phi/sqrt5", abs(tau['3'] - 3 * PHI / math.sqrt(5)) < 1e-9),
              ("Clifford tau = 4/3", abs(tau['4p'] - 4.0 / 3) < 1e-9),
              ("tau_5 = 1 EXACTLY (transparent)", abs(tau['5'] - 1.0) < 1e-15),
              ("C4: chi_5(C) = 0 gives BOTH lambda_5 = 0 AND tau_5 = 1",
               abs(lam['5']) < 1e-12 and abs(tau['5'] - 1) < 1e-12),
              ("C6: 1 - 1/tau_d == lambda_d/12 for all finite tau",
               all(abs((1 - 1 / tau[n]) - lam[n] / 12) < 1e-12
                   for n in names if not math.isinf(tau[n])))]
    for lbl, v in checks:
        out.append("  %-56s %s" % (lbl, v))
        ok = ok and v
    sigp = {}
    for a in names:
        sa = [zsig(chi[a][i]) for i in range(N)]
        sigp[a] = [b for b in names if all(sa[i] == chi[b][i] for i in range(N))][0]
    ms = sorted({round(12 * math.sqrt(abs((lam[n] / 12) * (lam[sigp[n]] / 12))), 6)
                 for n in names}, reverse=True)
    out.append("  C6 mass spectrum 12*sqrt|retention . retention^gal| = %s" % ms)

    out.append("")
    out.append("=== R40 C5: GOLDEN PAIR LAW, ON THE MEASURED GALOIS PAIRING ===")
    out.append("  Galois partners measured from FULL characters: %s"
               % {a: sigp[a] for a in names})
    paired = [n for n in names if sigp[n] != n]
    out.append("  irreps with a DISTINCT partner: %s  (the rest are Galois-FIXED)" % paired)
    m5 = True
    for n in paired:
        p = tau[n] * tau[sigp[n]]
        q = dim[n] ** 2 / (dim[n] ** 2 - dim[n] - 1)
        good = abs(p - q) < 1e-9
        m5 = m5 and good
        out.append("    d=%d: tau.tau^gal = %.9f  vs d^2/(d^2-d-1) = %.9f  %s"
                   % (dim[n], p, q, good))
    out.append("  ⚑ HOLDS ON EVERY GALOIS PAIR: %s" % m5)
    out.append("    mechanisms: phi^3 = 2phi+1 : %s ; (3-phi)(3phi+1) = 5phi : %s"
               % (abs(PHI ** 3 - (2 * PHI + 1)) < 1e-12,
                  abs((3 - PHI) * (3 * PHI + 1) - 5 * PHI) < 1e-12))
    out.append("  ⛔ I first tested this as UNIVERSAL over all nine and reported 4/8. The")
    out.append("     Galois-FIXED irreps are self-paired so tau.tau^gal = tau^2 and the")
    out.append("     formula does not apply. My reading was wider than R40's claim.")
    ok = ok and m5

    out.append("")
    out.append("=== R40 C7: THE SAG PROFILE -- THE SOURCE TERM ===")
    A = np.array([[1.0 if j in adj[i] else 0.0 for j in range(N)] for i in range(N)])
    P = A / 12.0
    u = np.ones(N) / N
    Pi = np.outer(np.ones(N), u)
    e = np.zeros(N)
    e[0] = 1.0
    x = np.linalg.solve(np.eye(N) - P + Pi, e - u)
    idx = {tuple(map(tuple, q)): i for i, q in enumerate(NODES)}
    ap = idx[tuple(map(tuple, zphi.qneg(NODES[0])))]
    stated = [("defect", x[0], 1.174921), ("antipode", x[ap], -0.094921)]
    for lbl, v, w in stated:
        good = abs(v - w) < 1e-5
        out.append("  %-10s %+.6f   R40 states %+.6f   match: %s" % (lbl, v, w, good))
        ok = ok and good
    out.append("  sum over all 120 (mean-subtracted, must be ~0): %+.3e" % x.sum())
    ok = ok and abs(x.sum()) < 1e-9
    # conjugacy classes
    qm, qc = zphi.qmul, zphi.qconj
    cls = [-1] * N
    nc = 0
    for i in range(N):
        if cls[i] >= 0:
            continue
        orb = {idx[tuple(map(tuple, qm(qm(NODES[g], NODES[i]), qc(NODES[g]))))] for g in range(N)}
        for y in orb:
            cls[y] = nc
        nc += 1
    tt = collections.defaultdict(float)
    sz = collections.Counter()
    for i in range(N):
        tt[cls[i]] += x[i]
        sz[cls[i]] += 1
    out.append("  class totals (%d classes):" % nc)
    for c in sorted(tt, key=lambda c: -sz[c]):
        o = sorted({ORD[i] for i in range(N) if cls[i] == c})
        out.append("    size %3d orders %-9s total %+.6f  per vertex %+.6f"
                   % (sz[c], str(o), tt[c], tt[c] / sz[c]))
    cliff = [c for c in tt if sz[c] == 30]
    g1 = cliff and abs(tt[cliff[0]] + 1.0) < 1e-9 and abs(tt[cliff[0]] / 30 + 1.0 / 30) < 1e-9
    walls = sorted(tt[c] for c in tt if sz[c] == 20)
    g2 = len(walls) == 2 and abs(walls[0] + 127.0 / 90) < 1e-6 and abs(walls[1] - 73.0 / 90) < 1e-6
    g3 = len(walls) == 2 and abs(sum(walls) + 3.0 / 5) < 1e-9
    out.append("  ⛔ Clifford total -1 EXACT and per vertex -1/30: %s" % g1)
    out.append("  ⛔ walls -127/90 and +73/90: %s   (measured %s)" % (g2, [round(w, 6) for w in walls]))
    out.append("  ⛔ mirror-wall PAIR sums to -3/5 EXACT: %s   (measured %+.6f)" % (g3, sum(walls)))
    ok = ok and g1 and g2 and g3

    out.append("")
    out.append("=== R40 C8, CARRIED VERBATIM -- THE LIMIT OF THE CLAIM ===")
    out.append("  'the IMPRINT step -- one kappa per retained unit -- is ASSERTED; the")
    out.append("   teleparallel/gravity reading remains CONJECTURE. G9 is NARROWED ... and")
    out.append("   NOT discharged.'")
    out.append("  ⇒ a DERIVED coupling and a DERIVED source, with the step joining them to")
    out.append("    gravity still ASSERTED. No gravity law is claimed here.")
    out.append("  ⚠ AND C7 IS A GLOBAL LINEAR SOLVE, not holonomic. RTL would carry its")
    out.append("    RESULT, not the solve. Whether iterating the tick reaches the same")
    out.append("    stationary state is OPEN and NOT MEASURED.")
    out.append("")
    out.append("  R40_FORCE_LAW_VERIFIED" if ok else "  R40_FORCE_LAW_CHECK_FAILED")
    return "\n".join(out), ok


if __name__ == "__main__":
    text, good = main()
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    sys.exit(0 if good else 1)
