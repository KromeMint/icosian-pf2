#!/usr/bin/env python3
"""chebyshev.py -- F7's prime 11 and sqrt3, plus F10's kappa/Lambda = pi/6.

F7: sqrt6 = sqrt2.sqrt3 ;  11 = |T5(sqrt(2/3))|.27 = |64 - 120 + 45| ;  cos(eps/2) = 11.sqrt6/27
    "sqrt2 = A (R24), sqrt3 = 2.|Im| of an order-3 element (R20) => sqrt6 unconditional (R16).
     sqrt(2/3) = sqrt6/3, and T5(sqrt(2/3)) = -11.sqrt6/27 gives the integer 11
     unconditionally (R17)."
    "The prime 11 is a CHEBYSHEV RESULTANT of native Z5 data on the 3-fold angle, NOT A
     FOREIGN OBJECT; it appears (with eps) in the fermion phase."
F10: kappa = 1/4.(2pi/3)^2 = (pi/3)^2,  kappa/Lambda = pi/6

⚑ F10 IS kappa, WHICH pf/coupling.py AND pf/gravity.py ALREADY COVER -- I had done the rung
  without knowing its label. The ONE thing F10 adds that I did not have is kappa/Lambda = pi/6,
  and it is gated below. F7 I had never touched at all.

=== sqrt3 IS ON THE CARRIER, IN LIMBS ===
All 20 order-3 elements have Re limb (-1, 0) over 2, so Re = -1/2 EXACTLY, and
|Im|^2 limb (3, 0) over 4, so |Im|^2 = 3/4 EXACTLY.
    ⇒ 2.|Im| = sqrt3, EXACTLY, as R20 states.
⚠ AND Re IS -1/2, NOT +1/2 -- that is F6's double-cover redundancy showing up here:
  cos(theta/2) = -1/2 gives theta = 240 deg, and R(240,n) = R(120,-n) is the SAME rotation.
  F6 warns that a literal 240 gives a 4x wrong kappa. The LIMB is unambiguous; the ANGLE LABEL
  is the thing that needs care, and this is where it bites.

=== THE PRIME 11 IS AN INTEGER FACT ===
T5(x) = 16x^5 - 20x^3 + 5x = x.(16x^4 - 20x^2 + 5). At x^2 = 2/3 the bracket is
    16.(2/3)^2 - 20.(2/3) + 5 = 64/9 - 40/3 + 5 = (64 - 120 + 45)/9 = -11/9
⇒ |64 - 120 + 45| = 11, EXACT IN INTEGERS, with no transcendental anywhere. Then
  T5(sqrt(2/3)) = sqrt(2/3).(-11/9) = -11.sqrt6/27, and cos(eps/2) = 11.sqrt6/27 with
  eps = 2pi - 5.arccos(1/3) = 7.356103172 deg.

=== ⚠ A GRADING DISTINCTION THE CORPUS ITSELF MAKES, AND I MUST CARRY ===
F9 is explicit that A = sqrt2 is NOT derived: "A=sqrt2 is ASSERTED via one explicit grant
(referee Item 3) ... The map (two within-vectors -> one amplitude via |e_A+e_B|) is a MODELLING
IDENTIFICATION, NOT A DERIVATION."
⇒ So sqrt3 IS derived from the carrier (2.|Im| of an order-3 element, checked here in limbs),
  but sqrt2 IS NOT. THEREFORE sqrt6 = sqrt2.sqrt3 INHERITS THE WEAKER STATUS OF sqrt2, and
  F7's "unconditional" applies to the CHEBYSHEV step (R17), not to sqrt2's identification.
  The 11 itself is unconditional -- it is an integer identity that needs no amplitude at all.

⚠ DECLARED: the limb checks are exact in Z[phi]; pi, eps and the Chebyshev value are floats.
  ⛔ No mass, no charge, no datapath. "Fermion phase" is F7's phrase for where 11 appears; no
  fermion is named or used here. No RTL. NO SILICON.
"""
import contextlib
import io
import math
import os
import sys
from collections import Counter
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "plate"))
with contextlib.redirect_stdout(io.StringIO()):
    import zphi                                                      # noqa: E402

from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2
EPS = 2 * math.pi - 5 * math.acos(1 / 3)
LAMBDA = 2 * math.pi / 3
KAPPA = (math.pi / 3) ** 2

__all__ = ["T5_bracket", "eleven", "order3_im2"]


def T5_bracket(x2):
    """the bracket of T5(x) = x.(16x^4 - 20x^2 + 5), as an exact rational in x^2."""
    return 16 * x2 * x2 - 20 * x2 + 5


def eleven():
    """|64 - 120 + 45| from the bracket at x^2 = 2/3, numerator over 9."""
    b = T5_bracket(F(2, 3))
    return abs(b.numerator), b.denominator


def order3_im2(NS):
    """(Re limb census, |Im|^2 limb census) over the order-3 elements."""
    re, im = Counter(), Counter()
    for n in NS:
        if n.order() != 3:
            continue
        re[n.q[0]] += 1
        im[zphi.qnorm2(((0, 0),) + tuple(n.q[1:]))] += 1
    return re, im


def main():
    R = Registry("PF_CHEBYSHEV")
    NS = carrier()

    # ---- sqrt3 from the carrier -------------------------------------------
    re, im = order3_im2(NS)
    R.note("order-3 Re limb census (over 2)", dict(re))
    R.note("order-3 |Im|^2 limb census (over 4)", dict(im))
    R.check("all 20 order-3 elements have Re = -1/2 EXACTLY in limbs",
            dict(re) == {(-1, 0): 20},
            fault=(dict(re) == {(1, 0): 20}), fault_must_be=False,
            detail="limb (-1,0) over 2 ; a (+1,0) reading would be the OTHER sign of the "
                   "double cover (the control)")

    i2 = next(iter(im))
    v = (i2[0] + i2[1] * PHI) / 4
    R.check("⚑ |Im|^2 = 3/4 EXACTLY ⇒ 2.|Im| = sqrt3, as R20 states",
            dict(im) == {(3, 0): 20}
            and abs(2 * math.sqrt(v) - math.sqrt(3)) < 1e-15,
            fault=abs(2 * math.sqrt(v) - math.sqrt(2)) < 1e-12, fault_must_be=False,
            detail="2|Im| = %.9f = sqrt3 ; it is NOT sqrt2 (the control). THE LIMB IS "
                   "(3,0) OVER 4 -- exact, no float in the claim."
                   % (2 * math.sqrt(v)))

    R.check("⚠ and Re = -1/2 means theta = 240 deg, which is F6's double-cover "
            "redundancy: R(240,n) = R(120,-n) is the SAME rotation",
            abs(2 * math.degrees(math.acos(-0.5)) - 240.0) < 1e-9,
            fault=abs(2 * math.degrees(math.acos(0.5)) - 240.0) < 1e-9,
            fault_must_be=False,
            detail="THE LIMB IS UNAMBIGUOUS; THE ANGLE LABEL IS WHAT NEEDS CARE. F6 "
                   "warns a literal 240 gives a 4x wrong kappa, and this is the rung "
                   "where that sign appears.")

    # ---- the prime 11, exact in integers -----------------------------------
    num, den = eleven()
    R.check("⚑⚑ THE PRIME 11 IS AN INTEGER FACT: |64 - 120 + 45| = 11 from T5's bracket "
            "at x^2 = 2/3", num == 11 and den == 9,
            fault=(num == 9), fault_must_be=False,
            detail="16.(2/3)^2 - 20.(2/3) + 5 = -11/9, EXACT IN RATIONALS -- no "
                   "transcendental anywhere, and no amplitude needed")

    x = math.sqrt(2 / 3)
    t5 = 16 * x ** 5 - 20 * x ** 3 + 5 * x
    R.check("T5(sqrt(2/3)) = -11.sqrt6/27",
            abs(t5 + 11 * math.sqrt(6) / 27) < 1e-12,
            fault=abs(t5 - 11 * math.sqrt(6) / 27) < 1e-12, fault_must_be=False,
            detail="%.12f ; the SIGN matters and the positive form does not match "
                   "(the control)" % t5)

    R.check("⚑ cos(eps/2) = 11.sqrt6/27 with eps = 2pi - 5.arccos(1/3) = 7.356103 deg",
            abs(math.cos(EPS / 2) - 11 * math.sqrt(6) / 27) < 1e-12,
            fault=abs(math.cos(EPS) - 11 * math.sqrt(6) / 27) < 1e-12,
            fault_must_be=False,
            detail="cos(eps/2) = %.12f ; cos(eps) itself does NOT match (the control), "
                   "so the HALF-angle is load-bearing" % math.cos(EPS / 2))

    # ---- F10's extra identity ---------------------------------------------
    R.check("⚑ F10's kappa/Lambda = pi/6 -- the one identity in F10 I did not already "
            "have", abs(KAPPA / LAMBDA - math.pi / 6) < 1e-15,
            fault=abs(KAPPA / LAMBDA - math.pi / 3) < 1e-15, fault_must_be=False,
            detail="%.12f = pi/6 ; it is NOT pi/3 (the control). kappa = 1/4 Lambda^2 "
                   "so kappa/Lambda = Lambda/4 = pi/6 -- consistent with gravity.py's "
                   "finding that kappa is determined by Lambda."
                   % (KAPPA / LAMBDA))

    # ---- the grading distinction the corpus itself makes -------------------
    R.note("⚠ GRADING, from F9's own text",
           "sqrt3 IS derived here from the carrier (2|Im| of an order-3 element). "
           "sqrt2 IS NOT: F9 says A=sqrt2 is 'ASSERTED via one explicit grant ... a "
           "MODELLING IDENTIFICATION, NOT A DERIVATION'. So sqrt6 = sqrt2.sqrt3 "
           "INHERITS THE WEAKER STATUS OF sqrt2.")
    R.note("⚑ BUT THE 11 IS UNCONDITIONAL", "it is an integer identity from Chebyshev "
                                            "coefficients at x^2 = 2/3 and needs no "
                                            "amplitude at all -- F7's 'not a foreign "
                                            "object' stands on its own.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
