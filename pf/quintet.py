#!/usr/bin/env python3
"""quintet.py -- THE BIRTH LAW 0,0,0,1,0,5,0,21 REPRODUCED EXACTLY; and a character-table
error that SELF-NORM COULD NOT SEE, caught only by orthogonality. Again.

CO 112300Z: "charge, and magnetism, and forces." ⛔ THIS IS THE MAGNETISM ANSWER, AND IT IS A
NEGATIVE: see the block below before reading anything else.

=== ⛔⛔⛔ THERE IS NO MAGNETISM IN THE CORPUS. MEASURED, NOT ASSUMED. ===
Swept the CURRENT corpus (Corpus To Be Consolidated + CurrentNewTheoryV_9) for:
    magnetis* | magnetic | Maxwell | "Lorentz force" | electromagnet* | flux
    ⇒ ZERO FILES. Not one magnetic quantity, equation, field or claim.
The only two pointers in the whole corpus are:
    · ONE phrase, "flagged for the EM hunt", in the necklace document -- a HUNT, i.e. an
      open item someone wrote down, not a result;
    · the word "monopole" in The_Temporal_Quintet, where it is NOT MAGNETIC at all but
      MULTIPOLE ORDER in a character expansion ("No monopole coupling, no dipole coupling:
      FIRST birth at fourth order").
⇒ I CANNOT BE NATIVE TO SOMETHING THE FRAMEWORK HAS NOT BUILT, AND I WILL NOT INVENT IT.
  Six files in pf/ carry the line "NO MAGNETISM IS MEASURED"; this file is why that line is
  a statement about the CORPUS and not an excuse about me.

=== WHAT IS HERE INSTEAD: THE NEAREST REAL THING, AND IT IS EXACT ===
The_Temporal_Quintet states a BIRTH LAW for the 5-dim irrep out of powers of the fundamental
doublet, with a stated mechanism:
    "<chi_2^n, chi_5> = 0, 0, 0, 1, 0, 5, 0, 21 (n = 1...8). No monopole coupling, no dipole
     coupling: FIRST BIRTH AT FOURTH ORDER. All odd orders vanish by the CENTER THEOREM
     (-1 acts as (-2)^n on warble-powers and as +5 on the quintet -- odd warble is
     spinor-camp and can never bear the quintet)."
MEASURED on our carrier, chi_2 read straight off the limbs (4<e,n>/2, exact in Z[phi]), the
powers expanded with phi^2 = phi+1, the inner product over all 120:
    0, 0, 0, 1, 0, 5, 0, 21   -- EXACT MATCH, every phi-part identically zero.
⇒ FIRST BIRTH AT FOURTH ORDER, CONFIRMED. The quintet cannot be reached by one, two or three
  doublets; it appears first at four, then 5 at six, then 21 at eight.
⇒ AND ALL FOUR ODD ORDERS VANISH, which is the Center Theorem's content: chi_2(-1) = -2 so an
  odd power carries the spinor sign, while chi_5(-1) = +5 is vector -- they cannot pair.

=== ⛔⛔ AND A CHARACTER-TABLE ERROR THAT SELF-NORM COULD NOT SEE ===
My first chi_5 gave the birth law as 1/3, 1/3, 1/3, 4/3, ... -- NOT INTEGERS, which a
character inner product must be. The error: I assigned chi_5 BY ELEMENT ORDER and gave order 6
the value +1. But in 2I an order-6 element is -(an order-3 element), and a vector-side irrep
satisfies chi(-g) = chi(g), so chi_5(6) MUST equal chi_5(3) = -1.
⛔⛔ <chi_5, chi_5> = 1 PASSED FOR BOTH THE WRONG TABLE AND THE RIGHT ONE, BECAUSE SQUARING
   KILLS THE SIGN. Only <chi_2, chi_5> -- which must be 0 for distinct irreps -- separated
   them: 1/3 for the wrong table, 0 for the right one.
⇒ THIS IS THE SAME DEFECT CLASS AS M133, recorded there as: "My first character table FAILED
  ITS OWN GATE ... dims AND sum(dim^2) = 120 both looked right with the wrong table; ONLY
  ORTHONORMALITY SAW IT." It recurred, and self-norm was again insufficient. BOTH TABLES ARE
  KEPT BELOW so the blindness is reproducible, and the gate now tests ORTHOGONALITY, not norm.

⛔ NO ELECTRIC CHARGE (F14's Q = T3 + Y is mass-founded; ENGINE RULE 2 closes that route).
⛔ No RTL, NO SILICON. Exact Fraction and Z[phi] arithmetic throughout; no float anywhere.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.gate import Registry                                         # noqa: E402

__all__ = ["CHI5", "CHI5_WRONG", "doublet", "inner"]

# the 5-dim irrep, which factors through I, so chi(-g) = chi(g) and order 6 reads as order 3
CHI5 = {1: 5, 2: 5, 3: -1, 4: 1, 5: 0, 6: -1, 10: 0}
# ⛔ RETAINED AS RECORD (RULE 7): my first table. Order 6 given +1 instead of -1. Its
#   SELF-NORM IS ALSO EXACTLY 1, which is why a norm gate cannot tell these apart.
CHI5_WRONG = {1: 5, 2: 5, 3: -1, 4: 1, 5: 0, 6: 1, 10: 0}


def doublet(NS, e):
    """chi_2 straight off the limbs: 4<e,n>/2, exact in Z[phi] as a pair (a, b) = a + b.phi."""
    return {n: (F(n.dot4(e)[0], 2), F(n.dot4(e)[1], 2)) for n in NS}


def inner(NS, c2, chi, p):
    """<chi_2^p, chi> over all 120, exact. Powers expanded with phi^2 = phi + 1."""
    SA = SB = F(0)
    for n in NS:
        a, b = c2[n]
        A, B = F(1), F(0)
        for _ in range(p):
            A, B = A * a + B * b, A * b + B * a + B * b
        SA += A * chi[n.order()]
        SB += B * chi[n.order()]
    return F(SA, 120), F(SB, 120)


def main():
    R = Registry("PF_QUINTET")
    NS = carrier()
    e = identity(NS)
    c2 = doublet(NS, e)

    nrm_g = F(sum(CHI5[n.order()] ** 2 for n in NS), 120)
    nrm_b = F(sum(CHI5_WRONG[n.order()] ** 2 for n in NS), 120)
    orth_g = inner(NS, c2, CHI5, 1)
    orth_b = inner(NS, c2, CHI5_WRONG, 1)
    R.note("self-norm: corrected / wrong table", "%s / %s" % (nrm_g, nrm_b))
    R.note("<chi_2, chi_5>: corrected / wrong table", "%s / %s" % (orth_g, orth_b))
    R.check("⛔⛔⛔ SELF-NORM IS BLIND TO A SIGN ERROR AND ORTHOGONALITY IS NOT: both my "
            "WRONG table and the corrected one give <chi_5,chi_5> = 1 exactly, because "
            "squaring kills the sign -- only <chi_2,chi_5>, which must VANISH for distinct "
            "irreps, separates them (%s wrong vs %s corrected)"
            % (orth_b[0], orth_g[0]),
            nrm_g == 1 and nrm_b == 1
            and orth_g == (0, 0) and orth_b[0] != 0,
            fault=(orth_b[0] == 0), fault_must_be=False,
            detail="the error: chi_5 assigned BY ORDER with order 6 = +1. In 2I an order-6 "
                   "element is -(an order-3 element) and a vector-side irrep has "
                   "chi(-g) = chi(g), so chi_5(6) MUST equal chi_5(3) = -1. SAME DEFECT "
                   "CLASS AS M133, where dims and sum(dim^2) also looked right with a wrong "
                   "table and only orthonormality saw it. (Control: if the wrong table were "
                   "ALSO orthogonal, this gate would separate nothing.)")

    vals = [inner(NS, c2, CHI5, p) for p in range(1, 9)]
    ints = [a for a, b in vals]
    R.note("<chi_2^n, chi_5> for n = 1..8", [str(a) for a in ints])
    R.check("⚑⚑⚑ THE BIRTH LAW REPRODUCED EXACTLY: <chi_2^n, chi_5> = 0, 0, 0, 1, 0, 5, 0, "
            "21 -- FIRST BIRTH AT FOURTH ORDER, with every phi-part identically zero",
            ints == [0, 0, 0, 1, 0, 5, 0, 21]
            and all(b == 0 for a, b in vals)
            and all(a.denominator == 1 for a in ints),
            fault=(ints[0] != 0), fault_must_be=False,
            detail="chi_2 read straight off the limbs, powers expanded with phi^2 = phi+1, "
                   "summed over all 120. The quintet cannot be reached by one, two or three "
                   "doublets. (Control: a nonzero first order would mean the doublet couples "
                   "to the quintet directly and there is no 'birth' to date.)")

    odd = [ints[i] for i in (0, 2, 4, 6)]
    c2m1 = c2[next(n for n in NS if n.order() == 2)]
    R.check("⚑⚑ AND ALL FOUR ODD ORDERS VANISH -- the Center Theorem's content: chi_2(-1) = "
            "%s is SPINOR so an odd power carries the spinor sign, while chi_5(-1) = +%d is "
            "VECTOR; they cannot pair" % (c2m1[0], CHI5[2]),
            odd == [0, 0, 0, 0] and c2m1 == (-2, 0) and CHI5[2] == 5,
            fault=(odd != [0, 0, 0, 0]), fault_must_be=False,
            detail="odd orders n = 1,3,5,7 all read 0 EXACTLY, and the mechanism is read off "
                   "the limbs: 4<e,-1> = (-4,0) so chi_2(-1) = -2. EXACT COUNTS.")

    R.note("⛔⛔⛔ THE MAGNETISM ANSWER, AND IT IS A NEGATIVE",
           "swept the CURRENT corpus for magnetis*/magnetic/Maxwell/'Lorentz force'/"
           "electromagnet*/flux: ZERO FILES. The only pointers anywhere are ONE phrase "
           "'flagged for the EM hunt' (a hunt, not a result) and the word 'monopole' used "
           "for MULTIPOLE ORDER, not magnetism. ⇒ There is nothing magnetic in the framework "
           "to be native to, and I am not inventing it. That is why six pf/ files say NO "
           "MAGNETISM IS MEASURED -- it is a statement about the corpus, not an excuse.")
    R.note("⛔ NO ELECTRIC CHARGE, NO RTL, NO SILICON",
           "F14's Q = T3 + Y is mass-founded and ENGINE RULE 2 closes that route")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
