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


def zsub(u, v):
    return (u[0] - v[0], u[1] - v[1])


def zmul(u, v):
    a, b = u
    c, d = v
    return (a * c + b * d, a * d + b * c + b * d)


def zsig(u):
    """The Galois map sigma: phi -> 1 - phi, i.e. (a,b) -> (a+b, -b)."""
    return (u[0] + u[1], -u[1])


def zfl(u):
    return u[0] + u[1] * PHI


def irreps(nodes):
    """2I's NINE irreducible characters, built from the plate -- no table.

    chi_2(g) = 2*Re(g) = a + b*phi EXACTLY, read off the w limb. chi_2' = sigma(chi_2)
    is the GALOIS TWIN, which is *why* 2I has two 2-dimensional irreps. The rest come
    from Clebsch-Gordan chi_2 * chi_n = chi_{n+1} + chi_{n-1}.

    ⛔ THE TRAP, AND IT CAUGHT ME: running the recursion on BOTH towers produces the
    SAME dim-4 irrep -- measured <chi_4, chi_4'> = 1.000. F12's two dim-4s are
    4 = 2 (x) 2' (the TENSOR of the doublets, VECTOR) and 4' = Sym^3(2) (SPINOR).
    Dims [1,2,2,3,3,4,4,5,6] and sum dim^2 = 120 BOTH looked right with the wrong
    table; only ORTHONORMALITY saw it.
    """
    n = len(nodes)
    one = (1, 0)
    w = [nodes[i][0] for i in range(n)]

    def tower(c2, names):
        out = {}
        prev = [one] * n
        cur = c2[:]
        out[names[0]] = cur
        for nm in names[1:]:
            nxt = [zsub(zmul(c2[i], cur[i]), prev[i]) for i in range(n)]
            out[nm] = nxt
            prev, cur = cur, nxt
        return out

    chi = {'1': [one] * n}
    chi.update(tower([w[i] for i in range(n)], ['2', '3', '4p', '5', '6']))
    chi.update(tower([zsig(w[i]) for i in range(n)], ['2p', '3p']))
    chi['4'] = [zmul(chi['2'][i], chi['2p'][i]) for i in range(n)]   # 2 (x) 2'  = F12's 4
    return chi, ['1', '2', '2p', '3', '3p', '4', '4p', '5', '6']


def char_ip(f, g, n):
    """<f,g> = (1/|G|) sum f conj(g). Every character here is real."""
    return sum(zfl(f[i]) * zfl(g[i]) for i in range(n)) / n


def moments(g, N):
    """ell=0 / 1 / 2 of a scalar field on the 120 nodes of S^3.

    ⛔ THESE ell LABELS ARE IMPORTED R^3 MULTIPOLE INTUITION ON AN S^3 CARRIER. The
    framework's own harmonic analysis is the decomposition into 2I's nine irreps --
    see irreps() and native_decomposition(). ell=0 IS native (it is the trivial-irrep
    coefficient, i.e. the mean); ell=1 and ell=2 are NOT framework objects.
    """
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
    nd_lines, nd_ok = native_decomposition(fm, anti)
    out.extend(nd_lines)
    ok = ok and nd_ok

    out.append("")
    out.append("  RHO_MOMENTS_PASS" if ok else "  RHO_MOMENTS_FAIL")
    return "\n".join(out), ok


def native_decomposition(f, anti):
    """rho_hat in 2I's nine irreps, and the TWO KINDS OF ZERO that live there.

    CO, 100753Z+: "there IS no real zero in the framework, it is a balance concept in
    golden terms." The corpus (The_Hunt_Codex, line
    141): "no zero-divisors means nothing in the carrier can BE zero ... Annihilation
    is the arithmetic of the center: the pair meets, adds, and lands on the only
    address with no resident. Formally: 0 not in 2I."

    ⛔ PROVENANCE CORRECTED 111412Z. This cited
      The_Silence_the_Braid_the_Necklace_and_the_Gates, which is 83 LINES LONG and does NOT
      contain this text anywhere in any of its three versions. THE LINE NUMBER WAS RIGHT AND
      THE DOCUMENT NAME WAS WRONG -- the quote is The_Hunt_Codex.docx.md line 141, verified
      verbatim. The same misattribution had propagated into the memory ladder (CURRENT line
      361) and the log (line 310); corrected in all three.
    ⇒ A "VERBATIM" QUOTE WITH THE WRONG SOURCE IS WORSE THAN NO CITATION, because it looks
      checkable and is not. Found only because a necklace search showed the file was 83 lines
      while three of my own records cited line 141 of it.

    ==> A PRINTED 0 IS A BALANCE, NEVER A VALUE, AND THE TWO ARE NOT INTERCHANGEABLE:
      trivial irrep ~1.2e-08 = a NUMERICAL RESIDUE. It is the finite-width quantisation
        of a quantity mean-subtraction balances analytically. It DEGRADES with width.
      spinor irreps  0.000000e+00 = a STRUCTURAL BALANCE forced by chi(-1) = -dim: every
        antipodal pair contributes +x and -x. EQUAL MAGNITUDES CANCEL, NOT SMALL ONES,
        so it is exact at ANY word width -- measured to hold at 2 BITS.
      ==> the spinor balances are FREE GATES at any precision; the residue is not a gate.
    """
    out = ["", "=== NATIVE DECOMPOSITION: 2I's NINE IRREPS (not ell=0/1/2) ==="]
    ok = True
    n = len(NODES)
    chi, names = irreps(NODES)

    dims = [round(zfl(chi[m][0])) for m in names]
    off = [(a, b) for i, a in enumerate(names) for b in names[i:]
           if abs(char_ip(chi[a], chi[b], n) - (1.0 if a == b else 0.0)) > 1e-9]
    out.append("  dims %s   sum dim^2 = %d (must be 120)" % (dims, sum(d * d for d in dims)))
    out.append("  ⛔ ORTHONORMALITY GATE: off-entries %d/45 %s" % (len(off), "" if not off else off))
    if off or sum(d * d for d in dims) != 120:
        out.append("  ⛔ CHARACTER TABLE IS WRONG -- every number below is void.")
        return out, False

    m1 = next(i for i in range(n) if zphi.qorder(NODES[i]) == 2)   # the central -1
    spin = [m for m in names if abs(zfl(chi[m][m1]) + zfl(chi[m][0])) < 1e-9]
    vec = [m for m in names if abs(zfl(chi[m][m1]) - zfl(chi[m][0])) < 1e-9]
    f12 = (sorted(vec) == sorted(['1', '3', '3p', '4', '5'])
           and sorted(spin) == sorted(['2', '2p', '4p', '6']))
    out.append("  VECTOR %s   SPINOR %s" % (sorted(vec), sorted(spin)))
    out.append("  F12's stated split {1,3,3',4,5}/{2,2',4',6} -- MATCH: %s" % f12)
    if not f12:
        out.append("  ⛔ does NOT match F12. My irrep LABELS are wrong, even if the set is right.")
        ok = False

    cs = {m: sum(f[i] * zfl(chi[m][i]) for i in range(n)) / n for m in names}
    for m in names:
        out.append("    chi_%-3s (dim %d)  %+.9f   %s"
                   % (m, round(zfl(chi[m][0])), cs[m], "SPINOR" if m in spin else "vector"))

    pars = sum(v * v for v in cs.values())
    raw = sum(f[i] * f[i] for i in range(n)) / n
    out.append("  PARSEVAL: sum c^2 = %.9f  vs  <rho,rho> = %.9f   agree: %s"
               % (pars, raw, abs(pars - raw) < 1e-12))
    if abs(pars - raw) > 1e-12:
        out.append("  ⛔ Parseval fails -- the nine do not span the class functions.")
        ok = False

    mx = max(abs(cs[m]) for m in spin)
    out.append("  max |coefficient| on a SPINOR irrep = %.3e" % mx)
    out.append("  trivial irrep (what I had called the monopole) = %+.6e" % cs['1'])
    if mx > 1e-12:
        out.append("  ⛔ rho_hat has SPINOR content -- the antipodal balance is broken.")
        ok = False

    # the mechanism, explicitly: antipodal pairs are EXACT negatives, not small sums
    pairs = [(i, anti[i]) for i in range(n) if i < anti[i]]
    terms = [(f[i] * zfl(chi['2'][i]), f[j] * zfl(chi['2'][j])) for i, j in pairs]
    exact = sum(1 for a, b in terms if abs(a + b) == 0.0)
    out.append("  MECHANISM on chi_2: antipodal pairs that are EXACT negatives %d/%d, "
               "max |a+b| = %.3e" % (exact, len(pairs), max(abs(a + b) for a, b in terms)))
    if exact != len(pairs):
        out.append("  ⛔ the spinor zero is a SMALL NUMBER here, not a balance.")
        ok = False

    # ⛔ CONTROL: the spinor balance must survive quantisation the residue cannot.
    out.append("  ⛔ CONTROL -- brutal requantisation (a balance holds, a residue does not):")
    for bits in (18, 8, 4, 2):
        step = 2 ** (bits - 2)
        fq = [round(v * step) / step for v in f]
        sq = max(abs(sum(fq[i] * zfl(chi[m][i]) for i in range(n)) / n) for m in spin)
        tq = sum(fq[i] * zfl(chi['1'][i]) for i in range(n)) / n
        out.append("    %2d-bit: max|spinor| = %.3e   trivial = %+.6e" % (bits, sq, tq))
        if sq > 1e-12:
            out.append("    ⛔ spinor balance broke at %d bits -- it was not structural." % bits)
            ok = False
    # and the control's other end: a function WITH spinor content must show it
    g = [zfl(chi['2'][i]) for i in range(n)]
    gc = max(abs(sum(g[i] * zfl(chi[m][i]) for i in range(n)) / n) for m in spin)
    out.append("    f = chi_2 (PURE SPINOR) -> max|spinor| = %.3f  %s"
               % (gc, "channel LIVE" if gc > 0.5 else "⛔ CHANNEL DEAD, zeros above are void"))
    if gc < 0.5:
        ok = False
    return out, ok


if __name__ == "__main__":
    text, ok = main()
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    sys.exit(0 if ok else 1)
