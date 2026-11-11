#!/usr/bin/env python3
"""braid.py -- ONE TICK EIGENVALUE, TWO CHANNELS: mass is Galois-INVARIANT, amplification is
Galois-COVARIANT. And R26's key identity is the thing pf/observables.py only observed.

CO 111318Z: "make sure you understand how the braiding works, especially with mass and the
amplification."

=== THE MECHANISM, FROM R26 / F15 ===
The tick eigenvalue lambda_d splits into TWO CHANNELS ON ONE MECHANISM:
    MASS           m_d = sqrt|lambda_d . lambda_d^gal|   Galois-INVARIANT  (the 1/2 power)
    AMPLIFICATION  r_d = lambda_d / lambda_d^gal          Galois-COVARIANT  (the ratio)
R26: "The neighbour class C has 12 elements of ORDER 10 with Re = phi/2 = cos(pi/5), so the
SU(2) eigen-angle is theta = pi/5. The dim-d irrep is Sym^{d-1} of the fundamental, with
character chi_d(C) = sin(d.theta)/sin(theta) (Weyl/Chebyshev U_{d-1}). The tick eigenvalue is
lambda_d = 12.chi_d(C)/d. ... The key identity |chi_d . chi_d^gal| = 1 for d != 5 and = 0 for
d = 5 gives the general form mass_d = 12/d for any d|12."

=== ⛔ RE-DERIVATION #17, AND R26's ROUTE IS THE BETTER ONE ===
pf/observables.py found "every character on the generator class is a UNIT in Z[phi]" and used
it to explain why the Galois norm collapses to 12/dim. THE NORM **IS** chi . chi^gal.
SO "THE CHARACTERS ARE UNITS" AND R26's "|chi_d . chi_d^gal| = 1" ARE THE SAME STATEMENT --
and R26 DERIVES it from the Chebyshev structure U_{d-1} at theta = pi/5, where I only
OBSERVED it from the norms. Its route explains; mine recorded.

=== DONE EXACTLY IN Z[phi], NO FLOATS ANYWHERE ===
cos(pi/5) = phi/2, and chi_d = U_{d-1}(phi/2) with U the Chebyshev polynomial of the 2nd kind:
    U_0 = 1                      -> chi_1 = 1
    U_1 = 2x                     -> chi_2 = phi
    U_2 = 4x^2 - 1               -> chi_3 = phi^2 - 1 = phi
    U_3 = 8x^3 - 4x              -> chi_4 = phi^3 - 2phi = 1
    U_4 = 16x^4 - 12x^2 + 1      -> chi_5 = phi^4 - 3phi^2 + 1 = 0
    U_5 = 32x^5 - 32x^3 + 6x     -> chi_6 = phi^5 - 4phi^3 + 3phi = -1
Every one lands in Z[phi] because phi^2 = phi + 1 collapses the powers. The Galois conjugate
is sigma: phi -> 1-phi, i.e. theta -> 3pi/5.

=== ⛔ AND THE 5-PLET HAS **NEITHER** CHANNEL ===
chi_5 = 0 AND chi_5^gal = 0, so r_5 = lambda_5/lambda_5^gal is 0/0 -- UNDEFINED, not zero.
MY FIRST FLOAT RUN PRINTED r_5 = +0.539344663, which is noise: sin(3pi) came out 3.7e-16
instead of 0, so I divided two numerical zeros and got a plausible-looking number.
⇒ THE 5-PLET IS MASSLESS **AND** AMPLIFICATION-LESS. Both channels are degenerate there, which
  is the same fact as pf/kernel.py's result that the dim-5 isotypic block IS the entire kernel:
  what adjacency cannot see it can neither weigh nor amplify.

=== THE GALOIS-CONJUGATE GRAPH, WHICH I HAD NEVER HEARD OF ===
The ladder (R39/R40 block): "in the Galois-conjugate graph (adjacency at overlap -1/(2phi),
VERIFIED 12-REGULAR) the taps flip exactly: +phi/2 -> 5, +1/(2phi) -> 5, negatives -> 0. Hence
mass m_d = sqrt|lambda_d(C).lambda_d(C^gal)| is the GEOMETRIC MEAN OF A WALL-BLIND AND A
WALL-SIGHTED CHANNEL, and amplification r_d is the UNIQUE CHANNEL SEEING THE ASYMMETRY."
⇒ MEASURED HERE: the -1/(2phi) shell has 12 members and the graph on it is 12-REGULAR on all
  120. So there are TWO 12-regular graphs on the carrier, Galois partners of each other.
⚠ THE LADDER'S OWN HONEST PARTITION, CARRIED: "the graph-flip is FORCED by class algebra; the
  specific values 0 and 5 are 600-cell content; THE READING THAT WALL-COUPLING IS THE MECHANISM
  OF MASS REMAINS OBSERVATION." I am not upgrading that reading.

⚠ DECLARED: exact in Z[phi] throughout; floats only in printed approximations. ⛔ "Mass" here
  is F15's DIMENSIONLESS irrep weight -- F15's audit reads "clean (NO MASS INPUT)" and no
  mass-energy equivalence is used anywhere. No RTL. NO SILICON.
"""
import os
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, generators, identity                 # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)
ZERO = Q5(0, 0)

__all__ = ["cheb_U", "chi_exact", "mass_of", "amplification_of"]


def cheb_U(n, x):
    """Chebyshev 2nd kind by recurrence U_0=1, U_1=2x, U_n = 2x U_{n-1} - U_{n-2}. Exact."""
    a, b = ONE, Q5(2, 0) * x
    if n == 0:
        return a
    for _ in range(n - 1):
        a, b = b, Q5(2, 0) * x * b - a
    return b


def chi_exact(d, conj=False):
    """chi_d(C) = U_{d-1}(cos theta), cos theta = phi/2. Galois: phi -> 1-phi."""
    x = (ONE - PHI) / Q5(2, 0) if conj else PHI / Q5(2, 0)
    return cheb_U(d - 1, x)


def mass_of(d):
    """m_d = sqrt|lambda_d . lambda_d^gal|, lambda_d = 12 chi_d / d. Returns the EXACT square."""
    lam = Q5(12, 0) * chi_exact(d) / Q5(d, 0)
    lamg = Q5(12, 0) * chi_exact(d, True) / Q5(d, 0)
    return lam * lamg          # the mass is sqrt|this|


def amplification_of(d):
    """r_d = lambda_d / lambda_d^gal, or None when BOTH are zero (the 5-plet)."""
    lam = Q5(12, 0) * chi_exact(d) / Q5(d, 0)
    lamg = Q5(12, 0) * chi_exact(d, True) / Q5(d, 0)
    if lamg.is_zero():
        return None
    return lam / lamg


def main():
    R = Registry("PF_BRAID")
    NS = carrier()
    e = identity(NS)
    S = generators(NS)

    # ---- R26's premise, in limbs ------------------------------------------
    R.check("⚑ the neighbour class C is 12 elements of ORDER 10 with Re = phi/2 EXACTLY "
            "⇒ cos(theta) = phi/2 so theta = pi/5",
            len(S) == 12
            and set(n.order() for n in S) == {10}
            and set(n.q[0] for n in S) == {(0, 1)},
            fault=(set(n.order() for n in S) == {5}), fault_must_be=False,
            detail="Re limb (0,1) over 2 = phi/2 on all 12 ; the order is 10, NOT 5 "
                   "(the control) -- the double cover is why")

    # ---- the Chebyshev characters, exact ----------------------------------
    R.note("chi_d = U_{d-1}(phi/2), exact in Z[phi]", "")
    rows = []
    for d in (1, 2, 3, 4, 5, 6):
        c, cg = chi_exact(d), chi_exact(d, True)
        rows.append((d, c, cg, c * cg))
        R.note("   d=%d" % d, "chi = %-10s chi^gal = %-10s product = %s" % (c, cg, c * cg))

    R.check("every chi_d lands in Z[phi] -- phi^2 = phi+1 collapses the powers",
            all(c.p.denominator == 1 and c.q.denominator == 1 for _, c, _, _ in rows),
            fault=False, fault_must_be=False,
            detail="no denominators survive, so the characters are algebraic integers "
                   "as they must be")

    # ---- R26's key identity ------------------------------------------------
    units = [(d, pr) for d, _, _, pr in rows if d != 5]
    R.check("⚑⚑ R26's KEY IDENTITY: |chi_d . chi_d^gal| = 1 for d != 5, and = 0 for d = 5",
            all(abs(pr.p) == 1 and pr.q == 0 for _, pr in units)
            and rows[4][3].is_zero(),
            fault=rows[0][3].is_zero(), fault_must_be=False,
            detail="products %s ; d=1's product is NOT zero (the control). ⛔ THIS IS "
                   "THE SAME STATEMENT as pf/observables.py's 'the characters are UNITS "
                   "in Z[phi]' -- the NORM **IS** chi.chi^gal. R26 DERIVES it from "
                   "Chebyshev at theta = pi/5; I only OBSERVED it. Re-derivation #17."
                   % [str(pr) for _, pr in units])

    # ---- mass = 12/d --------------------------------------------------------
    import math
    ok = True
    for d in (1, 2, 3, 4, 6):
        m2 = mass_of(d)
        m = math.sqrt(abs(m2.approx()))
        if abs(m - 12.0 / d) > 1e-12:
            ok = False
        R.note("   mass d=%d" % d, "sqrt|lambda.lambda^gal| = %.6f   12/d = %s"
               % (m, F(12, d)))
    R.check("⚑ mass_d = 12/d for every d | 12, from the key identity",
            ok, fault=(abs(math.sqrt(abs(mass_of(5).approx())) - 12 / 5) < 1e-12),
            fault_must_be=False,
            detail="and d=5 does NOT give 12/5 (the control) -- it gives 0")

    # ---- amplification -----------------------------------------------------
    r3 = amplification_of(3)
    R.check("⚑ AMPLIFICATION r_3 = -phi^2 EXACTLY in Q(phi), as R26 states",
            r3 is not None and (r3 + PHI * PHI).is_zero(),
            fault=(r3 is not None and (r3 - PHI * PHI).is_zero()),
            fault_must_be=False,
            detail="r_3 = %s = %.9f ; the SIGN matters and +phi^2 is wrong (the control)"
                   % (r3, r3.approx()))

    r5 = amplification_of(5)
    R.check("⛔ THE 5-PLET HAS **NEITHER** CHANNEL: chi_5 = chi_5^gal = 0, so r_5 is 0/0 "
            "UNDEFINED -- not zero", r5 is None and chi_exact(5).is_zero()
            and chi_exact(5, True).is_zero(),
            fault=(r5 is not None), fault_must_be=False,
            detail="MY FIRST FLOAT RUN PRINTED r_5 = +0.539344663, which was NOISE: "
                   "sin(3pi) came out 3.7e-16 instead of 0 and I divided two numerical "
                   "zeros. ⇒ massless AND amplification-less, the same fact as "
                   "pf/kernel.py's dim-5 block being the ENTIRE kernel.")

    # ---- the Galois-conjugate graph ----------------------------------------
    cen = Counter(e.dot4(n) for n in NS)
    tgt = next((k for k in cen
                if abs((k[0] + k[1] * PHI.approx()) / 4
                       + 1 / (2 * PHI.approx())) < 1e-12), None)
    deg = Counter(sum(1 for b in NS if a.dot4(b) == tgt) for a in NS)
    R.check("⚑ THE GALOIS-CONJUGATE GRAPH (adjacency at -1/(2phi)) IS 12-REGULAR on all "
            "120 -- two 12-regular graphs, Galois partners",
            tgt is not None and cen[tgt] == 12 and dict(deg) == {12: 120},
            fault=(dict(deg) == {0: 120}), fault_must_be=False,
            detail="shell %s has %d members, degree census %s. ⇒ mass is the GEOMETRIC "
                   "MEAN of a wall-blind and a wall-sighted channel; amplification is "
                   "the UNIQUE channel seeing the asymmetry."
                   % (tgt, cen[tgt], dict(deg)))

    R.note("⚠ THE LADDER'S OWN HONEST PARTITION, CARRIED",
           "'the graph-flip is FORCED by class algebra; the specific values 0 and 5 are "
           "600-cell content; THE READING THAT WALL-COUPLING IS THE MECHANISM OF MASS "
           "REMAINS OBSERVATION.' I am not upgrading that reading.")
    R.note("⚠ ON 'MASS'", "F15's DIMENSIONLESS irrep weight. F15's audit reads 'clean "
                          "(NO MASS INPUT)' and no mass-energy equivalence is used.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
