#!/usr/bin/env python3
"""weyl.py -- R20 AND R18 ARE THE SAME STATEMENT: the clock D is the image of an order-3
carrier element in the colour triplet.

⛔ WHAT THIS DOES **NOT** DO. host/su3_native.py already has, at 25/25: exact Z[omega]
   arithmetic, the monomial basis, the Lie closure, DP = omega.PD, the structure-constant
   norm census {0:33, 3:48} with every constant an associate of the ramified prime (1-omega),
   and the mutually-unbiased overlaps. NONE OF THAT IS REBUILT HERE -- rebuilding it would be
   the thirteenth re-derivation of this watch. What was never built is THE LINK between that
   standalone C^3 and the carrier.

=== THE TWO CORPUS STATEMENTS THAT WERE NEVER JOINED ===
R20       : "the unique order-3 class carries both colour and metric gravity"
R18/R19   : "clock D (COLOUR) and shift P (FLAVOUR) ... DP = omega.PD ... su(3)_c is native"
R25       : "colour triplet = (3,3')"
Each was verified separately (pf/colour.py, host/su3_native.py). Nothing said whether the C^3
carrying D IS the colour triplet, or merely a C^3 of the same size.

=== THE ANSWER IS ONE CHARACTER VALUE, AND IT IS FORCED ===
D = diag(1, omega, omega^2) has order 3 and TRACE 1 + omega + omega^2 = 0.
In a 3-dimensional representation an order-3 element has eigenvalues that are CUBE ROOTS OF
UNITY, and the ONLY multiset of three cube roots summing to zero is {1, omega, omega^2} --
verified below BY EXHAUSTION over all 10 multisets, not asserted.
⇒ So a dim-3 irrep sends an order-3 element to a matrix conjugate to D **IFF** its character
  on the order-3 class is EXACTLY 0.
MEASURED from the carrier's own character table: BOTH dim-3 characters are exactly 0 there.
⇒⇒ THE CLOCK D IS THE IMAGE OF AN ORDER-3 CARRIER ELEMENT IN THE COLOUR TRIPLET. R20 and R18
  are not two facts about colour; they are one fact seen from two sides.
⚑ AND THE CONTROL DISCRIMINATES: only {3, 3', 6} vanish on the order-3 class. If every
  character vanished there the test would carry no information.

=== D IS INNER, P IS OUTER -- BOTH FROM ORDER-3 ELEMENTS, ACTING DIFFERENTLY ===
R10 : "Left-multiplication by an order-3 element acts as 40 disjoint 3-cycles (no fixed
       points) ... FLAVOUR == this OUTER Z/3; it commutes with COLOUR (INNER Z/3)."
So the SAME order-3 elements supply both, through two different actions:
    COLOUR  = CONJUGATION  (inner)  -> lands in the vector sector, reaches (3,3')
    FLAVOUR = LEFT-MULTIPLICATION (outer) -> 40 disjoint 3-cycles on the 120
pf/sectors.py established why conjugation can never leave the vector sector: -1 is central, so
it factors through 2I/{+-1}. That is why colour is the inner one and could not have been the
outer one.

⚠ DECLARED: exact in Q(phi) and Z[omega]; no float. ⛔ No mass, no charge, no datapath.
  No RTL. NO SILICON. Orbit work stood down on the CO's order 111108Z.
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.colour import character_table                                 # noqa: E402
from pf.exact import Zw                                               # noqa: E402
from pf.field import Carrier9                                         # noqa: E402
from pf.gate import Registry                                          # noqa: E402

__all__ = ["cube_roots", "trace_zero_multisets"]


def cube_roots():
    """1, omega, omega^2 in exact Z[omega]. omega^2 = -1 - omega."""
    one = Zw(1, 0)
    w = Zw(0, 1)
    return [one, w, w * w]


def trace_zero_multisets():
    """every multiset of THREE cube roots of unity, and which sum to zero. Exhaustive."""
    r = cube_roots()
    out = []
    for combo in itertools.combinations_with_replacement(range(3), 3):
        s = Zw(0, 0)
        for i in combo:
            s = s + r[i]
        out.append((combo, s, s.a == 0 and s.b == 0))
    return out


def main():
    R = Registry("PF_WEYL")
    C = Carrier9()
    dims, chis = character_table(C)

    # ---- omega's own identities, so the arithmetic is not taken on faith ----
    one, w, w2 = cube_roots()
    R.check("omega^3 = 1 and 1 + omega + omega^2 = 0 in exact Z[omega]",
            (w * w * w) == one and (one + w + w2) == Zw(0, 0),
            fault=((one + w) == Zw(0, 0)), fault_must_be=False,
            detail="omega^2 = -1-omega ; and 1 + omega alone is NOT zero (the control)")

    # ---- the forcing, BY EXHAUSTION ----------------------------------------
    ms = trace_zero_multisets()
    zero = [c for c, s, z in ms if z]
    R.note("multisets of three cube roots", "%d total" % len(ms))
    R.note("those summing to ZERO", [tuple(sorted(c)) for c in zero])
    R.check("⚑ TRACE 0 FORCES THE SPECTRUM: of all %d multisets of three cube roots, "
            "EXACTLY ONE sums to zero, and it is {1, omega, omega^2} = D's spectrum"
            % len(ms),
            len(zero) == 1 and tuple(sorted(zero[0])) == (0, 1, 2),
            fault=(len(zero) == 0), fault_must_be=False,
            detail="exhaustive over combinations_with_replacement, not asserted -- so "
                   "'character 0 on an order-3 class' and 'conjugate to D' are the "
                   "SAME condition for a 3-dimensional rep")

    # ---- the measurement ---------------------------------------------------
    o3 = [ci for ci, orb in enumerate(C.classes) if next(iter(orb)).order() == 3]
    R.check("there is EXACTLY ONE order-3 class, so R20's 'the unique order-3 class' is "
            "well posed", len(o3) == 1,
            fault=len(o3) == 0, fault_must_be=False,
            detail="size %d" % len(C.classes[o3[0]]))
    i3 = o3[0]

    three = [(d, ch) for d, ch in zip(dims, chis) if d == 3]
    R.note("chi on the order-3 class, per irrep",
           [(d, str(ch[i3])) for d, ch in zip(dims, chis)])
    vanish = [d for d, ch in zip(dims, chis) if ch[i3].is_zero()]
    R.check("⚑⚑ BOTH COLOUR TRIPLETS HAVE chi = 0 ON THE ORDER-3 CLASS ⇒ THE CLOCK D IS "
            "THE IMAGE OF AN ORDER-3 CARRIER ELEMENT IN THE COLOUR TRIPLET",
            len(three) == 2 and all(ch[i3].is_zero() for _, ch in three),
            fault=(sorted(vanish) == sorted(dims)), fault_must_be=False,
            detail="only %s vanish there, NOT all nine (the control) -- so the test "
                   "carries information. ⇒ R20 and R18 are ONE statement seen from two "
                   "sides." % sorted(vanish))

    # ---- inner vs outer ----------------------------------------------------
    NS = C.nodes
    g3 = next(n for n in C.classes[i3])
    seen, lens = set(), []
    for n in NS:
        if n in seen:
            continue
        c, m = [n], g3 * n
        while m != n:
            c.append(m)
            m = g3 * m
        seen |= set(c)
        lens.append(len(c))
    R.check("R10's OUTER Z/3: LEFT-multiplication by an order-3 element gives 40 "
            "disjoint 3-cycles, no fixed points -- that is FLAVOUR",
            sorted(set(lens)) == [3] and len(lens) == 40,
            fault=any(g3 * n == n for n in NS), fault_must_be=False,
            detail="%d cycles of %s ; no element is fixed (the control)"
                   % (len(lens), sorted(set(lens))))

    inner = {g * g3 * g.conj() for g in NS}
    R.check("⚑ COLOUR IS THE INNER ONE AND COULD NOT HAVE BEEN THE OUTER: conjugation "
            "keeps the order-3 element inside its own class",
            inner == set(C.classes[i3]),
            fault=(inner == {g3}), fault_must_be=False,
            detail="the conjugates of g3 are exactly its class (%d elements), and the "
                   "class is NOT a single point (the control). pf/sectors.py showed why "
                   "conjugation cannot leave the vector sector: -1 is central."
                   % len(inner))

    R.note("⇒ THE SAME ORDER-3 ELEMENTS, TWO ACTIONS",
           "CONJUGATION (inner) -> colour, lands in (3,3'). LEFT-MULTIPLICATION (outer) "
           "-> flavour, 40 disjoint 3-cycles. The clock and the shift come from one "
           "class acting two ways.")
    R.note("⛔ NOT REBUILT HERE", "host/su3_native.py owns DP = omega.PD, the Lie "
                                 "closure, the {0:33, 3:48} census and the MUB overlaps "
                                 "at 25/25. This file adds only the LINK.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
