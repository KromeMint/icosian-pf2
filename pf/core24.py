#!/usr/bin/env python3
"""core24.py -- THE PHI-FREE PART OF THE PLATE *IS* WHAT GALOIS FIXES, AND IT IS THE 24-CELL.
Plus the trit phi-1 / phi / phi+1, whose norm signs ARE the free Z2.

CO 120600Z: "now, lets keep refining our engine" + "and connects perfectly to
phi+1 -> phi <- phi-1, and when you see the jip repo and the work on the trit sign structure,
you see more even".

=== WHY THIS FILE EXISTS: THE MEASUREMENT WAS IN MY LADDER AND NEVER IN A GATE ===
⛔ RE-DERIVATION CHECK #24 fired HALF-WAY: my ladder records "the sigma-stable set IS one of
  the 5 H24s (= 2T = 24-cell): sigma fixes 24/24 POINTWISE, b=0 in all limbs 24/24 IN vs
  0/96 OUT". But `grep -rln "24/24|sigma fixes|stable set" host/ pf/` finds NOTHING -- the
  measurement exists in PROSE and has never been a gate. That is the unrun-ladder failure in
  its mildest form: a fact I own, unprotected by any control. Gated here.

=== ⚑⚑⚑ THE LOCK: TWO INDEPENDENT ROUTES TO THE SAME 24 ELEMENTS ===
  ROUTE A (arithmetic, pf/currency.py): the orders whose currency 4<e,n> has b-limb ZERO --
    i.e. the PHI-FREE currencies -- are exactly {1, 2, 3, 4, 6}.
  ROUTE B (Galois, verified here): K = V ∩ sigma(V), the vertices Galois conjugation fixes,
    has 24 elements with order census {1:1, 2:1, 3:8, 4:6, 6:8} -- the SAME order set.
⇒ THE PHI-FREE PART OF THE PLATE IS PRECISELY WHAT sigma FIXES. Obvious in hindsight -- b=0
  means sigma([a,0]) = [a,0] -- but the two routes were measured months apart and never
  joined. And K ≅ 2T is the 24-cell, which the necklace document says is where "colour and
  hypercharge live". Four statements, one object.
⚑ |U| = |V| + |W| - |K| = 120 + 120 - 24 = 216 = 9 x 24, and [V:K] = 5.

=== ⚑⚑ THE TRIT, AND WHY ITS NORM SIGN IS THE FREE Z2 ===
    phi-1 = [-1,1] = phi^-1   N = -1
    phi   = [ 0,1] = phi^1    N = -1
    phi+1 = [ 1,1] = phi^2    N = +1
  MEASURED EXACT: (phi-1)(phi+1) = phi  (outer x outer = middle, and NO other pair does it);
    (phi-1) + (phi+1) = 2.phi  (evenly spaced); and the ZERO-SUM second difference
    (phi-1) - 2.phi + (phi+1) = 0.
⇒ "ancestor/self/child zero-sum" IS the vanishing second difference. The three states are in
  ARITHMETIC progression in value and are phi^-1, phi^1, phi^2 in the unit group.
⇒⇒ N(phi^k) = (-1)^k, SO THE SIGN OF THE NORM IS THE PARITY OF THE UNIT EXPONENT. The norm
   map N: units -> {+-1} IS a Z2, and sigma fixes K pointwise, so FROM INSIDE K THE
   CONJUGATION IS INVISIBLE -- which is why the corpus can state that handedness "is a free
   Z2 torsor trivialized only by the arbiter's choice ... no internal operation distinguishes
   the world from its mirror."
⛔ THAT IDENTIFICATION IS A PATTERN ACROSS MEASUREMENTS, NOT A DERIVATION. I am gating the
  arithmetic facts; the claim "the norm sign IS the arbiter's bit" is STATED AS OPEN.

=== ⛔ AND A CORRECTION THE CO MADE THAT THIS FILE RECORDS ===
I had reported THREE independent "even-only" restrictions. One was bogus: "odd powers of
sin(pi/5) leave the field" is NOT independent -- it is the ^4 normalisation restated, because
the carrier's observable is 4<p,q>, an INNER PRODUCT, already degree 2, and 4.sin^2(pi/5) =
2 - 2cos(2pi/5) = 3 - phi is the SQUARED CHORD. sin(pi/5) is a square root the carrier never
presents. CO: "I thought we worked out even only restrictions with ^4...." He was right.
Two survive: the amplification being a unit of norm +1, and conjugation reaching the index-2
even subgroup of Z/10.

⛔ No RTL, NO SILICON. Exact integer-pair arithmetic; no float in any claim.
"""
import os
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.exact import Q5                                             # noqa: E402
from pf.gate import Registry                                        # noqa: E402

__all__ = ["sigma_limbs", "galois_core", "TRIT", "norm"]

# the trit: phi^-1, phi^1, phi^2 as integer pairs [a,b] = a + b.phi
TRIT = [("phi-1", Q5(-1, 1)), ("phi", Q5(0, 1)), ("phi+1", Q5(1, 1))]
PHI_FREE_ORDERS = [1, 2, 3, 4, 6]     # pf/currency.py: b-limb of 4<e,n> is zero


def norm(q):
    """N(a + b.phi) = a^2 + ab - b^2. A unit has N = +-1, and N(phi^k) = (-1)^k."""
    return q.p * q.p + q.p * q.q - q.q * q.q


def sigma_limbs(n):
    """Golden Galois conjugation on a carrier vertex, limbwise: [a,b] -> [a+b,-b].

    ⚑ FREE IN HARDWARE: one add and one negate per limb. It is NOT quaternion inversion
      and NOT the antipodal map.
    """
    return tuple((a + b, -b) for (a, b) in n.q)


def galois_core(NS):
    """K = the vertices sigma fixes POINTWISE. Returns (fixed, also_in_V)."""
    QS = {n.q for n in NS}
    fixed = [n for n in NS if sigma_limbs(n) == n.q]
    inside = [n for n in NS if sigma_limbs(n) in QS]
    return fixed, inside


def main():
    R = Registry("PF_CORE24")
    NS = carrier()

    # ---- 1. the trit, exact ------------------------------------------------------------
    a, b, c = TRIT[0][1], TRIT[1][1], TRIT[2][1]
    R.note("the trit and its norms",
           ", ".join("%s = %s N=%s" % (nm, q, norm(q)) for nm, q in TRIT))
    R.check("⚑⚑ THE TRIT phi-1 / phi / phi+1 IS phi^-1, phi^1, phi^2, AND ALL THREE "
            "IDENTITIES HOLD EXACTLY: outer x outer = middle, ancestor + child = 2.self, "
            "and the ZERO-SUM second difference vanishes",
            (a * c - b).is_zero()
            and (a + c - (b + b)).is_zero()
            and (a - (b + b) + c).is_zero(),
            fault=(a * b - c).is_zero(), fault_must_be=False,
            detail="(phi-1)(phi+1) = phi, (phi-1)+(phi+1) = 2.phi, and "
                   "(phi-1) - 2phi + (phi+1) = 0. ⇒ 'ancestor/self/child zero-sum' IS the "
                   "vanishing SECOND DIFFERENCE. (Control: the OTHER pairing "
                   "(phi-1).phi = phi+1 must NOT hold -- only outer x outer gives the "
                   "middle, so the identity picks out the trit's ends.)")

    R.check("⚑ N(phi^k) = (-1)^k, SO THE NORM SIGN IS THE PARITY OF THE UNIT EXPONENT: "
            "N(phi-1) = N(phi) = -1 and N(phi+1) = +1",
            norm(a) == -1 and norm(b) == -1 and norm(c) == +1,
            fault=(norm(b) == +1), fault_must_be=False,
            detail="the norm map N: units -> {+-1} is a Z2 on the unit group, with phi^odd "
                   "landing on -1 and phi^even on +1. ⚠ THAT THE CORPUS'S FREE Z2 TORSOR IS "
                   "THIS SIGN IS A PATTERN ACROSS MEASUREMENTS, NOT A DERIVATION, and is "
                   "stated OPEN. (Control: if phi itself had norm +1 the parity reading "
                   "would be empty.)")

    # ---- 2. the Galois core -------------------------------------------------------------
    fixed, inside = galois_core(NS)
    cen = dict(sorted(Counter(n.order() for n in fixed).items()))
    R.note("K = sigma-fixed vertices", "fixed %d, sigma-image-in-V %d, order census %s"
           % (len(fixed), len(inside), cen))
    R.check("⚑⚑⚑ K = V ∩ sigma(V) IS 24 VERTICES, EVERY ONE FIXED POINTWISE, with order "
            "census {1:1, 2:1, 3:8, 4:6, 6:8} -- the binary tetrahedral group 2T, the "
            "24-cell. And |V ∪ sigma(V)| = 120 + 120 - 24 = 216 = 9 x 24, with [V:K] = 5",
            len(fixed) == 24 and len(inside) == 24
            and cen == {1: 1, 2: 1, 3: 8, 4: 6, 6: 8}
            and 240 - len(fixed) == 216 and 120 % len(fixed) == 0
            and 120 // len(fixed) == 5,
            fault=(len(fixed) == 120), fault_must_be=False,
            detail="sigma is NOT quaternion inversion and NOT the antipodal map; it is the "
                   "limbwise [a,b] -> [a+b,-b]. Every vertex whose sigma-image lies in V is "
                   "ALSO fixed pointwise (%d = %d), so there is no setwise-but-not-pointwise "
                   "part. (Control: if sigma fixed all 120 it would be the identity and the "
                   "core would be vacuous.)" % (len(inside), len(fixed)))

    # ---- 3. THE LOCK: phi-free == sigma-fixed ------------------------------------------
    orders = sorted({n.order() for n in fixed})
    R.check("⚑⚑⚑ THE LOCK -- TWO INDEPENDENT ROUTES, SAME 24: the orders sigma fixes are "
            "%s, and pf/currency.py's PHI-FREE orders (b-limb of 4<e,n> zero) are %s. THE "
            "PHI-FREE PART OF THE PLATE IS PRECISELY WHAT GALOIS FIXES"
            % (orders, PHI_FREE_ORDERS),
            orders == PHI_FREE_ORDERS,
            fault=(orders == [5, 10]), fault_must_be=False,
            detail="obvious in hindsight -- b = 0 means sigma([a,0]) = [a,0] -- but the two "
                   "routes were measured months apart and never joined. K ≅ 2T is the "
                   "24-cell, which the necklace document says is where 'colour and "
                   "hypercharge live'. FOUR STATEMENTS, ONE OBJECT. (Control: the golden "
                   "orders {5,10} must NOT be the fixed set.)")

    # ---- 4. and the b-limb criterion, checked both ways --------------------------------
    bzero_in = sum(1 for n in fixed if all(bb == 0 for (_, bb) in n.q))
    out = [n for n in NS if sigma_limbs(n) != n.q]
    bzero_out = sum(1 for n in out if all(bb == 0 for (_, bb) in n.q))
    R.check("⚑ AND THE CRITERION IS THE LIMB ITSELF: all %d of K have b = 0 in EVERY limb, "
            "and %d of the %d outside do -- so 'phi-free' and 'sigma-fixed' are the same "
            "predicate on the datum, not two coinciding lists"
            % (bzero_in, bzero_out, len(out)),
            bzero_in == 24 and bzero_out == 0 and len(out) == 96,
            fault=(bzero_out > 0), fault_must_be=False,
            detail="24 IN with b=0 everywhere, 0 of 96 OUT. The datum carries its own "
                   "membership -- no list, no index. (Control: a single b=0 vertex outside "
                   "K would break the equivalence.)")

    R.note("⛔ WHAT IS OPEN, NOT CLAIMED",
           "that the corpus's free Z2 torsor IS the norm sign. The arithmetic is gated; the "
           "identification is a pattern across three measurements (amplification norm +1, "
           "conjugation's even subgroup of Z/10, and this trit) plus a stated corpus "
           "theorem. A shared Z2 is not a derivation.")
    R.note("⛔ A CORRECTION THE CO MADE, RECORDED",
           "I had claimed THREE independent even-only restrictions. One was bogus: 'odd "
           "powers of sin(pi/5) leave the field' is the ^4 NORMALISATION RESTATED -- the "
           "carrier's observable is 4<p,q>, an inner product, already degree 2, and "
           "4.sin^2(pi/5) = 2 - 2cos(2pi/5) = 3 - phi is the SQUARED CHORD. sin(pi/5) is a "
           "root the carrier never presents. TWO survive, not three.")
    R.note("⛔ NO RTL, NO SILICON", "exact integer-pair arithmetic; no float in any claim")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
