#!/usr/bin/env python3
"""WHERE IS rho_hat CARRIED, AND WHY CAN IT NOT PRODUCE A MONOPOLE.

CO, 101500Z NOV 26: "p^ can't produce a monopole? Can you explain that to me real
quick and tell me where in the geometry the p^ is carried?"

F11 (C-PrimeFramework_FieldEquationsV_3, line 257), verbatim:

    (curv_e - Lambda) = G_nat . rho_hat_e,   Lambda = 2pi/3,
    G_nat = kappa/gap = 2 phi^2 pi^2 / 9,    rho_hat_e = S(rho_e || Haar) - <S>

THE SUBSCRIPT IS THE ANSWER TO "WHERE": e = EDGE. rho_hat is an EDGE function on the
codim-2 torsion locus. F12 puts matter one codimension deeper, at the VERTEX:
"Matter and gravity are one construction at successive codimensions."
`orbit_engine` carries it per NODE; the bridge is the sum over a node's 12 incident edges.

AND THE "NO MONOPOLE" CLAIM HAS *TWO* CAUSES, NOT ONE. I had only the first:

  ell=0  dies by MEAN-SUBTRACTION. rho_hat is a deviation from its own average, so
         sum(rho_hat) = 0 identically. The monopole moment IS the total source, so
         there is no net charge to put over r^2 -- no 1/r^2 term exists for it to
         have. GM is external BY CONSTRUCTION (F17), not by omission.

  ell=1  dies by the ANTIPODAL FOLD, and reads EXACTLY 0.000000e+00. For every class
         -q lands in the SAME class (orders 5<->10, 3<->6, 4<->4, 1<->2), so rho_hat
         is antipodally symmetric and the dipole cancels pairwise. The +-q double
         cover forbids a dipole. THIS IS NOT IMPLIED BY MEAN-SUBTRACTION -- separate
         fact, separate cause, and I guessed "quadrupole and higher" before measuring.

  ==> THE QUADRUPOLE IS THE LOWEST SURVIVING MOMENT. The leading term this geometry
      offers is a TIDAL tensor, not a central force.

** AND F11 IS NOT A FORCE LAW. ** Its own derivation line: "G_nat := kappa/gap is a
DEFINITION ...; the equation is that definition rearranged and is NOT an independent
prediction (referee G9)." Its application line: "A defining relation among the three
native fields, not an independent law." It will not predict an orbit by itself.

=== THE BUG THIS CAUGHT ON ITS FIRST RUN ===

The exact-zero dipole is a NODE-NUMBERING GATE, and it fired immediately:

    my derived class ordering  ->  ell=1 = 0.000000e+00   antipodally symmetric True
    force_class.vh as-indexed  ->  ell=1 = 1.222876e+00   antipodally symmetric False

NODE_CLASS is in the CORPUS's node order, not mine. Partition SIZES agree exactly
({0:2, 1:40, 2:30, 3:48} both); INDICES agree 39/120 against a chance expectation of
40.07/120 -- indistinguishable from random. So driving orbit_engine with host node
labels reads the WRONG CLASS for ~81 of 120 nodes.

A CORRECTNESS SUITE CANNOT POSE THIS QUESTION: every class value is a legal value, so
there is no illegal output to trip on. Only a structural invariant sees it, and only
because the invariant is an EXACT zero rather than a tolerance.
"""
import sys, os, re, math, collections, io, contextlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "plate"))

with contextlib.redirect_stdout(io.StringIO()):   # plate self-tests on import
    import zphi
    NODES = zphi.build_2I()

PHI = (1.0 + 5.0 ** 0.5) / 2.0
VH = os.path.join(REPO, "rtl", "force_class.vh")


def tofloat(q):
    """A vertex is stored as its NUMERATOR OVER 2 (zphi.py). Float only for the integrals."""
    return np.array([(a + b * PHI) / 2.0 for (a, b) in q], dtype=float)


def read_force_class(path):
    txt = open(path).read()

    def arr(nm):
        m = re.search(nm + r"\s*\[0:3\]\s*=\s*'\{([^}]*)\}", txt)
        if m is None:
            raise RuntimeError("could not parse %s from %s" % (nm, path))
        out = []
        for x in m.group(1).split(','):
            x = x.strip()
            v = int(x.split("18'sd")[1])
            out.append(-v if x.startswith('-') else v)
        return out

    m = re.search(r"NODE_CLASS\s*\[0:119\]\s*=\s*'\{([^}]*)\}", txt, re.S)
    if m is None:
        raise RuntimeError("could not parse NODE_CLASS from %s" % path)
    cls = [int(x.strip().split("'d")[1]) for x in m.group(1).split(',')]
    sc = int(re.search(r"RHO_SCALE = (\d+)", txt).group(1))
    return arr('RHO_A'), arr('RHO_B'), sc, cls


def moments(g, N):
    """ell=0 / 1 / 2 of a scalar field on the 120 nodes of S^3."""
    m0 = float(np.mean(g))
    d = np.array([sum(g[i] * N[i][k] for i in range(len(N))) for k in range(4)])
    Q = np.zeros((4, 4))
    for i in range(len(N)):
        Q += g[i] * (np.outer(N[i], N[i]) - np.eye(4) / 4.0)
    return m0, float(np.linalg.norm(d)), float(np.linalg.norm(Q))


def main():
    out = []
    ok = True

    N = [v / np.linalg.norm(v) for v in (tofloat(q) for q in NODES)]
    out.append("=== WHERE rho_hat IS CARRIED ===")

    dots = np.array([[float(np.dot(N[i], N[j])) for j in range(120)] for i in range(120)])
    nn = max(round(d, 9) for d in dots.flatten() if round(d, 9) < 0.999999)
    adj = [[j for j in range(120) if abs(dots[i][j] - nn) < 1e-7] for i in range(120)]
    valc = collections.Counter(len(a) for a in adj)
    E = sum(len(a) for a in adj) // 2
    out.append("  NN shell dot = %.9f   == phi/2 ? %s   -> %.4f deg"
               % (nn, abs(nn - PHI / 2) < 1e-9, math.degrees(math.acos(nn))))
    out.append("  valence %s   UNDIRECTED EDGES %d   DIRECTED %d" % (dict(valc), E, 2 * E))
    out.append("  F11 indexes rho_hat by e = EDGE, the codim-2 torsion locus.")
    out.append("  orbit_engine indexes by NODE; bridge = sum over a node's %d incident edges."
               % sorted(valc)[0])
    if E != 720 or dict(valc) != {12: 120}:
        out.append("  ⛔ EDGE CENSUS WRONG -- expected 720 undirected, valence 12 everywhere.")
        ok = False

    RA, RB, SC, theirs = read_force_class(VH)
    rho = [(RA[c] + RB[c] * PHI) / SC for c in range(4)]
    out.append("")
    out.append("  RHO_SCALE = %d = 2^%d  (a dyadic SHIFT, not a fit)" % (SC, int(math.log2(SC))))
    for c in range(4):
        out.append("    class %d: (%6d,%6d)/%d = %+.9f rad = %+.4f deg"
                   % (c, RA[c], RB[c], SC, rho[c], math.degrees(rho[c])))

    # MY class assignment, derived from MY plate's element orders -- not read from the file.
    GRP = {1: 0, 2: 0, 3: 1, 6: 1, 4: 2, 5: 3, 10: 3}
    mine = [GRP[zphi.qorder(q)] for q in NODES]

    qn = {tuple(map(tuple, q)): i for i, q in enumerate(NODES)}
    anti = [qn[tuple(map(tuple, zphi.qneg(q)))] for q in NODES]
    if not all(anti[anti[i]] == i for i in range(120)):
        out.append("  ⛔ antipode map is not an involution -- plate is wrong, stopping.")
        return "\n".join(out), False

    fm = np.array([rho[mine[i]] for i in range(120)])
    ft = np.array([rho[theirs[i]] for i in range(120)])

    out.append("")
    out.append("=== IS NODE_CLASS IN MY NUMBERING? ===")
    sm = dict(sorted(collections.Counter(mine).items()))
    st = dict(sorted(collections.Counter(theirs).items()))
    agree = sum(1 for a, b in zip(mine, theirs) if a == b)
    chance = sum(collections.Counter(mine)[c] * collections.Counter(theirs)[c] for c in range(4)) / 120.0
    out.append("  partition sizes  MINE   %s" % sm)
    out.append("  partition sizes  THEIRS %s" % st)
    out.append("  INDEX AGREEMENT %d/120   CHANCE EXPECTATION %.2f/120" % (agree, chance))
    if sm != st:
        out.append("  ⛔ PARTITION SIZES DISAGREE -- not a relabelling, a different function.")
        ok = False
    elif agree == 120:
        out.append("  ⚑ SAME NUMBERING -- host node labels may drive the RTL directly.")
    else:
        out.append("  ⛔⛔ SIZES MATCH, INDICES DO NOT. NODE_CLASS is in the CORPUS's node")
        out.append("     order, not mine. Driving orbit_engine with host labels reads the")
        out.append("     WRONG CLASS for ~%d of 120 nodes. A MAP IS REQUIRED." % (120 - agree))
        # ⛔ THIS MUST FAIL THE RUN. First version printed the warning and still exited
        # RHO_MOMENTS_PASS / rc=0 -- a gate that reports a defect and passes anyway is the
        # `ck(label, True)` error class, and I have a standing order against it. The
        # mismatch is a REAL blocker for the real-data run, so it is a FAILURE, not a note.
        ok = False

    out.append("")
    out.append("=== MULTIPOLE CONTENT (the 'no monopole' claim, as a measurement) ===")
    rows = [("rho_hat, MY derived class order", fm),
            ("rho_hat, force_class.vh as-indexed", ft)]
    res = {}
    for lbl, g in rows:
        m0, d, q = moments(g, N)
        sym = all(abs(g[i] - g[anti[i]]) < 1e-12 for i in range(120))
        res[lbl] = (m0, d, q, sym)
        out.append("  %-36s ell=0 %+.6e  ell=1 %.6e  ell=2 %.6e  antipodal-sym %s"
                   % (lbl, m0, d, q, sym))

    out.append("  CONTROLS:")
    mono = np.ones(120)
    m0, d, q = moments(mono, N)
    out.append("  %-36s ell=0 %+.6e  ell=1 %.6e  ell=2 %.6e   <- ISOTROPIC, as a monopole must be"
               % ("f = 1 everywhere (TRUE MONOPOLE)", m0, d, q))
    if not (abs(m0 - 1.0) < 1e-12 and d < 1e-9):
        out.append("  ⛔ monopole control did not read ell=0 = 1 with ell=1 = 0.")
        ok = False
    bad = np.array([1.0 if N[i][0] >= 0 else -1.0 for i in range(120)])
    m0b, db, qb = moments(bad, N)
    out.append("  %-36s ell=0 %+.6e  ell=1 %.6e  ell=2 %.6e   <- the gate's LIVE end"
               % ("sign(w): antipodally ASYMMETRIC", m0b, db, qb))
    if db < 1.0:
        out.append("  ⛔ the asymmetric control did NOT produce a dipole -- gate is dead.")
        ok = False

    m0, d, q, sym = res["rho_hat, MY derived class order"]
    out.append("")
    out.append("=== VERDICT ===")
    out.append("  ell=0 = %+.6e  (= %.3e of max|rho_hat|) -- the QUANTISATION of the 18-bit"
               % (m0, abs(m0) / float(np.abs(fm).max())))
    out.append("        limbs, not the identity; F11's braiding sum is mean-zero analytically.")
    out.append("  ell=1 = %.6e  -- EXACTLY ZERO, killed by the antipodal (+-q) fold." % d)
    out.append("  ell=2 = %.6e  -- NONZERO. The quadrupole is the LOWEST SURVIVING moment," % q)
    out.append("        so the leading native term is TIDAL, not central.")
    if not (abs(m0) < 1e-6 and d < 1e-12 and q > 1e-3 and sym):
        out.append("  ⛔ ONE OF THE THREE MOMENTS IS NOT AS STATED -- read the rows above.")
        ok = False
    out.append("")
    out.append("  RHO_MOMENTS_PASS" if ok else "  RHO_MOMENTS_FAIL")
    return "\n".join(out), ok


if __name__ == "__main__":
    text, ok = main()
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    sys.exit(0 if ok else 1)
