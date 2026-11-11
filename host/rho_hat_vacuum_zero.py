#!/usr/bin/env python3
# =====================================================================================
# rho_hat_vacuum_zero.py -- THE GEOMETRY CHOOSES: rho_hat_e IS IDENTICALLY ZERO IN VACUUM.
#
# CO: "The geometry chooses for itself."
#
# M153 ended with "the corpus does not specify rho_e per edge, so rho_hat_e is a
# 24-dimensional unknown and I am not choosing." THAT WAS WAITING FOR A SPECIFICATION THAT
# IS NOT NEEDED. The geometry determines it, completely:
#
#   F1: "the overlap |<a,b>|^2 is the native ('Born') probability amplitude, derived cold."
#       AN EDGE IS A PAIR, so the pair fixes the state. No choice enters.
#   F5: the edge's intrinsic element is the transport s = b.abar.
#   MEASURED: the carrier's own translations q -> g.q.h carry ONE edge to ALL 720.
#             Every edge's transport has order 10 and the SAME exact Re = (0,1)/2 = phi/2.
#
# ⇒⇒ rho_hat_e = S(rho_e||Haar) - <S> IS IDENTICALLY ZERO IN VACUUM. The 24 tick-classes
#   are NOT free parameters -- THEY ARE ALL ZERO. There was never a 24-dimensional unknown.
#   F11's "flat vacuum, sources are the deviation" IS this statement.
#
# ⛔ AND THE ZERO IS SHOWN STRUCTURAL, NOT NUMERICAL. The float entropy spread reads
#   2.22e-16, which is the double floor and proves nothing -- I have already once reported
#   a float residue (5.77e-15) as a property of C7 (M144), and M133's whole lesson is that
#   two kinds of zero look alike. THE EXACT CLAIM IS A MULTISET IDENTITY IN INTEGERS.
#
# ⚑ AND THE MULTISET IS zdot.sv's NINE SHELLS -- the vacuum state is read by a module
#   already built at 162 CLB LUT / 0 CARRY8 / 0 DSP.
# =====================================================================================
import os
import sys
import math
from collections import Counter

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
OUT, GATES = [], []

SHELL = {(4, 0): '+1', (0, 2): '+phi/2', (2, 0): '+1/2', (-2, 2): '+1/(2phi)',
         (0, 0): '0', (-4, 0): '-1', (0, -2): '-phi/2', (-2, 0): '-1/2',
         (2, -2): '-1/(2phi)'}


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


def born_multiset(s_idx):
    """The EXACT multiset of Born numerators 4<g,s> over all 120 carrier elements."""
    return tuple(sorted(Counter(zdot(NODES[g], NODES[s_idx])
                                for g in range(N)).items()))


def main():
    OUT.append("=== THE GEOMETRY CHOOSES: rho_hat_e == 0 IN VACUUM =====================")

    adj = [[j for j in range(N) if zdot(NODES[i], NODES[j]) == (0, 2)]
           for i in range(N)]
    und = sorted(set(frozenset((i, j)) for i in range(N) for j in adj[i]),
                 key=lambda s: sorted(s))
    ck("720 undirected edges at <p,q> = phi/2, valence 12",
       len(und) == 720 and all(len(a) == 12 for a in adj))

    # ---- EDGE-TRANSITIVITY under the carrier's OWN translations
    OUT.append("")
    OUT.append("--- EDGE-TRANSITIVITY UNDER q -> g.q.h --------------------------------")
    a0, b0 = tuple(und[0])
    orb = set()
    for g in range(N):
        for h in range(N):
            ga = IDX[tuple(map(tuple, qm(qm(NODES[g], NODES[a0]), NODES[h])))]
            gb = IDX[tuple(map(tuple, qm(qm(NODES[g], NODES[b0]), NODES[h])))]
            orb.add(frozenset((ga, gb)))
    OUT.append("   orbit of ONE edge : %d of %d" % (len(orb), len(und)))
    ck("the carrier's translations are EDGE-TRANSITIVE, 720/720",
       len(orb) == len(und), "so no edge is distinguishable from any other")

    # ---- the intrinsic datum of an edge (F5's transport)
    OUT.append("")
    OUT.append("--- F5: THE EDGE'S INTRINSIC ELEMENT s = b.abar -----------------------")
    ords, res = Counter(), set()
    for e in und:
        a, b = tuple(e)
        s = qm(NODES[b], qc(NODES[a]))
        ords[zphi.qorder(s)] += 1
        res.add(s[0])
    OUT.append("   transport orders : %s" % dict(ords))
    OUT.append("   transport Re as exact Z[phi] pairs /2 : %s" % sorted(res))
    ck("every edge's transport has order 10, all 720", dict(ords) == {10: 720})
    ck("every edge's transport Re is the SAME exact pair (0,1)/2 = phi/2",
       res == {(0, 1)})

    # ---- ⛔ THE EXACT CLAIM: one Born multiset, in integers
    OUT.append("")
    OUT.append("--- ⛔ THE EXACT CLAIM: ONE BORN MULTISET, IN INTEGERS -----------------")
    sigs = set()
    for e in und:
        a, b = tuple(e)
        s = IDX[tuple(map(tuple, qm(NODES[b], qc(NODES[a]))))]
        sigs.add(born_multiset(s))
    OUT.append("   distinct exact Born multisets over the 720 edges : %d" % len(sigs))
    ck("EVERY edge has the SAME EXACT Born multiset, 720/720", len(sigs) == 1,
       "exact integers -- NOT a float comparison")
    ms = list(sigs)[0]
    OUT.append("   the single multiset, as Z[phi] pairs over 4 -> count -> shell:")
    for pair, c in ms:
        OUT.append("      %-10s %3d   %s" % (str(pair), c, SHELL.get(pair, '??')))
    OUT.append("      total %d" % sum(c for _, c in ms))
    ck("the multiset totals exactly 120", sum(c for _, c in ms) == N)
    ck("⚑ and it IS zdot.sv's NINE SHELLS -- the 600-cell shell census",
       sorted(p for p, _ in ms) == sorted(SHELL),
       "1+12+20+12+30+12+20+12+1 = 120, already built at 162 LUT")
    ck("the census is 1,12,20,12,30,12,20,12,1",
       sorted(c for _, c in ms) == sorted([1, 12, 20, 12, 30, 12, 20, 12, 1]))

    # ---- ⛔ MY FIRST CONTROL DID NOT DISCRIMINATE, AND THE FIX IS THE REAL FINDING
    OUT.append("")
    OUT.append("--- ⛔ MY FIRST CONTROL FAILED TO DISCRIMINATE ------------------------")
    OUT.append("  I wrote: \"a SECOND-SHELL pair must differ\". It DOES NOT:")
    sec = next((i, j) for i in range(N) for j in range(N)
               if zdot(NODES[i], NODES[j]) == (2, 0))
    s2 = IDX[tuple(map(tuple, qm(NODES[sec[1]], qc(NODES[sec[0]]))))]
    ck("a second-shell pair has the SAME Born multiset as an edge",
       born_multiset(s2) == ms,
       "my control was wrong; the gate would have passed on the ORDER alone")
    # and the reason is more basic than edge-transitivity
    allsame = len({born_multiset(s) for s in range(N)}) == 1
    OUT.append("   distinct Born multisets over ALL 120 carrier elements : %d"
               % len({born_multiset(s) for s in range(N)}))
    ck("⚑ THE MULTISET IS THE SAME FOR *EVERY* CARRIER ELEMENT", allsame,
       "GROUP HOMOGENEITY (left-translation), not edge-transitivity")
    OUT.append("  ⇒⇒ THE REAL MECHANISM IS THAT 2I IS A GROUP: the shell census around")
    OUT.append("     any element is the same by left-translation. So the Born-from-")
    OUT.append("     transport construction returns S = const for ANY element, and")
    OUT.append("     rho_hat == 0 FOLLOWS WITHOUT NEEDING EDGE-TRANSITIVITY AT ALL.")
    OUT.append("     Edge-transitivity is TRUE (720/720, measured above) but it is not")
    OUT.append("     what forces the zero. I had the right answer for a weaker reason.")

    # ---- ⛔ THE CONTROL THAT ACTUALLY MATTERS: CAN THIS PIPELINE PRODUCE NONZERO?
    OUT.append("")
    OUT.append("--- ⛔⛔ THE CONTROL THAT MATTERS: CAN THE PIPELINE READ NONZERO? -----")
    OUT.append("  \"rho_hat = 0\" is worthless if my entropy function returns 0 for")
    OUT.append("  everything. A DEFECT-BEARING distribution must read NONZERO.")

    def S_of(p):
        t = sum(p)
        s = 0.0
        for x in p:
            if x > 0:
                s += (x / t) * math.log((x / t) * N)
        return s

    uni = [1.0] * N
    S_uni = S_of(uni)
    defect = [1.0] * N
    defect[0] = 4.0                     # C7's e_defect shape: one node weighted
    S_def = S_of(defect)
    OUT.append("   S(uniform || Haar)          = %.15f   (must be EXACTLY 0)" % S_uni)
    OUT.append("   S(one-node defect || Haar)  = %.15f   (must be > 0)" % S_def)
    ck("POSITIVE CONTROL: Haar itself reads EXACTLY 0", abs(S_uni) < 1e-15)
    ck("POSITIVE CONTROL: a DEFECT reads NONZERO -- the pipeline CAN see structure",
       S_def > 1e-6, "%.6f -- so the vacuum zero is a result, not a dead function"
       % S_def)
    OUT.append("   ⇒ the vacuum zero is a PROPERTY OF THE VACUUM, not of my code.")

    # ---- the entropy, with its float floor LABELLED
    OUT.append("")
    OUT.append("--- THE ENTROPY ITSELF (float, and its spread IS the double floor) ----")
    Ss = []
    for e in und:
        a, b = tuple(e)
        s = IDX[tuple(map(tuple, qm(NODES[b], qc(NODES[a]))))]
        num = []
        for g in range(N):
            r = zdot(NODES[g], NODES[s])
            v = (r[0] + r[1] * PHI) / 4.0
            num.append(v * v)
        tot = sum(num)
        S = 0.0
        for x in num:
            p = x / tot
            if p > 0:
                S += p * math.log(p * N)
        Ss.append(S)
    mn, mx = min(Ss), max(Ss)
    OUT.append("   S(rho_e||Haar) min %.15f" % mn)
    OUT.append("                  max %.15f" % mx)
    OUT.append("                  spread %.3e   <- THE DOUBLE FLOOR, not the result"
               % (mx - mn))
    ck("the float spread is at the double floor (< 1e-15)", mx - mn < 1e-15,
       "⛔ this is NOT the proof -- the multiset identity above is")
    OUT.append("   ⇒ rho_hat_e = S - <S> == 0 on all 720 edges. STRUCTURAL, because the")
    OUT.append("     multiset is identical IN INTEGERS -- M133's distinction, and I have")
    OUT.append("     already once reported a float residue as a property (M144's 5.77e-15).")

    OUT.append("")
    OUT.append("=== WHAT THIS CLOSES AND WHAT IT CONVICTS =============================")
    OUT.append("  ⚑ CLOSES M153's OPEN ITEM, by measurement rather than by waiting for a")
    OUT.append("    specification: rho_hat_e IN VACUUM IS NOT A 24-DIMENSIONAL UNKNOWN.")
    OUT.append("    IT IS ZERO, FORCED, WITH NO FREE DIMENSIONS. The geometry chose.")
    OUT.append("  ⚑ AND THE VACUUM STATE IS READ BY A MODULE ALREADY BUILT: the Born")
    OUT.append("    multiset IS zdot's nine shells, 162 LUT / 0 CARRY8 / 0 DSP.")
    OUT.append("  ⇒ ALL STRUCTURE IS THE DEFECT RESPONSE -- C7, already holonomic as a")
    OUT.append("    geometric series at phi/2 (M144). Vacuum is flat; deviation is matter.")
    OUT.append("")
    OUT.append("  ⛔ AND IT CONVICTS force_class.vh A FOURTH TIME. A per-node-CLASS")
    OUT.append("    CONSTANT table is STATE-INDEPENDENT, hence a VACUUM quantity -- and")
    OUT.append("    vacuum rho_hat is ZERO. So its four NONZERO values cannot be vacuum")
    OUT.append("    rho_hat. Four independent defects now: ILLEGAL by F15 (696/5), FALSELY")
    OUT.append("    PRECISE (59,016x), WRONG CARRIER (node for an edge quantity), and")
    OUT.append("    NONZERO WHERE VACUUM FORCES ZERO. Reported, NOT acted on -- the table")
    OUT.append("    is still the live path and changing it is the CO's call.")
    OUT.append("  ⚠ THIS SAYS NOTHING ABOUT A DEFECT-BEARING STATE. It fixes the vacuum.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("RHO_HAT_VACUUM_%s" % ("ZERO" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
