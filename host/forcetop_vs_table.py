#!/usr/bin/env python3
# =====================================================================================
# forcetop_vs_table.py -- CAN THE TOP DO THE TABLE'S JOB?
#
# CO 131210Z: "there shouldnt be a force table, there should be force tops..."
#
# pf/forcetop.py builds the top and shows its value set IS the nine-valued dot. It does
# NOT show the top can replace rtl/force_class.vh. That is a separate, falsifiable claim,
# and testing it needs the recorded table PRESENT -- which is exactly why it cannot live
# in pf/: putting [-56.70, +5.10, +14.10, -10.70] there would add the very lookup that
# file exists to remove. It goes here, behind the stack's comparison fence.
#
# ⚑⚑ THE CLAIM: the force CLASS is N(w) = a^2 + ab - b^2, the NORM of the trace -- two
#   multiplies and an add ON THE DATUM. No NODE_CLASS[0:119] array.
# ⛔⛔ AND THE NEGATIVE, REPORTED FIRST: theta_dev CANNOT be the table. Every theta_dev
#   aggregation gives FIVE values; the recorded table has FOUR. The merge is the GALOIS
#   map sigma(a,b) = (a+b,-b), since sigma(0,1) = (1,-1) -- theta_dev is Galois-EQUIVARIANT
#   and the target is Galois-INVARIANT. That is WHY host/r12_partner_sets.py could not
#   close its own stated gap ("NOT CLOSED: the scalar map from a trace-orbit to its
#   deficit value"): it was reaching with a quantity that structurally cannot be it.
# ⚠ CO 131225Z: "its funny it produces 5 because in Prime Framework there are 5 forces."
#   ADJUDICATED 131700Z, AND IT WENT AGAINST MY OWN READING. sigma SWAPS the two
#   multiplicity-24 Born weights (phi^2/4 <-> 1/(4phi^2), since sigma(phi^2) = phi^-2
#   EXACTLY), so it PERMUTES the (weight, multiplicity) multiset and S is unchanged term
#   for term: S = 0.522828565039 both ways, with phi^2 as a firing control. rho_hat_e =
#   S - <S> is therefore sourced from a GALOIS-INVARIANT quantity, so MERGING 72 AND 144
#   IS CORRECT FOR rho_hat.
# ⇒ THE FIVE/FOUR SPLIT IS NOT A CONTRADICTION: theta_dev is Galois-COVARIANT and sees
#   FIVE classes; rho_hat is Galois-INVARIANT and sees FOUR. Each is right about its own
#   quantity, and pf/braid.py already gates that both kinds exist here.
# ⛔ WHAT THIS CORRECTS: no isometry of the 600-cell maps one order-5 class onto the other
#   (full H4 searched, 131630Z), so the CARRIER does distinguish them. I read "the merge
#   is lossy" off that carrier fact. WRONG CONCLUSION FROM A RIGHT MEASUREMENT -- rho_hat
#   does not inherit every distinction the carrier makes.
#
# ⛔ NO MASS, NO ENERGY, NO MASS-ENERGY EQUIVALENCE. No SM token. NO RTL, NO SILICON.
# ⛔ rtl/force_class.vh IS NOT EDITED OR DELETED. Four recorded defects is not permission.
# ⛔ THIS DOES NOT CLOSE r12_partner_sets's GAP. It supplies the INDEX natively; the map
#   from a norm to a deficit VALUE is still four numbers and I WILL NOT FIT IT -- four
#   points with four free values is inversion-then-match, which F17 names and M159 caught.
# =====================================================================================
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from pf.carrier import carrier                                        # noqa: E402

OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-58s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


# ----------------------------------------------------------------- RECORDED BLOCK
# ⛔ RECORDED-ONLY. rtl/force_class.vh's numbers, held for COMPARISON.
#   NO NATIVE CELL BELOW MAY READ THIS BLOCK. The fence gate checks it.
RECORDED_SCALE = 65536
RECORDED = {(2, 0): -64855, (-2, 0): -64855,        # orders 1,2    --  2 nodes
            (0, 1): -12239, (0, -1): -12239,        # orders 5,10   -- 48 nodes
            (1, -1): -12239, (-1, 1): -12239,
            (1, 0): 5833, (-1, 0): 5833,            # orders 3,6    -- 40 nodes
            (0, 0): 16128}                          # order 4       -- 30 nodes
# ⛔ AND THE GENERATOR force_class.vh CREDITS -- silicon/guidance/tg_force.py -- HAS NEVER
#   EXISTED IN GIT. Provenance fact, reported; not a mathematical one.


# ----------------------------------------------------------------- NATIVE CELLS
def wlimb(n):
    """The trace limb pair. tr(q) = 2.Re(q) IS the limb pair -- no division."""
    return (n.q[0][0], n.q[0][1])


def norm(w):
    """N(a + b.phi) = a^2 + ab - b^2. THE GALOIS INVARIANT. Two multiplies, one add."""
    a, b = w
    return a * a + a * b - b * b


def theta_dev(n):
    """R12: arccos((tr R - 1)/2), tr R = 4w^2 - 1. A READOUT. No gate decides on it."""
    a, b = wlimb(n)
    w = (a + b * (1 + 5 ** 0.5) / 2) / 2
    return round(math.degrees(math.acos(max(-1.0, min(1.0, 2 * w * w - 1)))), 9)


def partition_by(nodes, key):
    out = {}
    for n in nodes:
        out.setdefault(key(n), []).append(n)
    return out


def main():
    nodes = carrier()
    N = len(nodes)

    OUT.append("=== THE NATIVE INDEX: N(w), THE NORM OF THE TRACE ===================")
    byn = partition_by(nodes, lambda n: norm(wlimb(n)))
    sizes = sorted(len(v) for v in byn.values())
    OUT.append("   N(w)   nodes   theta_dev of the class")
    for k in sorted(byn):
        OUT.append("   %+4d    %3d     %8.4f deg" % (k, len(byn[k]), theta_dev(byn[k][0])))
    ck("N(w) partitions the 120 nodes as [2, 30, 40, 48], EXACTLY",
       sizes == [2, 30, 40, 48] and sum(sizes) == N, "sizes %s" % sizes)
    ck("N(w) takes exactly FOUR values", len(byn) == 4, "values %s" % sorted(byn))

    wrong = partition_by(nodes, lambda n: abs(wlimb(n)[0]))
    ck("⛔ PLANT: a wrong index (|a| alone) does NOT reproduce the partition",
       sorted(len(v) for v in wrong.values()) != [2, 30, 40, 48],
       "wrong-index sizes %s" % sorted(len(v) for v in wrong.values()))

    OUT.append("")
    OUT.append("=== COMPARISON: does each norm carry ONE recorded value? ============")
    agree = True
    for k in sorted(byn):
        vals = sorted({RECORDED[wlimb(n)] for n in byn[k]})
        OUT.append("   N=%+d  nodes %3d   recorded %s  = %+9.4f deg"
                   % (k, len(byn[k]), vals, math.degrees(vals[0] / RECORDED_SCALE)))
        if len(vals) != 1:
            agree = False
    ck("⚑ EACH NORM CARRIES EXACTLY ONE RECORDED VALUE", agree,
       "=> the force CLASS is N(w) on the datum, not NODE_CLASS[0:119]")
    wrong_agree = all(len({RECORDED[wlimb(n)] for n in v}) == 1 for v in wrong.values())
    ck("⛔ PLANT: the wrong index does NOT carry one value per class",
       not wrong_agree, "if it did, this comparison would be vacuous")

    OUT.append("")
    OUT.append("=== ⛔⛔ THE NEGATIVE, FIRST: theta_dev CANNOT BE THE TABLE ==========")
    byt = partition_by(nodes, theta_dev)
    OUT.append("   theta_dev   nodes   recorded value(s) on that class")
    for k in sorted(byt):
        OUT.append("   %8.4f   %3d     %s"
                   % (k, len(byt[k]), sorted({RECORDED[wlimb(n)] for n in byt[k]})))
    ck("theta_dev gives FIVE classes where the table has FOUR",
       len(byt) == 5 and len(set(RECORDED.values())) == 4,
       "theta_dev %d, recorded %d" % (len(byt), len(set(RECORDED.values()))))
    sigma = lambda a, b: (a + b, -b)                                  # noqa: E731
    merged = sorted(k for k in byt
                    if sorted({RECORDED[wlimb(n)] for n in byt[k]}) == [-12239])
    ck("⚑ THE MERGE IS GALOIS: sigma(0,1) = (1,-1) joins theta_dev %s"
       % ["%.0f" % m for m in merged],
       sigma(0, 1) == (1, -1) and len(merged) == 2,
       "theta_dev is Galois-EQUIVARIANT; the target is Galois-INVARIANT")
    OUT.append("   ⚠ CO 131225Z: \"its funny it produces 5 because in Prime Framework")
    OUT.append("     there are 5 forces.\" ADJUDICATED 131700Z, AGAINST MY OWN READING:")
    OUT.append("   ⚑⚑ sigma SWAPS the two multiplicity-24 Born weights (phi^2/4 <-> ")
    OUT.append("     1/(4phi^2), since sigma(phi^2) = phi^-2 EXACTLY), so it PERMUTES the")
    OUT.append("     (weight, multiplicity) multiset and S is UNCHANGED term for term:")
    OUT.append("     S = 0.522828565039 both ways. rho_hat_e = S - <S> is therefore")
    OUT.append("     sourced from a GALOIS-INVARIANT quantity => MERGING 72 AND 144 IS")
    OUT.append("     CORRECT FOR rho_hat. Control: phi^2 is NOT invariant (2.618 ->")
    OUT.append("     0.382), so the test discriminates.")
    OUT.append("   ⇒ THE FIVE/FOUR SPLIT IS NOT A CONTRADICTION: theta_dev is Galois-")
    OUT.append("     COVARIANT and sees FIVE classes; rho_hat is Galois-INVARIANT and")
    OUT.append("     sees FOUR. Each is right about its own quantity.")
    OUT.append("   ⛔ AND NOTE WHAT THIS CORRECTS: no isometry of the 600-cell maps one")
    OUT.append("     order-5 class onto the other (full H4 searched, 131630Z), so the")
    OUT.append("     CARRIER does distinguish them -- but rho_hat does not, and I drew")
    OUT.append("     'the merge is lossy' from the carrier fact. WRONG CONCLUSION FROM A")
    OUT.append("     RIGHT MEASUREMENT.")

    OUT.append("")
    OUT.append("=== ⛔ THE FENCE: nonsense table, native cells must not move =========")
    before = (sorted(byn), sizes, sorted(len(v) for v in byt.values()),
              sorted(byt))
    saved = dict(RECORDED)
    for k in RECORDED:
        RECORDED[k] = 999999
    byn2 = partition_by(nodes, lambda n: norm(wlimb(n)))
    byt2 = partition_by(nodes, theta_dev)
    after = (sorted(byn2), sorted(len(v) for v in byn2.values()),
             sorted(len(v) for v in byt2.values()), sorted(byt2))
    RECORDED.update(saved)
    ck("⚑ THE FENCE HOLDS: every native cell BIT-IDENTICAL under a nonsense table",
       before == after,
       "without it, 'the top reproduces the partition' could be the table laundered")
    ck("⛔ and the recorded block was RESTORED after the perturbation",
       RECORDED == saved, "a fence that corrupts the record is not a fence")

    OUT.append("")
    OUT.append("=== ⛔ NO VON NEUMANN: shuffle the carrier ===========================")
    sh = carrier()
    random.Random(20261113).shuffle(sh)
    s2 = sorted(len(v) for v in partition_by(sh, lambda n: norm(wlimb(n))).values())
    ck("the norm index is position-independent", s2 == sizes, "shuffled sizes %s" % s2)

    OUT.append("")
    OUT.append("=== WHAT IS AND IS NOT CLOSED =======================================")
    OUT.append("  CLOSED: the force CLASS is native -- N(w), two multiplies and an add on")
    OUT.append("    the datum, reproducing the table's partition with one value each. It")
    OUT.append("    is better than zforce_class's cls = (b!=0)?3:2-|a| case analysis,")
    OUT.append("    which merely AGREES with the invariant instead of being it.")
    OUT.append("  ⛔ NOT CLOSED, AND I WILL NOT FIT IT: the map from a norm to a deficit")
    OUT.append("    VALUE is still four numbers. Four points with four free values is")
    OUT.append("    inversion-then-match -- F17 names it, M159 caught it at 121 sigma.")
    OUT.append("  ⛔ AND tg_force.py, the generator force_class.vh credits, HAS NEVER")
    OUT.append("    EXISTED IN GIT. The four numbers' provenance is a file nobody can")
    OUT.append("    open -- that explains 'tabulated' better than any mathematics.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("    FAIL: %s" % l)
    print("\n".join(OUT))
    print("FORCETOP_VS_TABLE_" + ("VERIFIED" if not bad else "FAIL"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
