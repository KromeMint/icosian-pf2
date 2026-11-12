#!/usr/bin/env python3
"""overtone.py -- COLOUR'S PERIOD-THREE SILENCE, and the native reason for it: the colour
class is the PHI-FREE currency, so its whole spin tower is INTEGER-VALUED.

CO 112300Z: "we should be doing charge, and magnetism, and forces."

=== THE CORPUS'S CLAIM (section 5, THEOREM exact Chebyshev) ===
    "The spin-tower characters at the colour class (2cos(theta) = -1) cycle {1, -1, 0}
     forever: A ZERO AT EVERY THIRD OVERTONE -- the generation-blind modes. Cross-lock: the
     generation spacing 2pi/3 IS the colour torsion development of F6; the cross-generation
     coupling interval and one colour quantum are the same object. Echo across the corpus:
     the leptons' lightest voice lives one comma from a silence in the fundamental; COLOUR
     CARRIES ITS SILENCES IN THE OVERTONES."

=== THE COLOUR CLASS, IDENTIFIED FROM LIMBS AND NOT FROM AN ANGLE ===
MEASURED: the elements with 4<e,n> = (-2, 0) are exactly the TWENTY order-3 elements. The
limb pair is (-2, 0), so 2.Re = -1 EXACTLY and THE b-LIMB IS ZERO.
⇒ THE COLOUR CLASS IS THE PHI-FREE CURRENCY. pf/currency.py established that +-1/2 is the
  Z/3 (triality) currency and that it is the only one with b = 0; "2cos(theta) = -1" is that
  same currency doubled. The colour class is not a chosen angle -- it is the rational one.

=== ⚑⚑⚑ THE TOWER, AND WHY IT IS INTEGRAL ===
The spin-n/2 character is U_n(t/2), U Chebyshev of the second kind, t the trace. At t = -1 the
recurrence is U_{n+1} = -U_n - U_{n-1} -- COEFFICIENTS -1 AND -1, SO EVERY TERM IS AN INTEGER
AND NO PHI CAN ENTER. MEASURED over n = 0..15:
    1, -1, 0, 1, -1, 0, 1, -1, 0, 1, -1, 0, 1, -1, 0, 1
    period EXACTLY 3 ; zeros at n = 2, 5, 8, 11, 14 -- every third overtone
⇒ "A ZERO AT EVERY THIRD OVERTONE" CONFIRMED, and the native reason is the integrality: the
  tower closes in three steps because its recurrence is over Z, not over Z[phi].

=== ⚠⚠ AND MY FIRST CONTROL DID NOT DISCRIMINATE -- RECORDED, NOT HIDDEN ===
I first asked whether the OTHER currencies' towers GROW while colour's cycles. THEY DO NOT
GROW. At the major currency (t = phi) the tower reads 1, phi, phi, 1, 0, -1, ... and is
bounded, with period 10. Every class of a finite group gives a bounded, eventually periodic
tower -- OF COURSE it does, because the element has finite order. SO "CYCLES vs GROWS" IS NOT
A DISCRIMINATOR AND MY FIRST CONTROL WAS VACUOUS.
⇒ THE DISCRIMINATOR IS INTEGRALITY AND PERIOD, NOT BOUNDEDNESS:
    colour (t = -1)        period 3    values in Z          PHI-FREE
    major  (t = phi)       period 10   values need phi      phi-BEARING
    minor  (t = 1/phi)     period 5    values need phi      phi-BEARING
  The tower's period is the element's ORDER, and only the colour class is rational. That is
  the control that fires, and it is the one gated below.

⛔ THE CROSS-LOCK IS *NOT* TESTED HERE. The corpus's "the generation spacing 2pi/3 IS the
  colour torsion development of F6" is a claim about a TORSION DEVELOPMENT, which lives in
  pf/torsion.py's objects, not in a character table. 2pi/3 appearing both as Lambda (the
  edge-link development, pf/coupling.py) and as the order-3 rotation angle is SUGGESTIVE and
  NOTHING MORE until the two are measured as the same object. NOT CLAIMED.
⛔ "Generation-blind" is the corpus's reading of the zeros, not a measurement. What is
  measured is that the character vanishes at n = 2 mod 3. No generation is computed.
⛔ NO MAGNETISM, NO ELECTRIC CHARGE (F14's Q = T3 + Y is mass-founded; ENGINE RULE 2).
⛔ No RTL, NO SILICON. Exact Fraction / Z[phi] arithmetic; integer recurrences.
"""
import os
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402

__all__ = ["tower", "COLOUR_TRACE"]

COLOUR_TRACE = (-2, 0)       # 4<e,n>; 2.Re = -1, b-limb ZERO -> the phi-free currency


def tower(half_trace, n=16):
    """U_0..U_{n-1} of the second kind at the given t/2, by the exact recurrence
    U_{k+1} = 2.(t/2).U_k - U_{k-1}. Works for Fraction and for Q5."""
    one = type(half_trace)(1) if not isinstance(half_trace, Q5) else Q5(1, 0)
    U = [one, half_trace + half_trace]
    for _ in range(2, n):
        U.append((half_trace + half_trace) * U[-1] - U[-2])
    return U[:n]


def period(U):
    for p in range(1, len(U)):
        if all(U[i] == U[i + p] for i in range(len(U) - p)):
            return p
    return None


def main():
    R = Registry("PF_OVERTONE")
    NS = carrier()
    e = identity(NS)

    # ---- the colour class, from limbs ---------------------------------------------------
    col = [n for n in NS if n.dot4(e) == COLOUR_TRACE]
    R.note("elements with 4<e,n> = (-2,0)",
           "%d elements, orders %s, b-limb %d"
           % (len(col), sorted({n.order() for n in col}), COLOUR_TRACE[1]))
    R.check("⚑⚑ THE COLOUR CLASS IS THE PHI-FREE CURRENCY, read off the LIMBS and not from "
            "an angle: 4<e,n> = (-2,0) picks out exactly the TWENTY order-3 elements, 2.Re = "
            "-1 exactly, and THE b-LIMB IS ZERO",
            len(col) == 20 and {n.order() for n in col} == {3}
            and COLOUR_TRACE[1] == 0,
            fault=(len(col) == 0), fault_must_be=False,
            detail="pf/currency.py established +-1/2 as the Z/3 triality currency and the "
                   "only one with b = 0; '2cos(theta) = -1' is that currency DOUBLED. The "
                   "colour class is the RATIONAL class, not a chosen angle.")

    # ---- the tower, exact in Fractions ---------------------------------------------------
    U = tower(F(-1, 2))
    p = period(U)
    zeros = [i for i, x in enumerate(U) if x == 0]
    R.note("the spin tower at the colour class, n = 0..15", [str(x) for x in U])
    R.check("⚑⚑⚑ 'A ZERO AT EVERY THIRD OVERTONE' CONFIRMED: the tower is {1, -1, 0} with "
            "period EXACTLY 3, zeros at n = %s, and EVERY VALUE IS AN INTEGER -- the "
            "recurrence at t = -1 is U_{k+1} = -U_k - U_{k-1}, so no phi can enter"
            % zeros,
            p == 3 and zeros == [2, 5, 8, 11, 14]
            and all(x.denominator == 1 for x in U)
            and [U[0], U[1], U[2]] == [1, -1, 0],
            fault=(p != 3), fault_must_be=False,
            detail="the tower closes in three steps BECAUSE its recurrence is over Z and not "
                   "over Z[phi]. EXACT COUNTS on the zero positions, not a pattern by eye.")

    # ---- the control that actually fires -------------------------------------------------
    maj = tower(Q5(0, F(1, 2)))          # t/2 = phi/2  -> t = phi,   order 10
    mnr = tower(Q5(F(-1, 2), F(1, 2)))   # t/2 = 1/(2phi) -> t = 1/phi, order 5
    pm, pn = period(maj), period(mnr)
    maj_needs_phi = any(not x.q == 0 for x in maj)
    mnr_needs_phi = any(not x.q == 0 for x in mnr)
    R.note("major tower period / needs phi", "%s / %s" % (pm, maj_needs_phi))
    R.note("minor tower period / needs phi", "%s / %s" % (pn, mnr_needs_phi))
    R.check("⚠⚠ THE DISCRIMINATOR IS INTEGRALITY AND PERIOD, NOT BOUNDEDNESS -- MY FIRST "
            "CONTROL WAS VACUOUS AND IS RECORDED AS SUCH: the other currencies' towers do "
            "NOT grow either (every class of a finite group gives a bounded periodic tower), "
            "but theirs have period %s and %s and REQUIRE PHI, while colour's has period 3 "
            "and lies in Z" % (pm, pn),
            pm == 10 and pn == 5 and maj_needs_phi and mnr_needs_phi
            and p == 3 and all(x.denominator == 1 for x in U),
            fault=(not maj_needs_phi), fault_must_be=False,
            detail="the tower's period IS the element's order (10, 5, 3), and ONLY the colour "
                   "class is rational. ⇒ I first asked 'does it grow?' -- it does not, for "
                   "ANY class, so that question could not have separated them. (Control: if "
                   "the major tower were ALSO phi-free, integrality would separate nothing.)")

    R.note("⛔ THE CROSS-LOCK IS NOT TESTED HERE",
           "the corpus's 'the generation spacing 2pi/3 IS the colour torsion development of "
           "F6' is a claim about a TORSION DEVELOPMENT, which lives in pf/torsion.py's "
           "objects, not in a character table. 2pi/3 appearing both as Lambda (the edge-link "
           "development) and as the order-3 rotation angle is SUGGESTIVE AND NOTHING MORE "
           "until the two are measured as the same object. NOT CLAIMED.")
    R.note("⛔ 'GENERATION-BLIND' IS A READING, NOT A MEASUREMENT",
           "what is measured is that the character vanishes at n = 2 mod 3. No generation is "
           "computed here.")
    R.note("⛔ NO MAGNETISM, NO ELECTRIC CHARGE, NO RTL, NO SILICON",
           "F14's Q = T3 + Y is mass-founded and ENGINE RULE 2 closes that route")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
