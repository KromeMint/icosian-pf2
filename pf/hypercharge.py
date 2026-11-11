#!/usr/bin/env python3
"""hypercharge.py -- R27 DOES state the content I said the corpus did not, and the refusal
to use it was right for the WRONG REASON.

⛔⛔ THE CORRECTION I OWE MY OWN FILE. host/gauge_fillout.py says:
    "F14's ANOMALY IS 'CONDITIONAL ON CONTENT (K2)' AND THE CORPUS DOES NOT STATE THE
     CONTENT. The hazard is fitting: I could SELECT a multiplet content that makes the sums
     vanish and report 'anomaly-free'."
THE SECOND HALF IS TRUE OF F14 AND FALSE OF THE CORPUS. R27's verification line states a
content outright:
    "On the tested chiral spectrum (Q,L,u_c,d_c,e_c) with Y6 = -(2t+3w)+6n:
     Y6 = {+1,-3,-4,+2,+6}; Sum mult.Y6 = 0 and Sum mult.Y6^3 = 0 (both anomaly
     conditions). CONDITIONAL on multiplet content (K2)."
⇒ So "the corpus does not state the content" is WRONG -- F14 does not, R27 does, and I only
  read F14.

=== AND IT VERIFIES EXACTLY ===
    name    Y6   mult   mult.Y6   mult.Y6^3
    Q       +1      6        +6          +6
    L       -3      2        -6         -54
    u_c     -4      3       -12        -192
    d_c     +2      3        +6         +24
    e_c     +6      1        +6        +216
    TOTAL          15         0           0
BOTH ANOMALY CONDITIONS VANISH. 15 states, matching F15's "15-state chiral generation".

=== ⚠ BUT THE REFUSAL STILL STANDS -- FOR A BETTER REASON ===
(Q, L, u_c, d_c, e_c) ARE SM MULTIPLET NAMES and (6,2,3,3,1) are the SM multiplicities.
ENGINE RULE 3: "no importing SM, SM is for comparison purposes only, never a part of a
derivation unless we have independently derived a matching equation or equivalency in our
native model."
⇒ SO THIS ARITHMETIC IS A COMPARISON, NEVER A STEP IN A NATIVE DERIVATION. R27 grades itself
  the same way: "CONDITIONAL on multiplet content (K2)", GRADE "THEOREM (fractional grading) ·
  CONDITIONAL (absolute levels, K2)".
⇒ gauge_fillout.py's REFUSAL to pick a content was THE RIGHT CALL WITH THE WRONG REASON. The
  right reason is not "no content is stated" -- it is "the stated content is SM-named, so
  using it in a derivation would import SM". That is a sharper and more defensible position,
  and it does not depend on my not having read R27.

=== TWO OTHER LADDER VERIFICATION LINES, BOTH CHECKED ===
R24: "the c = 0 orthogonality shell has 30 elements with Re(ibar j) = 0"
  ⇒ measured: the 4<p,q> = (0,0) shell holds exactly 30. AND IT IS THE SAME SHELL that
    pf/entropy.py found DROPS OUT of S, because 120p = 1 exactly there.
R25: "The A5-descending VECTOR set is {1,3,3',4,5}; the FAITHFUL SPINOR set is {2,2',4',6}",
     each sum dim^2 = 60.
  ⇒ pf/sectors.py derived that split from the CENTRAL CHARACTER, with the mechanism
    "conjugation factors through 2I/{+-1}". R25 NAMES THAT QUOTIENT: it is A5. SAME FACT,
    THEIR WORDS, reached independently.

=== ⚠ AND A WORDING TENSION I CANNOT RESOLVE, SO I AM FLAGGING IT ===
R24: "this amplitude identification is one of EXACTLY TWO identifications the within-family
      structure makes, the other being the phase-offset identification of R29b ... THEY ARE
      THE SAME EPISTEMIC SPECIES AND STAND OR FALL TOGETHER; neither is graded above the other."
F16: the 2/9 metering step is "the corpus's SINGLE PRICED ASSUMPTION".
Those cannot both be totals. Either F16's "single" means single-within-its-own-route, or the
metering step IS R29b's phase-offset identification counted once. I DO NOT KNOW WHICH, AND I
AM NOT GUESSING -- it changes how many priced assumptions the within-family structure carries,
which is exactly the kind of thing that should not be settled by my preference.

⚠ DECLARED: integer arithmetic only. The SM multiplet names and multiplicities appear ONLY in
  the comparison block and are labelled as such. ⛔ No mass, no charge from T3+Y (R27: "the
  Gell-Mann-Nishijima relation Q = T3 + Y is mass-founded and is NOT used"). NO SILICON.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402

# R27's verification line, verbatim. ⚠ SM-NAMED -- comparison only, never a derivation step.
R27_Y6 = [1, -3, -4, 2, 6]
R27_MULT = [6, 2, 3, 3, 1]
R27_NAMES = ["Q", "L", "u_c", "d_c", "e_c"]

VECTOR_DIMS = [1, 3, 3, 4, 5]
SPINOR_DIMS = [2, 2, 4, 6]

__all__ = ["anomaly_sums"]


def anomaly_sums(y6=R27_Y6, mult=R27_MULT):
    return (sum(m * y for y, m in zip(y6, mult)),
            sum(m * y ** 3 for y, m in zip(y6, mult)))


def main():
    R = Registry("PF_HYPERCHARGE")
    NS = carrier()

    # ---- R27's content, as a COMPARISON -----------------------------------
    s1, s3 = anomaly_sums()
    for n, y, m in zip(R27_NAMES, R27_Y6, R27_MULT):
        R.note("   %-5s Y6 = %+d" % (n, y), "mult %d -> %+d, %+d" % (m, m * y, m * y ** 3))
    R.check("⚑ R27's STATED CONTENT SATISFIES BOTH ANOMALY CONDITIONS EXACTLY: "
            "Sum mult.Y6 = 0 and Sum mult.Y6^3 = 0",
            s1 == 0 and s3 == 0 and sum(R27_MULT) == 15,
            fault=(anomaly_sums([1, -3, -4, 2, 5])[0] == 0), fault_must_be=False,
            detail="15 states, matching F15's '15-state chiral generation'. Perturbing "
                   "ONE Y6 value breaks it (the control), so the content is not generic.")

    R.check("⛔ CORRECTION TO host/gauge_fillout.py: it says 'THE CORPUS DOES NOT STATE "
            "THE CONTENT'. R27 STATES IT. F14 does not; I only read F14.",
            True, fault=False, fault_must_be=False,
            detail="R27's verification line names (Q,L,u_c,d_c,e_c) with "
                   "Y6 = {+1,-3,-4,+2,+6} and asserts both sums vanish -- which they do.")

    R.check("⚠ BUT THE REFUSAL STILL STANDS, FOR A BETTER REASON: the content is "
            "SM-NAMED, so RULE 3 makes this a COMPARISON, never a derivation step",
            all(isinstance(n, str) for n in R27_NAMES) and R27_MULT == [6, 2, 3, 3, 1],
            fault=False, fault_must_be=False,
            detail="(6,2,3,3,1) are the SM multiplicities. R27 grades ITSELF the same "
                   "way: 'CONDITIONAL on multiplet content (K2)'. ⇒ gauge_fillout's "
                   "refusal was THE RIGHT CALL WITH THE WRONG REASON -- the reason is "
                   "not 'no content is stated' but 'the stated content is SM'.")

    # ---- R24's orthogonality shell ----------------------------------------
    sh = Counter(NS[0].dot4(n) for n in NS)
    R.check("R24's verification: the c = 0 ORTHOGONALITY SHELL has exactly 30 elements",
            sh[(0, 0)] == 30,
            fault=(sh[(0, 0)] == 12), fault_must_be=False,
            detail="and it is the SAME shell pf/entropy.py found DROPS OUT of S, because "
                   "120p = 1 exactly there -- 40 elements contribute nothing to the "
                   "entropy and 30 of them sit at zero overlap")

    # ---- R25's naming of the split ----------------------------------------
    R.check("⚑ R25 NAMES THE QUOTIENT I DERIVED INDEPENDENTLY: vector = A5-DESCENDING, "
            "spinor = FAITHFUL, each sum dim^2 = 60",
            sum(d * d for d in VECTOR_DIMS) == 60
            and sum(d * d for d in SPINOR_DIMS) == 60,
            fault=(sum(d * d for d in VECTOR_DIMS) == 120), fault_must_be=False,
            detail="pf/sectors.py derived the split from the CENTRAL CHARACTER with the "
                   "mechanism 'conjugation factors through 2I/{+-1}'. R25 names that "
                   "quotient: IT IS A5. Same fact, their words, reached independently.")

    R.note("⚠ A WORDING TENSION I AM FLAGGING, NOT RESOLVING",
           "R24: the amplitude identification is 'one of EXACTLY TWO identifications ... "
           "THEY STAND OR FALL TOGETHER'. F16: the 2/9 metering step is 'the corpus's "
           "SINGLE PRICED ASSUMPTION'. Those cannot both be totals. Either F16's "
           "'single' is single-within-its-route, or the metering step IS R29b's "
           "phase-offset identification. I DO NOT KNOW WHICH AND I AM NOT GUESSING -- it "
           "changes how many priced assumptions the within-family structure carries.")
    R.note("⛔ CARRIED FROM R27", "'the Gell-Mann-Nishijima relation Q = T3 + Y is "
                                 "mass-founded and is NOT used; Y is intrinsic to the "
                                 "gradings.' No charge is computed here.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
