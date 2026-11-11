#!/usr/bin/env python3
# =====================================================================================
# gauge_fillout.py -- F14's ANOMALY CONDITION, and su(2)_L (WHICH IS ALREADY THE TICK).
#
# CO: "lets get that anomoly condition and the su(2)_L built."
#
# ⚑⚑ su(2)_L DID NOT NEED BUILDING AND THIS FILE SHOWS WHY. Measured first:
#       C^6  == L(g5)   exactly       ord L(g5) = 5
#       C^25 == R(g6)   exactly       ord R(g6) = 6
#       [L(g), R(h)] = 0              zero violations
#   F13: "su(2)_L = left-fundamental doublet (j=1/2) on H = C^2" and "su(2)_R is the
#   right/EM candidate". BOTH ARE POWERS OF THE TICK -- already in ztick8, 0 LUT, 0 new
#   state. Writing an su2_left.sv would be a SECOND COPY OF C^6.
#   ⇒ The assessment gate's own rule, applied to me: "If the honest answer to NECESSITY is
#     'the geometry already has it', the correct action is NOT to write the file. It is to
#     say so and stop."
#
# ⛔⛔ CORRECTED `111314Z`: F14's ANOMALY IS "CONDITIONAL ON CONTENT (K2)" AND **F14** DOES
#   NOT STATE THE CONTENT -- BUT R27 DOES, AND I ONLY READ F14. R27's verification line names
#   (Q,L,u_c,d_c,e_c) with Y6 = {+1,-3,-4,+2,+6} and both sums vanish (verified in
#   pf/hypercharge.py: 15 states, Sum mult.Y6 = 0 and Sum mult.Y6^3 = 0).
#   ⇒ THE REFUSAL BELOW STILL STANDS, FOR A BETTER REASON: that content is SM-NAMED, so
#     ENGINE RULE 3 makes it a COMPARISON and never a derivation step. The reason is not
#     "no content is stated" -- it is "the stated content is SM".
#   THE ORIGINAL WORDING, KEPT: The hazard is fitting: I could SELECT a multiplet content that makes the sums
#   vanish and report "anomaly-free". So this is ENUMERATION, NOT SELECTION -- the COUNT of
#   satisfying contents is the output. A condition most contents satisfy is NOT EVIDENCE,
#   and saying so is the result.
#
# ⚠ F13's CAVEAT IS CARRIED, NOT DROPPED: "L a homomorphism / R an anti-homomorphism holds
#   for EVERY non-abelian group and does not by itself select physical LEFT-handedness ...
#   the identification with observed weak parity violation is COMPARISON, not a forcing."
#   Nothing here is called handedness or parity. The bit stays named DUALITY.
# ⛔ NO MASS, NO ENERGY, NO ELECTRIC CHARGE. F14: "Q = T3 + Y is MASS-FOUNDED and NOT used."
# =====================================================================================
import os
import sys
import itertools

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
    OUT.append("  [%s] %-56s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


def Lp(g):
    return [IDX[tuple(map(tuple, qm(NODES[g], v)))] for v in NODES]


def Rp(h):
    return [IDX[tuple(map(tuple, qm(v, NODES[h])))] for v in NODES]


def comp(p, q):
    return [p[q[i]] for i in range(N)]


def power(P, k):
    X = IDENT[:]
    for _ in range(k):
        X = comp(P, X)
    return X


def main():
    # =================================================================
    # PART 1 -- su(2)_L IS A POWER OF THE TICK
    # =================================================================
    OUT.append("=== PART 1: su(2)_L IS ALREADY THE TICK (F13) ==========================")
    g5 = next(i for i in range(N) if ORD[i] == 5)
    g6 = next(i for i in range(N) if ORD[i] == 6)
    TICK = [IDX[tuple(map(tuple, qm(qm(NODES[g5], v), NODES[g6])))] for v in NODES]
    L5, R6 = Lp(g5), Rp(g6)

    ck("C^6 == L(g5) as a FULL permutation of all 120", power(TICK, 6) == L5)
    ck("C^25 == R(g6) as a FULL permutation of all 120", power(TICK, 25) == R6)
    oL = next(k for k in range(1, 40) if power(L5, k) == IDENT)
    oR = next(k for k in range(1, 40) if power(R6, k) == IDENT)
    OUT.append("   ord L(g5) = %d   ord R(g6) = %d   ord C = %d"
               % (oL, oR, next(k for k in range(1, 40) if power(TICK, k) == IDENT)))
    ck("ord L(g5) = 5 and ord R(g6) = 6, and 5.6 = 30 = ord C",
       oL == 5 and oR == 6 and oL * oR == 30)
    OUT.append("  ⇒ su(2)_L AND su(2)_R ARE POWERS OF THE TICK. Already in ztick8: 0 LUT,")
    OUT.append("    0 new state. NO MODULE IS WRITTEN -- it would be a copy of C^6.")

    # the tensor-factor statement: left and right translations COMMUTE, exhaustively
    OUT.append("")
    OUT.append("--- F13: [L, R] = 0 -- the tensor-factor statement, EXHAUSTIVE ---------")
    viol = 0
    Ls = [Lp(g) for g in range(N)]
    Rs = [Rp(h) for h in range(N)]
    for g in range(N):
        for h in range(N):
            if comp(Ls[g], Rs[h]) != comp(Rs[h], Ls[g]):
                viol += 1
    ck("[L(g), R(h)] = 0 on ALL 14,400 ordered pairs", viol == 0,
       "%d violations" % viol)

    # L is a HOMOMORPHISM, R is an ANTI-homomorphism -- F13's actual content
    OUT.append("")
    OUT.append("--- F13: L(gh) = L(g)L(h) ; R(gh) = R(h)R(g)  (ANTI) ------------------")
    hom = anti = 0
    bad_anti_as_hom = 0
    for g in range(N):
        for h in range(N):
            gh = IDX[tuple(map(tuple, qm(NODES[g], NODES[h])))]
            if Ls[gh] == comp(Ls[g], Ls[h]):
                hom += 1
            if Rs[gh] == comp(Rs[h], Rs[g]):
                anti += 1
            if Rs[gh] == comp(Rs[g], Rs[h]):
                bad_anti_as_hom += 1
    ck("L is a HOMOMORPHISM on all 14,400 pairs", hom == N * N, "%d/14400" % hom)
    ck("R is an ANTI-homomorphism on all 14,400 pairs", anti == N * N,
       "%d/14400" % anti)
    OUT.append("   ⛔ PLANTED FAULT (a): R treated as a HOMOMORPHISM matched %d/14400"
               % bad_anti_as_hom)
    ck("fault (a) FIRES: R is NOT a homomorphism (so the test has content)",
       bad_anti_as_hom < N * N,
       "a gate that passed both ways would be testing nothing")
    OUT.append("   ⛔ PLANTED FAULT (b): C^7 as L(g5) -> %s"
               % ("MATCHED (did not fire)" if power(TICK, 7) == L5 else "FIRES"))
    ck("fault (b) FIRES: a wrong tick power is not L(g5)", power(TICK, 7) != L5)
    OUT.append("  ⚠ F13's OWN CAVEAT, CARRIED: L-hom / R-antihom \"holds for EVERY")
    OUT.append("    non-abelian group and does not by itself select physical LEFT-")
    OUT.append("    handedness ... the identification with observed weak parity violation")
    OUT.append("    is COMPARISON, not a forcing.\" Nothing here is called parity.")

    # =================================================================
    # PART 2 -- F14's ANOMALY CONDITION, BY ENUMERATION
    # =================================================================
    OUT.append("")
    OUT.append("=== PART 2: F14's ANOMALY CONDITION, ENUMERATED NOT FITTED =============")
    OUT.append("  F14: Y6 = -(2t + 3w) mod 6,  t in Z/3 (triality), w in Z/2 (duality)")
    OUT.append("  and it grades Sum Y6 = Sum Y6^3 = 0 as CONDITIONAL ON CONTENT (K2).")
    OUT.append("")
    # the clock collapse zeweak.sv claims -- re-verified here
    mism = sum(1 for k in range(30)
               if (k % 6) != (-(2 * (k % 3) + 3 * (k % 2))) % 6)
    ck("(k mod 6) == -(2(k mod 3) + 3(k mod 2)) mod 6 over 30 phases",
       mism == 0, "%d mismatches -- Y6 IS the tick phase mod 6" % mism)

    OUT.append("")
    OUT.append("   t  w   Y6 = -(2t+3w) mod 6")
    grad = []
    for t in range(3):
        for w in range(2):
            y = (-(2 * t + 3 * w)) % 6
            grad.append(((t, w), y))
            OUT.append("   %d  %d   %d" % (t, w, y))
    ys = [y for _, y in grad]
    ck("Y6 over the six gradings is a COMPLETE residue system mod 6",
       sorted(ys) == [0, 1, 2, 3, 4, 5])

    # ⛔ BOTH balanced conventions -- a cubic sum needs integer representatives
    OUT.append("")
    OUT.append("--- THE PLAIN SIX RESIDUES, IN BOTH SIGNED CONVENTIONS -----------------")
    OUT.append("  ⛔ Y6 lives in Z/6; a CUBIC sum needs INTEGER representatives, so the")
    OUT.append("    answer can depend on the balanced range. Both are computed. If the")
    OUT.append("    verdict depended on the choice THAT would be the finding (M146's")
    OUT.append("    clock mismatch, same class). Reported side by side, not picked.")
    conv = {}
    for name, lo in (("-3..2", -3), ("-2..3", -2)):
        rep = [((y - lo) % 6) + lo for y in ys]
        conv[name] = rep
        OUT.append("   %-6s reps %-22s Sum = %-5d Sum^3 = %d"
                   % (name, str(rep), sum(rep), sum(r ** 3 for r in rep)))
    ck("the PLAIN six residues are NOT anomaly-free in either convention",
       all(sum(r) != 0 or sum(x ** 3 for x in r) != 0 for r in conv.values()),
       "zeweak.sv's header says 15 / 225 unsigned; signed it is +-3 / +-27")

    # ⛔ ENUMERATION: how RESTRICTIVE is the condition?
    OUT.append("")
    OUT.append("--- ⛔ ENUMERATION, NOT SELECTION: HOW RESTRICTIVE IS IT? --------------")
    for name, rep in conv.items():
        BOUND = 4
        sols = []
        for nvec in itertools.product(range(BOUND + 1), repeat=6):
            if sum(nvec) == 0:
                continue
            if sum(n * r for n, r in zip(nvec, rep)) == 0 and \
               sum(n * r ** 3 for n, r in zip(nvec, rep)) == 0:
                sols.append(nvec)
        total = (BOUND + 1) ** 6 - 1
        OUT.append("   convention %-6s : %d of %d contents with multiplicities 0..%d"
                   % (name, len(sols), total, BOUND))
        OUT.append("        satisfy BOTH Sum Y6 = 0 AND Sum Y6^3 = 0   (%.2f%%)"
                   % (100.0 * len(sols) / total))
        mins = sorted(sols, key=lambda v: (sum(v), v))[:4]
        for m in mins:
            OUT.append("        minimal: n = %s   (total %d states)" % (str(m), sum(m)))
        conv[name] = (rep, len(sols), total)
    frac = max(conv[k][1] / conv[k][2] for k in conv)
    ck("the anomaly condition IS restrictive (< 5% of bounded contents pass)",
       frac < 0.05, "worst %.2f%% pass -- so it is NOT vacuous" % (100 * frac))
    OUT.append("  ⇒ THE CONDITION IS NOT VACUOUS, SO IT CARRIES INFORMATION -- but F14")
    OUT.append("    still does not state WHICH content, so this file does NOT report")
    OUT.append("    'anomaly-free'. It reports that solutions exist and are rare, and")
    OUT.append("    that CHOOSING one would be fitting.")

    # the one content the corpus DOES name: the central-character split
    OUT.append("")
    OUT.append("--- THE ONE CONTENT THE CORPUS NAMES: the central-character split ------")
    OUT.append("  F14: \"the central character splits vector {1,3,3',4,5} / spinor")
    OUT.append("  {2,2',4',6}\". w is FORCED by that split; t is NOT stated per irrep.")
    dims_v = [1, 3, 3, 4, 5]
    dims_s = [2, 2, 4, 6]
    OUT.append("   vector dims %s  (sum %d)   spinor dims %s  (sum %d)"
               % (dims_v, sum(dims_v), dims_s, sum(dims_s)))
    ck("vector dims sum to 16 and spinor dims to 14, totalling 30",
       sum(dims_v) == 16 and sum(dims_s) == 14 and sum(dims_v) + sum(dims_s) == 30)
    ck("sum of ALL NINE squared dims is 120 = |2I| (the regular rep)",
       sum(d * d for d in dims_v + dims_s) == 120)
    # how many triality assignments make this content anomaly-free?
    y_of = {}
    for (t, w), y in grad:
        y_of[(t, w)] = ((y - (-3)) % 6) - 3

    # ⛔ I TEST ONLY CONTENTS THE CORPUS NAMES FOR ITS OWN REASONS. Searching the space of
    #   subsets for one that vanishes IS the fit the work order forbids; checking sets that
    #   F12/F14/F15 define independently is not.
    named = [
        ("ALL NINE irreps", [(1, 0), (3, 0), (3, 0), (4, 0), (5, 0),
                             (2, 1), (2, 1), (4, 1), (6, 1)], "F14 central-char split"),
        ("MATTER LATTICE {1,3,3',5}", [(1, 0), (3, 0), (3, 0), (5, 0)],
         "F12 conj rep = 1+3+3'+5, dims 12; F15's mass law lives here"),
        ("VECTOR {1,3,3',4,5}", [(1, 0), (3, 0), (3, 0), (4, 0), (5, 0)],
         "F14's vector half alone"),
        ("SPINOR {2,2',4',6}", [(2, 1), (2, 1), (4, 1), (6, 1)],
         "F14's spinor half alone"),
    ]
    OUT.append("")
    OUT.append("   content                      dims  triality assignments giving")
    OUT.append("                                sum   Sum d.Y6 = Sum d.Y6^3 = 0")
    any_hit = False
    results = {}
    for label, content, why in named:
        k = len(content)
        hits = 0
        tries = 0
        for ts in itertools.product(range(3), repeat=k):
            tries += 1
            s1 = s3 = 0
            for idx, (d, w) in enumerate(content):
                yy = y_of[(ts[idx], w)]
                s1 += d * yy
                s3 += d * yy ** 3
            if s1 == 0 and s3 == 0:
                hits += 1
        results[label] = (hits, tries)
        any_hit = any_hit or hits > 0
        OUT.append("   %-28s %4d   %5d of %-6d  (%.2f%%)"
                   % (label, sum(d for d, _ in content), hits, tries,
                      100.0 * hits / tries))
        OUT.append("        %s" % why)
    ck("at least ONE corpus-named content admits an anomaly-free assignment",
       any_hit,
       "if none did, F14's anomaly claim would fail on every content it names")
    OUT.append("")
    if results["ALL NINE irreps"][0] == 0:
        OUT.append("  ⛔⛔ HARD NEGATIVE, AND IT IS THE RESULT: over ALL NINE IRREPS with w")
        OUT.append("    forced by the central character, ZERO of 19,683 triality")
        OUT.append("    assignments satisfy BOTH sums. So F14's \"chiral content is")
        OUT.append("    anomaly-free\" CANNOT mean the full nine-irrep content, weighted")
        OUT.append("    by dimension, under this Y6. Either the content is a SUBSET, or")
        OUT.append("    the weighting is not by dimension, or t is not free per irrep.")
    OUT.append("  ⛔ AND THIS IS WHERE I STOP. F14 does not state t per irrep, so I")
    OUT.append("    CANNOT say which assignment is physical -- and picking one that works")
    OUT.append("    is exactly the fit the work order forbids. I tested only contents the")
    OUT.append("    corpus defines for ITS OWN reasons; I did not search for a set that")
    OUT.append("    vanishes.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("GAUGE_FILLOUT_%s" % ("MEASURED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
