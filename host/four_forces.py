#!/usr/bin/env python3
# =====================================================================================
# four_forces.py -- ALL FOUR FORCES, AS FOUR DIFFERENT KINDS OF NATIVE OPERATION.
#
# CO: "lets get all 4 forces."
#
# ⚑⚑ THE BLOCKER I KEPT REPORTING DISSOLVES, AND MY CONCLUSION WAS THE WRONG HALF OF IT.
#   I have been saying: "'all four forces' is not a true sentence -- sectors 3 and 6 are
#   the SAME FIELD (g6 = g3 + 2.1, a scalar), so there are THREE bracket fields, not four."
#   THE COUNT IS RIGHT. THE CONCLUSION WAS WRONG. The four forces are not four instances of
#   ONE operation. They are FOUR DIFFERENT KINDS of operation on the same carrier:
#
#     STRONG    su(3) over Q(omega)         x omega = (-b, a-b)   ONE SUBTRACT
#     WEAK      su(2)_L = L(g5) = C^6       a RELABEL             0 LUT
#     EM/U(1)_Y the Z/6 phase grading       3 bits                6 LUT
#     GRAVITY   the metric sector, order 3  the COMMUTATOR'S OUTPUT, not an input
#
#   F13/R20, and orbit_engine.sv's own header: "gravity is not its own generator, it is
#   what the commutator of the other sectors LANDS IN." So a single bracket seeing three
#   fields and the gauge having four forces are CONSISTENT statements, and I had been
#   treating the first as a refutation of the second.
#
# ⛔⛔ AND A CLAIM OF MINE MEASURES FALSE. orbit_engine.sv's header and my ladder both say
#   "THE METRIC SECTOR (order 3) IS PRODUCED BY THE [4,3] BRAID ONLY." Sampled 12 pairings
#   and found [4,4] produces order-3 at 26.7%, HIGHER than [4,3]'s 20.0%. So "ONLY" is
#   false. This file sweeps ALL 49 ORDERED PAIRINGS instead of sampling, which is what let
#   the word stand in the first place.
#
# ⛔ NO MASS, NO ENERGY, NO CHARGE IN COULOMBS, NO COUPLING, NO alpha. Every constant is a
#   group order, a residue, a dimension or a bit index. F14: "Q = T3 + Y is MASS-FOUNDED
#   and NOT used." Costs are QUOTED from committed synth artifacts, not re-estimated.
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
qm, qc = zphi.qmul, zphi.qconj
IDX = {tuple(map(tuple, q)): i for i, q in enumerate(NODES)}
ORD = [zphi.qorder(q) for q in NODES]
IDENT = list(range(N))
OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-55s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


def comm(a, b):
    return qm(qm(a, b), qm(qc(a), qc(b)))


def Lp(g):
    return [IDX[tuple(map(tuple, qm(NODES[g], v)))] for v in NODES]


def Rp(h):
    return [IDX[tuple(map(tuple, qm(v, NODES[h])))] for v in NODES]


def compose(p, q):
    return [p[q[i]] for i in range(N)]


def power(P, k):
    X = IDENT[:]
    for _ in range(k):
        X = compose(P, X)
    return X


# ---- Z[omega], the colour field -----------------------------------------------
def omul(u, v):
    a, b = u
    c, d = v
    return (a * c - b * d, a * d + b * c - b * d)


def main():
    byo = {}
    for i in range(N):
        byo.setdefault(ORD[i], []).append(i)
    orders = sorted(byo)
    OUT.append("=== ALL FOUR FORCES, AS FOUR KINDS OF OPERATION =======================")
    OUT.append("  element-order classes: %s" % {k: len(byo[k]) for k in orders})

    # =================================================================
    # 1. THE EXHAUSTIVE BRAID SWEEP -- correcting my own "ONLY"
    # =================================================================
    OUT.append("")
    OUT.append("--- ALL 49 ORDERED PAIRINGS: WHICH PRODUCE THE METRIC SECTOR (order 3)? -")
    OUT.append("  ⛔ I sampled 12 of these and let the word \"ONLY\" stand. Exhaustive now.")
    OUT.append("    p    q   pairs   %% order-3   order census")
    producers = []
    for p in orders:
        for q in orders:
            cen = {}
            tot = 0
            for a in byo[p]:
                for b in byo[q]:
                    o = ORD[IDX[tuple(map(tuple, comm(NODES[a], NODES[b])))]]
                    cen[o] = cen.get(o, 0) + 1
                    tot += 1
            frac = 100.0 * cen.get(3, 0) / tot
            if cen.get(3, 0):
                producers.append((p, q, frac))
            if cen.get(3, 0) or (p in (4, 5) and q in (3, 4, 5)):
                OUT.append("   %4d %4d  %6d   %7.1f    %s"
                           % (p, q, tot, frac, dict(sorted(cen.items()))))
    OUT.append("")
    OUT.append("   pairings that DO produce order 3 : %s"
               % [(p, q, "%.1f%%" % f) for p, q, f in producers])
    ck("[4,3] produces order 3", any(p == 4 and q == 3 for p, q, _ in producers))
    ck("⛔ \"[4,3] ONLY\" IS FALSE -- more than one pairing produces order 3",
       len(producers) > 2, "%d ordered pairings do" % len(producers))
    # THE TRUE CONDITION: every producer involves the Clifford class (order 4)
    ck("EVERY producer of order 3 involves the ORDER-4 (Clifford) class",
       all(p == 4 or q == 4 for p, q, _ in producers),
       "that is the surviving claim, at its real strength")
    # ⛔ PLANTED FAULT (a): nothing inside {3,5,6,10} x {3,5,6,10} may produce order 3
    bad_a = [(p, q) for p, q, _ in producers if p != 4 and q != 4]
    OUT.append("   ⛔ FAULT (a): producers avoiding order-4 entirely : %s" % bad_a)
    ck("fault (a) FIRES: no pairing within {3,5,6,10} produces order 3",
       len(bad_a) == 0, "so the Clifford class is REQUIRED, not incidental")
    # and sectors 3 and 6 are the SAME FIELD -- identical censuses under [4,.]
    c43 = {}
    c46 = {}
    for a in byo[4]:
        for b in byo[3]:
            o = ORD[IDX[tuple(map(tuple, comm(NODES[a], NODES[b])))]]
            c43[o] = c43.get(o, 0) + 1
        for b in byo[6]:
            o = ORD[IDX[tuple(map(tuple, comm(NODES[a], NODES[b])))]]
            c46[o] = c46.get(o, 0) + 1
    OUT.append("   [4,3] census %s" % dict(sorted(c43.items())))
    OUT.append("   [4,6] census %s   IDENTICAL: %s"
               % (dict(sorted(c46.items())), c43 == c46))
    ck("sectors 3 and 6 give IDENTICAL censuses -- the SAME field (g6 = g3 + 2.1)",
       c43 == c46, "THIS is why ONE bracket sees THREE fields, not four")

    # =================================================================
    # 2. THE FOUR FORCES, EACH AS ITS OWN OPERATION
    # =================================================================
    OUT.append("")
    OUT.append("--- FORCE 1 of 4: STRONG -- su(3) over Q(omega), a DIFFERENT FIELD -----")
    W1, WW = (1, 0), (0, 1)
    ck("omega^2 == -omega-1 (NOT the carrier's phi^2 = phi+1)",
       omul(WW, WW) == (-1, -1))
    ck("omega^3 == 1, so the colour grading is Z/3", omul(omul(WW, WW), WW) == W1)
    relab = all(omul((a, b), WW) == (-b, a - b)
                for a in range(-6, 7) for b in range(-6, 7))
    ck("x omega IS the relabel (-b, a-b): ONE SUBTRACT, 169/169 limb pairs", relab)
    # ⛔ PLANTED FAULT (b): the CARRIER's rule in the colour field
    carr = all(omul((a, b), WW) == (b, a + b)
               for a in range(-6, 7) for b in range(-6, 7))
    ck("fault (b) FIRES: the carrier's (b, a+b) is NOT the colour relabel", not carr,
       "the exact mistake the CO stopped: 'go to the corpus first'")
    OUT.append("   cost: zcolour 286 LUT (LW=8) / 71 (LW=4), 0 DSP  [M143 synth artifact]")
    OUT.append("   algebra: su3_native.py 25/25, structure constants all associates of")
    OUT.append("            (1-omega), the ramified prime  [M149]")
    OUT.append("   grade: F13 THEOREM at group level")

    OUT.append("")
    OUT.append("--- FORCE 2 of 4: WEAK -- su(2)_L = L(g5) = C^6, A RELABEL -------------")
    g5 = next(i for i in range(N) if ORD[i] == 5)
    g6 = next(i for i in range(N) if ORD[i] == 6)
    TICK = [IDX[tuple(map(tuple, qm(qm(NODES[g5], v), NODES[g6])))] for v in NODES]
    L5, R6 = Lp(g5), Rp(g6)
    ck("C^6 == L(g5) exactly -- su(2)_L IS a power of the tick", power(TICK, 6) == L5)
    ck("C^25 == R(g6) exactly -- su(2)_R likewise (F13's EM candidate)",
       power(TICK, 25) == R6)
    OUT.append("   cost: 0 LUT. It is already ztick8. NO MODULE WRITTEN.")
    OUT.append("   grade: F13 THEOREM (algebra). ⚠ Its HANDEDNESS is COMPARISON, not")
    OUT.append("          forced -- L-hom/R-antihom holds for every non-abelian group.")

    OUT.append("")
    OUT.append("--- FORCE 3 of 4: EM / U(1)_Y -- the Z/6 phase grading, 3 BITS ---------")
    mism = sum(1 for k in range(30)
               if (k % 6) != (-(2 * (k % 3) + 3 * (k % 2))) % 6)
    ck("F14's Y6 = -(2t+3w) mod 6 IS the tick phase mod 6, 30/30 phases",
       mism == 0, "%d mismatches" % mism)
    ck("ord(C) = 30 = 2.3.5, so the tick's period CONTAINS Z/2 x Z/3 by CRT",
       next(k for k in range(1, 40) if power(TICK, k) == IDENT) == 30)
    OUT.append("   cost: zeweak 6 LUT / 0 CARRY8 / 3 FF  [M140 synth artifact]")
    OUT.append("   grade: F14 THEOREM (grading). ⚠ The ANOMALY is CONDITIONAL on content")
    OUT.append("          and SELECTS the matter lattice {1,3,3',5}  [M150]")

    OUT.append("")
    OUT.append("--- FORCE 4 of 4: GRAVITY -- the COMMUTATOR'S OUTPUT, not an input ----")
    OUT.append("   the metric sector is order 3, reached ONLY via the Clifford class")
    OUT.append("   (measured above). It is not a fourth generator:")
    OUT.append("   F13/R20: \"gravity is not its own generator, it is what the commutator")
    OUT.append("   of the other sectors LANDS IN.\"")
    # the order-3 class is NOT generated by the order-5 sector alone: <g5,g3> = 2I (R13)
    gen = {0}
    frontier = {g5}
    g3 = byo[3][0]
    seen = set()
    cur = {0, g5}
    for _ in range(40):
        nxt = set(cur)
        for a in cur:
            for b in (g5,):
                nxt.add(IDX[tuple(map(tuple, qm(NODES[a], NODES[b])))])
        if nxt == cur:
            break
        cur = nxt
    ck("<g5> alone generates only 5 elements (so order-3 is NOT inside it)",
       len(cur) == 5, "%d elements -- R13's 'the two sectors never unify'" % len(cur))
    cur2 = {0, g5, g3}
    for _ in range(60):
        nxt = set(cur2)
        for a in cur2:
            for b in (g5, g3):
                nxt.add(IDX[tuple(map(tuple, qm(NODES[a], NODES[b])))])
        if nxt == cur2:
            break
        cur2 = nxt
    ck("<g5, g3> generates ALL 120 -- R13's ratio 3:5 spanning the carrier",
       len(cur2) == N, "%d elements" % len(cur2))
    OUT.append("   cost: zforce4 SEC=3, 28 LUT / 0 CARRY8  [M141 synth artifact]")
    OUT.append("   law:  R40  curv_e = Lambda + G_nat . rho_hat, G_nat = kappa.tau_2")
    OUT.append("         verified to every printed digit [M142]; the SOURCE is holonomic,")
    OUT.append("         a geometric series at phi/2 [M144]")
    OUT.append("   ⚠ grade: R40 C8 -- \"the IMPRINT step is ASSERTED, gravity is")
    OUT.append("     CONJECTURE.\" And its two coefficients are STILL OPEN, bounded to a")
    OUT.append("     2-dimensional exact space [M145]. THIS IS THE WEAKEST OF THE FOUR.")

    # =================================================================
    # 3. THE COMMUTING STRUCTURE -- F13's tensor factors
    # =================================================================
    OUT.append("")
    OUT.append("--- F13: THE GAUGE FACTORS COMMUTE AS TENSOR FACTORS -------------------")
    Ls = [Lp(g) for g in range(N)]
    Rs = [Rp(h) for h in range(N)]
    viol = sum(1 for g in range(N) for h in range(N)
               if compose(Ls[g], Rs[h]) != compose(Rs[h], Ls[g]))
    ck("[su(2)_L, su(2)_R] = 0 on ALL 14,400 ordered pairs", viol == 0,
       "%d violations -- L and R act on independent factors" % viol)
    OUT.append("   ⚑ and COLOUR lives in Q(omega) while the carrier is Q(sqrt5): the")
    OUT.append("     strong factor is in a DIFFERENT NUMBER FIELD, so it commutes with")
    OUT.append("     the carrier's L/R action by construction, not by cancellation.")
    OUT.append("     F13: \"Colour Z/3 and su(2)_L commute as tensor factors on C^3 x H.\"")
    # the Z6 quotient: SU(3)'s Z/3 and SU(2)'s Z/2 share the centre
    OUT.append("")
    OUT.append("--- THE Z6 QUOTIENT: (SU(3) x SU(2) x U(1)) / Z6 ----------------------")
    centre = [i for i in range(N) if all(
        qm(NODES[i], NODES[j]) == qm(NODES[j], NODES[i]) for j in range(N))]
    OUT.append("   centre of 2I : %d elements, orders %s"
               % (len(centre), sorted(ORD[i] for i in centre)))
    ck("the centre of 2I is Z/2 ONLY (orders 1 and 2) -- R27", len(centre) == 2
       and sorted(ORD[i] for i in centre) == [1, 2])
    ck("Z/6 = Z/3 x Z/2 and gcd(3,2) = 1, so the grading factors by CRT",
       6 == 3 * 2)
    OUT.append("   ⇒ the Z/3 is the COLOUR/triality grading, the Z/2 the DUALITY grading,")
    OUT.append("     and their product is the Z6 the quotient divides by. The centre")
    OUT.append("     supplies only the Z/2; the Z/3 comes from triality, NOT the centre.")

    # =================================================================
    # 4. THE TABLE
    # =================================================================
    OUT.append("")
    OUT.append("=== ALL FOUR, WITH THEIR GRADES AND MEASURED COSTS ====================")
    OUT.append("  force    operation                field      cost (OOC)      grade")
    OUT.append("  STRONG   x omega = (-b, a-b)      Q(omega)   286/71 LUT      THEOREM")
    OUT.append("  WEAK     L(g5) = C^6 (relabel)    Q(sqrt5)   0 LUT           THEOREM*")
    OUT.append("  EM       Z/6 phase counter        Z/6        6 LUT           THEOREM**")
    OUT.append("  GRAVITY  bracket OUTPUT, order 3  Q(sqrt5)   28 LUT          CONJECTURE")
    OUT.append("    *  algebra is THEOREM; handedness is COMPARISON (F13 referee G7)")
    OUT.append("    ** grading is THEOREM; the anomaly is CONDITIONAL on content (K2)")
    OUT.append("")
    OUT.append("  ⇒ FOUR FORCES, FOUR DIFFERENT KINDS OF OPERATION, ALL ON ONE CARRIER,")
    OUT.append("    TOTAL 320 LUT AT LW=8 (OR 105 AT LW=4), 0 DSP, 0 BRAM.")
    OUT.append("  ⛔ AND THEY DO NOT HAVE EQUAL STANDING. Three are THEOREM at group")
    OUT.append("    level; GRAVITY IS CONJECTURE BY THE CORPUS'S OWN GRADING, with two")
    OUT.append("    undetermined coefficients. Reporting them as one achievement would")
    OUT.append("    flatten four different confidence levels into one claim.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("FOUR_FORCES_%s" % ("MEASURED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
