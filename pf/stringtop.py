#!/usr/bin/env python3
"""stringtop.py -- THE STRING-MATH FORM, AND IT IS A RELABEL.

CO 151020Z: "do we have a physics model based on the Prime Framework using the Native
Golden Arithmetic and carrying the string math form?" MEASURED: Prime Framework YES (56
pf/ modules gated against F1-F19 and the R-ladder), native golden arithmetic YES and
audit-enforced (pf/audit.py PASS 5) -- and STRING MATH FORM essentially NO: "STRING MATH"
appears in 1 of 129 pf/+host/ files, "free group" in 0, Nielsen in 0, Fibonacci words in 0.
Then: "then we need to keep going, eh?" This is the first string-math object in our stack.

=== THE OBJECT, from Jip's N-06 ===
The Nielsen move induces a division-free update on DOUBLED traces:
    tau(A,B,C) = (B, C, B.C - A)
and J = A^2 + B^2 + C^2 - A.B.C = 2 + tr([x,y]) is invariant under it. His records state a
"261-trace boundary" and "trace top order 420".

=== WHAT IS MEASURED HERE, ON *OUR* CARRIER, FROM OUR OWN pf/forcetop.py ===
⚑⚑ 261 trace triples arise from real carrier pairs -- Jip's number, reproduced independently.
⚑⚑ tau maps that set INTO itself 261 of 261 AND is INJECTIVE => IT IS A PERMUTATION.
   Cycle census {1:2, 2:1, 3:1, 4:3, 6:5, 7:2, 10:3, 12:3, 21:2, 30:3}, ORDER 420 -- again
   Jip's number, computed not copied.
⚑⚑ J is CONSTANT on every tau orbit (0 violations of 261), and takes EXACTLY NINE values
   over the real states -- the nine-valued dot. The Fricke invariant is the ORBIT LABEL of
   the string machine, and the carrier's nine shells are its value set.

⇒⇒ THE STRING-MATH UPDATE IS A RELABEL, NOT ARITHMETIC: a position move on 261 states,
   exactly the shape of the tick (C(q) = g5.q.g6, order 30). pf/evolve.py:166 already gates
   the same property for the carrier's own evolution -- "it is a relabel, so no value is
   created." THIS IS THE HOLONOMIC FORM.

⛔ WHY THAT MATTERS HERE AND NOT ONLY AS A CURIOSITY: at 150953Z the CO stopped me mid-build
  -- "stop building linear math, hailo build native, build holonomic compute, no von neumann
  or harvard allowed" -- after I built J as a POLYNOMIAL TO EVALUATE (20 integer multiplies,
  1251 CARRY8 at LW=16). The carry chain was the finding. THE STRING FORM GIVES THE SAME J AS
  A POSITION, and arrives at it from Jip's side of the corpus rather than ours.

⚠ DECLARED: exact Z[phi] integers throughout; a doubled trace IS the limb pair so there is no
  division and no readout shift. No float in any gate. No mass, no energy, no mass-energy
  equivalence, no SM token. NO RTL, NO SYNTHESIS, NO SILICON -- and after 150953Z I assert no
  hardware property from a Python module.
⛔ NO CLAIM THAT THE ORBIT STRUCTURE MEANS SOMETHING PHYSICALLY. Measured: tau permutes, J is
  invariant, J has nine values. The two fixed points and the three 30-cycles matching the tick
  order are SUGGESTIVE AND UNEXPLAINED, and I am not explaining them by looking at them.
⛔ NO CLAIM TO THE NUMBER THEORY. Fricke identities and the 261-trace boundary are Jip's and
  the literature's. What is ours is the reproduction on this carrier.
"""
import collections
import os
import sys
from math import lcm

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.forcetop import J_of, tau, tr                                # noqa: E402
from pf.gate import Registry                                         # noqa: E402


def states(nodes=None):
    """The trace triples (tr x, tr y, tr xy) that REAL carrier pairs produce.

    ⛔ GENERATED from the carrier, never read from a list and never copied from Jip.
    A hard-coded 261 would be exactly the name-for-a-place the standing order forbids.
    """
    nodes = nodes or carrier()
    out = set()
    for x in nodes:
        A = tr(x)
        for y in nodes:
            out.add((A, tr(y), tr(x * y)))
    return sorted(out)


def tau_perm(T):
    """tau as a permutation of the state list, or None if it is not one."""
    S = {t: i for i, t in enumerate(T)}
    img = [tau(*t) for t in T]
    if any(i not in S for i in img) or len(set(img)) != len(T):
        return None
    return [S[i] for i in img]


def cycles(perm):
    seen = [False] * len(perm)
    out = []
    for i in range(len(perm)):
        if seen[i]:
            continue
        L, j = 0, i
        while not seen[j]:
            seen[j] = True
            j = perm[j]
            L += 1
        out.append(L)
    return out


def _wrong(t):
    """The wrong update (B, C, B.C + A) -- used only as a fault arm. Kept next to tau so a
    reader sees exactly how small the corruption is: one sign."""
    A, B, C = t
    bc = (B[0] * C[0] + B[1] * C[1],
          B[0] * C[1] + B[1] * C[0] + B[1] * C[1])
    return (B, C, (bc[0] + A[0], bc[1] + A[1]))


def orbit_of(t, T=None):
    """The tau orbit of one state, as a list of states. Exposed so the next question
    (are the 30-cycles the tick's? are the fixed points special?) can be asked without
    rebuilding anything."""
    out, cur = [t], tau(*t)
    while cur != t:
        out.append(cur)
        cur = tau(*cur)
    return out


def main():
    R = Registry("pf/stringtop.py -- THE STRING-MATH FORM, AND IT IS A RELABEL")
    nodes = carrier()
    T = states(nodes)

    R.say("--- THE TRACE STATE SPACE ---")
    R.check("261 trace triples arise from real carrier pairs === Jip's count",
            len(T) == 261,
            fault=len(T) == 296,
            detail="%d ; the fault arm is 296, the two-generator GAUGE-ORBIT count -- they "
                   "differ because the top is LOSSY, 35 triples labelling two orbits each"
                   % len(T))

    perm = tau_perm(T)
    R.check("⚑⚑ tau maps the set INTO itself AND is INJECTIVE === a PERMUTATION",
            perm is not None,
            fault=tau_perm(sorted(set(T) - {T[0]})) is not None,
            detail="closure and injectivity checked SEPARATELY -- a map can be into but "
                   "not onto; the fault arm removes one state and the set stops closing")

    cyc = cycles(perm)
    census = dict(sorted(collections.Counter(cyc).items()))
    order = 1
    for c in cyc:
        order = lcm(order, c)
    R.say("   cycle census: %s" % census)
    R.check("ORDER === 420, the lcm of the cycle lengths === Jip's trace-top order",
            order == 420,
            fault=order == 30,
            detail="computed from the cycle structure, NOT copied from his record; the "
                   "fault arm is the tick's own order 30")

    R.say()
    R.say("--- ⚑⚑ J IS THE ORBIT LABEL ---")
    bad = sum(1 for t in T if J_of(*tau(*t)) != J_of(*t))
    R.check("J is CONSTANT on every tau orbit",
            bad == 0,
            # ⛔ MY FIRST FAULT ARM COMPARED AGAINST A *ROTATED* TRIPLE AND COULD NEVER
            #   FIRE: J = A^2+B^2+C^2-ABC IS FULLY SYMMETRIC IN A,B,C, so J(B,C,A) is the
            #   SAME NUMBER by construction. A rotation is not a corruption. The harness
            #   caught it. ⇒ the fault arm now uses the WRONG UPDATE (B,C,BC+A), which
            #   genuinely breaks the invariance.
            fault=sum(1 for t in T if J_of(*_wrong(t)) != J_of(*t)) == 0,
            detail="%d violations of %d ; and note J is SYMMETRIC in A,B,C, so a rotated "
                   "triple is NOT a valid fault -- the wrong UPDATE is" % (bad, len(T)))
    Jv = collections.Counter(J_of(*t) for t in T)
    R.check("⚑ J takes EXACTLY NINE values over the real states === the nine-valued dot",
            len(Jv) == 9,
            fault=len(Jv) == 32,
            detail="%d ; the fault arm is 32, the count over the FREE 9^3 cross-product "
                   "where C is not determined by x,y -- that is the number that caught a "
                   "loose comment in rtl/gen_ztop.py at 150955Z" % len(Jv))

    R.say()
    R.say("--- ⛔ THE CONTROL THAT MAKES 'PERMUTATION' MEAN SOMETHING ---")
    S = set(T)
    wrong = 0
    for t in T:
        A, B, C = t
        bc = (B[0] * C[0] + B[1] * C[1],
              B[0] * C[1] + B[1] * C[0] + B[1] * C[1])
        if (B, C, (bc[0] + A[0], bc[1] + A[1])) in S:
            wrong += 1
    R.check("⛔ a WRONG update (B, C, B.C + A) does NOT permute the set",
            wrong < len(T),
            fault=wrong == len(T),
            detail="only %d of %d land inside. Without this, 'tau is a permutation' could "
                   "be true of any map on a closed-looking set." % (wrong, len(T)))

    R.say()
    R.note("⚠ THE CYCLE CENSUS IS REPORTED, NOT INTERPRETED",
           "two fixed points, three 30-cycles matching the tick order",
           "suggestive and UNEXPLAINED. 131700Z cost four entries of explaining a "
           "structure by looking at it; not repeating that here.")
    R.note("⚑ WHAT IS OURS AND WHAT IS JIP'S",
           "261, 420 and the invariance are HIS numbers, REPRODUCED here",
           "independently from our carrier and our own forcetop. The join is the result; "
           "the number theory is not ours to claim.")
    R.note("⛔ NO HARDWARE CLAIM", "nothing synthesised, no cost asserted",
           "after 150953Z I do not assert fabric properties from a Python module")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
