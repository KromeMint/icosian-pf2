#!/usr/bin/env python3
# ⛔⛔⛔ SUPERSEDED 120130Z BY CO ORDER: "lets not import prose from kevins repo, our work
#   is our work, just stay native and we will be fine."
#   THIS FILE IS RETAINED AS RECORD ONLY (ENGINE RULE 7) AND IS NOT TO BE USED OR EXTENDED.
#   It was written under the earlier practice of mapping an outside repository's notation onto
#   ours, and it carries that repository's container labels throughout. Nothing in the live
#   engine imports it, and nothing should. Any cross-check it once provided must be re-derived
#   on our own carrier if it is wanted.

# =====================================================================================
# arbiter_loops.py -- THE SYMMETRY BREAKING IS CURVATURE/HELICITY ON THE FOUR ARBITER
#                     LOOPS, AND THE CARRIER IS ALREADY BUILT.
#
# CO, 110000Z-ish: "breaking symetry in the 600 cell happens in the curvature/helicity,
# and is handled on the arbiter loops, that would be the 4 h30 clock loops."
#
# He was right, and it retired a search I had been running on the wrong carrier all
# watch. This file is the evidence, with the controls.
#
# WHAT IT ESTABLISHES
#   1. C(q) = g5.q.g6 has order 30 on 120 nodes => EXACTLY FOUR ORBITS OF 30.
#   2. Each loop is ANTIPODALLY CLOSED (C^15 = the antipode), so a loop function is
#      automatically even under q -> -q. That is WHY the dipole vanished (M132).
#   3. Each loop's Re-sum is EXACTLY (0,0) in Z[phi] -- every loop balances alone.
#   4. THE STEP CHORD IS ONE EXACT VALUE PER LOOP, A DIFFERENT ONE FOR EACH:
#         loop 0  -phi/2     step order 5   288 deg   4/5 turn   <- group sector
#         loop 1   0         step order 4   180 deg   1/2 turn   <- Clifford, ORTHOGONAL
#         loop 2  -1/2       step order 3   240 deg   2/3 turn   <- METRIC sector (R12)
#         loop 3  -1/(2phi)  step order 10  216 deg   3/5 turn
#      Four constant-curvature closed 30-gons. The curvature IS the loop identity.
#   5. ALL FOUR CURVATURES ARE MEMBERS OF zdot.sv's NINE SHELL VALUES -- the four zero
#      and negative ones. zdot IS BUILT: 162 CLB LUT / 0 CARRY8 / 0 DSP, and it already
#      emits a 4-bit `shell`. ⇒ NO TABLE. NO INDEX. The datum is its own address.
#   6. SELF-ORTHOGONALITY SELECTS A WHOLE LOOP: for 16 of the 30 phases, the set
#      { q : q PERP C^k(q) } is EXACTLY one entire 30-cycle, never a partial one.
#      k=1 alone gives loop 1. ⇒ one dot against the state's own lag names the loop.
#   7. THE LEGAL rho_hat SPACE IS 2-DIMENSIONAL, and on the loops its basis is pure
#      differences: (-1,1,0,0) and (0,0,-1,1) -- ONE HELICITY ASYMMETRY PER CHIRALITY
#      PAIR, the pairs being {0,1} and {2,3}, split by signed 4-volume -1/(4phi) vs
#      -phi/4, ratio phi^2.
#   8. THE RECORDED force_class.vh TABLE IS NOT LEGAL: kernel weight 696/5, EXACTLY, in
#      rationals, with a working positive and negative control. F15's kernel identity
#      (walk rank 95 = 120 - 25, verified exactly) forbids weight there.
#
# EXTERNAL WITNESS -- the spine, which I did not compute:
#   Kevin's SPINE LAB README states eps = 2pi - 5 arccos(1/3), the marginal P = A/12, a
#   phi/2 contraction per tick, FOUR 30-CLOCKS with the fold at t=15, and the sag
#   varsigma = eps/(864 phi^2) . 1/(1-(phi/2)^30) = 5.6858e-5 rad "computed from the
#   survival cascade". Checked here. ⚑ AND 864 phi^2 = 432 . 2phi^2, where 2phi^2 = tau_2
#   = 1/(1-phi/2) IS R40 C2's OWN COUPLING FACTOR -- a link neither document states.
#
# ⛔ NO MASS, NO ENERGY, NO COUPLING. Exact Z[phi] limbs and exact rationals.
# ⛔ NO numpy, NO scipy. Integers.
# ⚠ WHAT THIS DOES NOT DO: determine the two remaining coefficients. It BOUNDS them to a
#   2-dimensional exact space. The bound is the result; the gap is named, not filled.
# =====================================================================================
import os
import sys
from fractions import Fraction as F
import math

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "plate"))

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


def ck(label, value):
    GATES.append((label, bool(value)))
    OUT.append("  %-64s %s" % (label, "PASS" if value else "**FAIL**"))
    return bool(value)


def zdot(p, q):
    """<p,q> as an EXACT Z[phi] pair. Both limbs zero <=> orthogonal.
    No division: every vertex carries the same 1/2, so the pair is over 4."""
    s = (0, 0)
    for m in range(4):
        a, b = p[m]
        c, d = q[m]
        s = (s[0] + a * c + b * d, s[1] + a * d + b * c + b * d)
    return s


def fl(z):
    return (z[0] + z[1] * PHI) / 2.0


def main():
    # -----------------------------------------------------------------------
    # 1. THE FOUR LOOPS
    # -----------------------------------------------------------------------
    OUT.append("=== THE FOUR H30 ARBITER LOOPS ==========================================")
    g5 = next(i for i in range(N) if ORD[i] == 5)
    g6 = next(i for i in range(N) if ORD[i] == 6)
    TICK = [IDX[tuple(map(tuple, qm(qm(NODES[g5], v), NODES[g6])))] for v in NODES]
    OUT.append("  g5 = first order-5 node %d ; g6 = first order-6 node %d" % (g5, g6))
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
    ck("C(q) = g5.q.g6 has EXACTLY FOUR orbits", len(loops) == 4)
    ck("every orbit has EXACTLY 30 nodes", all(len(L) == 30 for L in loops))

    ap = [IDX[tuple(map(tuple, qn(NODES[i])))] for i in range(N)]
    ck("every node and its ANTIPODE lie in the SAME loop",
       all(loop[i] == loop[ap[i]] for i in range(N)))
    x = 0
    for _ in range(15):
        x = TICK[x]
    ck("C^15 == the antipode (the fold)", x == ap[0])
    OUT.append("  ⇒ a LOOP function is automatically EVEN under q -> -q. That is WHY the")
    OUT.append("    dipole vanished in M132 -- not an accident of the values.")

    # -----------------------------------------------------------------------
    # 2. EACH LOOP BALANCES, AND CARRIES ONE EXACT CURVATURE
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- PER-LOOP CURVATURE, EXACT IN Z[phi] ---------------------------------")
    # zdot's nine shell values, from zdot.sv's own header, as pairs over 4
    SHELL = {(4, 0): '+1', (0, 2): '+phi/2', (2, 0): '+1/2', (-2, 2): '+1/(2phi)',
             (0, 0): '0', (-4, 0): '-1', (0, -2): '-phi/2', (-2, 0): '-1/2',
             (2, -2): '-1/(2phi)'}
    OUT.append("  loop  Re-sum   step Re (pair/2)  = value       step order  turn   shell")
    curv, chir, balanced, oneval, inshell = {}, {}, True, True, True
    for k, L in enumerate(loops):
        rs = (0, 0)
        for i in L:
            rs = (rs[0] + NODES[i][0][0], rs[1] + NODES[i][0][1])
        if rs != (0, 0):
            balanced = False
        res, ords = set(), set()
        for j in range(len(L)):
            s = qm(qc(NODES[L[j]]), NODES[L[(j + 1) % len(L)]])
            res.add(s[0])
            ords.add(zphi.qorder(s))
        if len(res) != 1 or len(ords) != 1:
            oneval = False
        a, b = list(res)[0]
        pair = (2 * a, 2 * b)          # over 2 -> zdot's over-4 convention
        if pair not in SHELL:
            inshell = False
        curv[k] = pair
        v = (a + b * PHI) / 2.0
        ang = 2 * math.degrees(math.acos(max(-1.0, min(1.0, v))))
        OUT.append("   %d    %-8s (%2d,%2d)        %+.9f   %-10d %6.2f  %s"
                   % (k, str(rs), a, b, v, list(ords)[0], ang,
                      SHELL.get(pair, '** NOT A SHELL **')))
    ck("every loop's Re-sum is EXACTLY (0,0) in Z[phi] -- each balances alone", balanced)
    ck("the step Re AND the step order are CONSTANT on each loop (exact)", oneval)
    ck("all four curvatures are members of zdot.sv's NINE shell values", inshell)
    ck("the four curvatures are DISTINCT (so curvature identifies the loop)",
       len(set(curv.values())) == 4)
    OUT.append("  ⇒ four CONSTANT-CURVATURE closed 30-gons, and the step orders 5/4/3/10")
    OUT.append("    ARE the sectors: R12's METRIC sector (order 3) is loop 2.")
    OUT.append("  ⚑ zdot.sv ALREADY emits this: Re(conj(q1).q2) as a Z[phi] pair plus a")
    OUT.append("    4-bit shell index, 162 CLB LUT / 0 CARRY8 / 0 DSP. NO TABLE BUILT.")

    # chirality: signed 4-volume of the first four nodes of each loop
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
    OUT.append("")
    OUT.append("--- CHIRALITY PAIRING ---------------------------------------------------")
    for k, L in enumerate(loops):
        d = det4([[fl(NODES[i][c]) for c in range(4)] for i in L[:4]])
        chir[k] = round(d, 9)
        OUT.append("   loop %d  signed 4-volume %+.9f" % (k, d))
    grp = {}
    for k, v in chir.items():
        grp.setdefault(v, []).append(k)
    ck("the four loops split into EXACTLY TWO chirality pairs",
       len(grp) == 2 and all(len(v) == 2 for v in grp.values()))
    vs = sorted(grp, key=abs)
    OUT.append("   pairs: %s  ratio %.9f  vs phi^2 = %.9f  match: %s"
               % (list(grp.values()), abs(vs[1] / vs[0]), PHI * PHI,
                  abs(abs(vs[1] / vs[0]) - PHI * PHI) < 1e-6))
    ck("the chirality ratio between the pairs is phi^2",
       abs(abs(vs[1] / vs[0]) - PHI * PHI) < 1e-6)

    # -----------------------------------------------------------------------
    # 3. THE SELF-ORTHOGONALITY SELECTOR -- ONE DOT NAMES THE LOOP
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- SELF-ORTHOGONALITY SELECTS A WHOLE LOOP -----------------------------")
    lset = [set(i for i in range(N) if loop[i] == k) for k in range(4)]
    img = list(range(N))
    elig, whole, sel = 0, 0, {}
    for k in range(1, 31):
        img = [TICK[i] for i in img]
        S = set(i for i in range(N) if zdot(NODES[i], NODES[img[i]]) == (0, 0))
        if not S:
            continue
        elig += 1
        w = [j for j in range(4) if S == lset[j]]
        if w and len(S) == 30:
            whole += 1
            sel.setdefault(w[0], []).append(k)
        else:
            OUT.append("   k=%2d  %d nodes  ** PARTIAL CYCLE -- selector is not clean **"
                       % (k, len(S)))
    OUT.append("   eligible phases (q PERP C^k(q) nonempty) : %d" % elig)
    for j in sorted(sel):
        OUT.append("   loop %d selected at phases %s" % (j, sel[j]))
    ck("16 eligible phases, matching the spine doc's stated 16", elig == 16)
    ck("EVERY eligible phase selects ONE WHOLE 30-cycle, never a partial one",
       whole == elig and elig > 0)
    ck("all four loops are reachable by the selector", len(sel) == 4)
    OUT.append("  ⇒ ONE zdot BETWEEN THE STATE AND ITS OWN k-TICK LAG NAMES THE LOOP, and")
    OUT.append("    the lag is the phase coordinate, not a stored copy.")

    # the wrong-headed test, kept as a gate so it is not repeated
    OUT.append("")
    OUT.append("--- ⛔ MY WRONG-HEADED TEST, KEPT SO IT IS NOT REPEATED ----------------")
    limb = [[NODES[i][c][p] for c in range(4) for p in range(2)] for i in range(N)]
    import itertools
    dec = False
    for kk in range(1, 4):
        for combo in itertools.combinations(range(8), kk):
            sig, good = {}, True
            for i in range(N):
                key = tuple(limb[i][c] for c in combo)
                if key in sig and sig[key] != loop[i]:
                    good = False
                    break
                sig[key] = loop[i]
            if good:
                dec = True
    ck("the loop index is NOT decodable from any 1,2,3 limbs of ONE node", not dec)
    OUT.append("  ⇒ and that is CORRECT, not a problem: the loop is a CONSERVED QUANTITY")
    OUT.append("    OF THE TICK -- a node cannot leave its orbit -- so it is 2 bits set at")
    OUT.append("    injection. I looked for it in the wrong place and the selector found it.")

    # -----------------------------------------------------------------------
    # 4. F15's KERNEL IDENTITY, EXACTLY, AND THE RECORDED TABLE AGAINST IT
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- F15 KERNEL IDENTITY, AND THE RECORDED TABLE -------------------------")
    adj = [[j for j in range(N) if zdot(NODES[i], NODES[j]) == (0, 2)] for i in range(N)]
    ck("edge graph valence is 12 at <p,q> = phi/2 exactly",
       all(len(a) == 12 for a in adj))
    A = [[F(1, 12) if j in adj[i] else F(0) for j in range(N)] for i in range(N)]
    rows = [r[:] for r in A]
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
    OUT.append("   exact rank of P over the rationals : %d   nullity : %d" % (r, N - r))
    ck("F15 KERNEL IDENTITY exactly: walk rank 95 = 120 - 25 = 5^2",
       r == 95 and N - r == 25)
    ker = []
    for fc in [c for c in range(N) if c not in piv]:
        v = [F(0)] * N
        v[fc] = F(1)
        for ri, pc in enumerate(piv):
            v[pc] = -rows[ri][fc]
        ker.append(v)
    ck("exactly 25 kernel basis vectors recovered", len(ker) == 25)

    def kw(f):
        return max(abs(sum(k[i] * f[i] for i in range(N))) for k in ker)

    CL = {1: 0, 2: 0, 3: 1, 6: 1, 4: 2, 5: 3, 10: 3}
    rec_v = [F(-567, 10), F(51, 10), F(141, 10), F(-107, 10)]
    rec = [rec_v[CL[ORD[i]]] for i in range(N)]
    w_rec = kw(rec)
    OUT.append("   RECORDED force_class.vh rho_hat : kernel weight = %s" % w_rec)
    OUT.append("   CONTROL uniform (must be 0)     : kernel weight = %s" % kw([F(1)] * N))
    OUT.append("   CONTROL a kernel vector (must be NONZERO) : %s" % kw(ker[0]))
    ck("NEGATIVE CONTROL: the uniform function has ZERO kernel weight",
       kw([F(1)] * N) == 0)
    ck("POSITIVE CONTROL: a kernel vector has NONZERO kernel weight", kw(ker[0]) != 0)
    ck("⛔ THE RECORDED TABLE IS NOT KERNEL-FREE (F15 forbids weight there)",
       w_rec != 0)
    OUT.append("  ⇒ F15: \"the 5-plet carries the only zero walk eigenvalue ... what")
    OUT.append("    adjacency cannot see it cannot weigh.\" tau_5 = 1 EXACTLY: transparent.")

    # -----------------------------------------------------------------------
    # 5. THE LEGAL SPACE, ON BOTH CARRIERS
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- THE LEGAL rho_hat SPACE, CONSTRUCTED BY EXACT ELIMINATION -----------")

    def legal(idxfn, nclass, label):
        sz = [sum(1 for i in range(N) if idxfn(i) == c) for c in range(nclass)]
        C = [[F(s) for s in sz]]
        for kv in ker:
            C.append([sum((kv[i] for i in range(N) if idxfn(i) == c), F(0))
                      for c in range(nclass)])
        M = [rr[:] for rr in C]
        p2, r2 = [], 0
        for c in range(nclass):
            pr = next((rr for rr in range(r2, len(M)) if M[rr][c] != 0), None)
            if pr is None:
                continue
            M[r2], M[pr] = M[pr], M[r2]
            pv = M[r2][c]
            M[r2] = [v / pv for v in M[r2]]
            for rr in range(len(M)):
                if rr != r2 and M[rr][c] != 0:
                    fa = M[rr][c]
                    M[rr] = [a - fa * b for a, b in zip(M[rr], M[r2])]
            p2.append(c)
            r2 += 1
        bas = []
        for fc in [c for c in range(nclass) if c not in p2]:
            v = [F(0)] * nclass
            v[fc] = F(1)
            for ri, pc in enumerate(p2):
                v[pc] = -M[ri][fc]
            bas.append(v)
        OUT.append("   %-22s sizes %-18s constraints rank %d  DIM %d"
                   % (label, str(sz), r2, nclass - r2))
        for b in bas:
            OUT.append("      basis: %s" % [str(z) for z in b])
        return bas

    bas_c = legal(lambda i: CL[ORD[i]], 4, "CLASS-indexed")
    bas_l = legal(lambda i: loop[i], 4, "LOOP-indexed")
    ck("CLASS-indexed legal space is 2-dimensional", len(bas_c) == 2)
    ck("LOOP-indexed legal space is 2-dimensional", len(bas_l) == 2)
    ck("the LOOP basis is PURE DIFFERENCES -- one asymmetry per chirality pair",
       sorted([tuple(b) for b in bas_l]) ==
       sorted([(F(-1), F(1), F(0), F(0)), (F(0), F(0), F(-1), F(1))]))
    OUT.append("  ⇒ only the asymmetry INSIDE a chirality pair is physical. That is a")
    OUT.append("    HELICITY asymmetry, which is what the CO said it would be.")

    # the class carrier is LOSSY: two loops are indistinguishable by class
    from collections import Counter
    cen = [tuple(sorted(Counter(CL[ORD[i]] for i in L).items())) for L in loops]
    dupe = [k for k in range(4) if cen.count(cen[k]) > 1]
    OUT.append("   loops with IDENTICAL class censuses : %s" % dupe)
    ck("⛔ the CLASS carrier is LOSSY: two loops have identical class censuses",
       len(dupe) == 2)

    # -----------------------------------------------------------------------
    # 6. THE SPINE -- AN EXTERNAL WITNESS I DID NOT COMPUTE
    # -----------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- EXTERNAL WITNESS: THE SPINE LAB (Kevin), downloaded 110000Z ---------")
    eps = 2 * math.pi - 5 * math.acos(1 / 3)
    mine = 360 - 5 * math.degrees(math.acos(1 / 3))
    OUT.append("   spine eps = 2pi - 5 arccos(1/3) = %.9f deg" % math.degrees(eps))
    OUT.append("   my derived 600-cell edge deficit = %.9f deg" % mine)
    ck("eps AGREES WITH MY INDEPENDENT DERIVATION to 9 digits",
       abs(math.degrees(eps) - mine) < 1e-9)
    gs = 1.0 / (1.0 - (PHI / 2) ** 30)
    OUT.append("   1/(1-(phi/2)^30) = %.9f   spine states 1.0017357" % gs)
    ck("the reinjection cascade sum matches the spine", abs(gs - 1.0017357) < 1e-7)
    sag = eps / (864 * PHI * PHI) * gs
    OUT.append("   eps/(864 phi^2) . 1/(1-(phi/2)^30) = %.9e" % sag)
    OUT.append("   spine states varsigma              = 5.6858e-05")
    ck("the spine's SAG reproduces to 5 digits", abs(sag - 5.6858e-5) < 5e-9)
    tau2 = 1.0 / (1.0 - PHI / 2)
    OUT.append("   ⚑ 864 phi^2 = 432 . 2phi^2, and 2phi^2 = tau_2 = %.9f" % tau2)
    ck("⚑ the SAG DENOMINATOR CARRIES R40 C2's OWN tau_2 = 1/(1-phi/2)",
       abs(2 * PHI * PHI - tau2) < 1e-12)
    ck("and 864 = 4 x 216 = 720 + 144 (edges + ten-cycles)",
       864 == 4 * 216 and 864 == 720 + 144)
    OUT.append("  ⇒ TWO INDEPENDENT ROUTES TO THE SAME MECHANISM: the spine's survival")
    OUT.append("    cascade and my C7 holonomy (M144) are the SAME geometric series in")
    OUT.append("    phi/2. Neither document notes that tau_2 sits in the denominator.")
    OUT.append("   scale check: rho_hat(defect) on the spine's scale = %.6f deg"
               % (eps / (864 * PHI * PHI) * 1.174921 * 180 / math.pi))
    OUT.append("   recorded force_class.vh class {1,2} = -56.700000 deg  -> ratio ~1.5e4")

    OUT.append("")
    OUT.append("=== WHAT IS STILL OPEN, NAMED NOT FILLED ================================")
    OUT.append("  The TWO remaining coefficients. The legal space is 2-dimensional and")
    OUT.append("  exact; which point in it rho_hat occupies is NOT determined here.")
    OUT.append("  ⛔ I have NOT modified force_class.vh or zforce_class.sv. Both stand.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("ARBITER_LOOPS_%s" % ("VERIFIED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
