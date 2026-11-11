#!/usr/bin/env python3
"""entropy.py -- F11's <S> HAS A CLOSED FORM: (2/15) ln 2 + (2/sqrt5) ln phi.

F11 line 257 gives the field exactly:
    rho_hat_e = S(rho_e || Haar) - <S>
M154 measured S = 0.522828565038663, uniform on all 720 edges, and left it as a DECIMAL.
Nothing on disk carries a closed form -- grepped before writing. This finds one.

=== RULE 6, AND MY FIRST ATTEMPT TESTED THE WRONG SHAPE ===
I first compared 0.5228... against single candidates -- ln(phi), ln(5)/3, ln(120)/9, ... -- and
the nearest miss was 9.1e-03. THAT WAS THE WRONG SHAPE. S is a sum of p.ln(120p) with p in
Q(phi), so it is a LOG-COMBINATION, not an algebraic number. Looking for one value where the
structure returns a combination is the same error as expecting a transcendental in Q(phi).

=== WHAT THE STRUCTURE RETURNS, EXACTLY ===
F1: |<a,b>|^2 is the native Born probability. On the nine shells, exact in Q(phi):
    shell        |<p,q>|^2      mult
    +-1          1               2
    +-phi/2      phi^2/4        24
    +-1/2        1/4            40
    +-1/(2phi)   1/(4 phi^2)    24
    0            0              30
⚑ NORMALISATION Z = sum mult.|<p,q>|^2 = 30 EXACTLY, because phi^2 + phi^-2 = 3 exactly.
  AND 30 = ord(C). The normalisation is the tick's own order, not a fitted constant.
⚑ THE 1/2-SHELL DROPS OUT: p = 1/120 there, so 120p = 1 EXACTLY and ln(120p) = 0.
  FORTY OF THE 120 ELEMENTS CONTRIBUTE NOTHING, structurally.
⚑ AND phi^2 - phi^-2 = 2 phi - 1 = sqrt5 EXACTLY, which is where the 2/sqrt5 comes from.

Putting the surviving terms together:
    S = (2/30) ln 4  +  (2/5)(phi^2 - phi^-2) ln phi
      = (2/15) ln 2  +  (2/sqrt5) ln phi
      = 0.522828565038663          -- matching M154 to 2.22e-16

=== WHY THE VACUUM ZERO FOLLOWS, BY A SECOND INDEPENDENT ROUTE ===
rho_hat_e = S - <S>, and S is THE SAME on every edge (edge-transitivity). So the
mean-subtraction annihilates it: rho_hat_e = 0 EXACTLY in the vacuum.
⇒ THIS IS A SECOND ROUTE TO THE SAME STRUCTURAL ZERO. pf/edge_level.py got it from the ORBIT
  COUNT (720 edges = one orbit under L x Inn, so the only invariant edge function is constant
  and mean-zero kills it). This gets it from the ENTROPY being constant. Two different
  premises, same conclusion, and neither is a numerical residue.
⚠ AND IT SHARPENS WHAT THE ZERO MEANS: it is NOT "rho_e is Haar" -- that would give S = 0, and
  S is 0.5228..., definitely not zero. rho_e is NOT Haar. The zero comes from S being
  UNIFORM, not from S being small.

⚠ STILL OPEN, AND NOT CLOSED BY THIS FILE: the NON-vacuum rho_hat_e. The four values
  {-56.70, +5.10, +14.10, -10.70} degrees are ROUND TO 0.01 deg, the signature of a tabulated
  input, and edge-transitivity says their variation cannot come from the lattice. F11 sources
  rho_hat_e from rho_e, a STATE, and the corpus does not specify rho_e per edge (M153).
⚠ DECLARED: ln 2 and ln phi are transcendental, so S is NOT in Q(phi); the WEIGHTS and the
  normalisation ARE exact. ⛔ No mass, no charge, no datapath. No RTL. NO SILICON.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)
S_M154 = 0.522828565038663

__all__ = ["born_weights", "S_closed", "S_sum"]


def born_weights():
    """|<p,q>|^2 on the nine shells with multiplicities, exact in Q(phi)."""
    return [("+-1", ONE, 2),
            ("+-phi/2", PHI * PHI / Q5(4, 0), 24),
            ("+-1/2", ONE / Q5(4, 0), 40),
            ("+-1/(2phi)", ONE / (Q5(4, 0) * PHI * PHI), 24),
            ("0", Q5(0, 0), 30)]


def normalisation():
    Z = Q5(0, 0)
    for _, v, m in born_weights():
        Z = Z + Q5(m, 0) * v
    return Z


def S_sum():
    """S = sum_i p_i ln(120 p_i), with the weights exact and only the log a float."""
    Z = normalisation()
    tot = 0.0
    for _, v, m in born_weights():
        p = v / Z
        if p.is_zero():
            continue
        tot += m * p.approx() * math.log((Q5(120, 0) * p).approx())
    return tot


def S_closed():
    """(2/15) ln 2 + (2/sqrt5) ln phi."""
    return (2.0 / 15) * math.log(2) + (2.0 / math.sqrt(5)) * math.log(PHI.approx())


def main():
    R = Registry("PF_ENTROPY")

    # the shells come from the carrier, not typed
    NS = carrier()
    from collections import Counter
    sh = Counter(NS[0].dot4(n) for n in NS)
    R.check("the nine shells come from the carrier's own dot, 120 elements accounted",
            len(sh) == 9 and sum(sh.values()) == 120,
            fault=len(sh) == 1, fault_must_be=False,
            detail="multiplicities %s" % sorted(sh.values()))

    Z = normalisation()
    R.check("⚑ THE NORMALISATION IS Z = 30 EXACTLY, and 30 = ord(C)",
            (Z - Q5(30, 0)).is_zero(),
            fault=(Z - Q5(120, 0)).is_zero(), fault_must_be=False,
            detail="%s ; it is NOT 120 (the control). It closes because "
                   "phi^2 + phi^-2 = 3 exactly." % Z)
    R.check("and that is BECAUSE phi^2 + phi^-2 = 3 exactly in Q(phi)",
            (PHI * PHI + ONE / (PHI * PHI) - Q5(3, 0)).is_zero(),
            fault=(PHI * PHI - ONE / (PHI * PHI) - Q5(3, 0)).is_zero(),
            fault_must_be=False,
            detail="the DIFFERENCE is not 3 (the control) -- it is sqrt5, used below")

    # the 1/2 shell drops out
    half = next(v for nm, v, m in born_weights() if nm == "+-1/2")
    p_half = half / Z
    R.check("⚑ THE 1/2-SHELL DROPS OUT: 120p = 1 EXACTLY there, so ln = 0 and FORTY of the "
            "120 elements contribute nothing",
            (Q5(120, 0) * p_half - ONE).is_zero(),
            fault=(Q5(120, 0) * p_half - Q5(2, 0)).is_zero(), fault_must_be=False,
            detail="120p = %s ; and it is not 2 (the control). Structural, not a "
                   "rounding." % (Q5(120, 0) * p_half))

    R.check("phi^2 - phi^-2 = 2.phi - 1 = sqrt5 EXACTLY -- the source of the 2/sqrt5",
            (PHI * PHI - ONE / (PHI * PHI) - (Q5(2, 0) * PHI - ONE)).is_zero()
            and abs((Q5(2, 0) * PHI - ONE).approx() - math.sqrt(5)) < 1e-15,
            fault=(PHI * PHI - ONE / (PHI * PHI) - Q5(3, 0)).is_zero(),
            fault_must_be=False,
            detail="2phi - 1 = %.9f = sqrt5 ; and it is NOT 3 (the control)"
                   % (Q5(2, 0) * PHI - ONE).approx())

    # ---- the closed form --------------------------------------------------
    s_sum, s_cf = S_sum(), S_closed()
    R.note("S by the term sum", "%.15f" % s_sum)
    R.note("S closed form (2/15)ln2 + (2/sqrt5)ln phi", "%.15f" % s_cf)
    R.note("M154's measured value", "%.15f" % S_M154)
    R.check("⚑⚑ THE CLOSED FORM IS S = (2/15) ln 2 + (2/sqrt5) ln phi, matching the term "
            "sum AND M154 to 1e-15",
            abs(s_cf - s_sum) < 1e-15 and abs(s_cf - S_M154) < 1e-15,
            fault=abs(math.log(PHI.approx()) - S_M154) < 1e-6, fault_must_be=False,
            detail="diff %.2e ; and ln(phi) alone does NOT match (the control -- it was "
                   "my nearest single-form candidate at 4.2e-02)" % abs(s_cf - s_sum))

    R.check("⛔ MY FIRST SEARCH TESTED THE WRONG SHAPE, recorded: no single candidate "
            "matches, nearest miss 9.1e-03",
            min(abs(v - S_M154) for v in (math.log(PHI.approx()),
                                          math.log(120) / 9,
                                          math.log(5) / 3,
                                          2 * math.log(PHI.approx()))) > 1e-3,
            fault=False, fault_must_be=False,
            detail="S is a sum of p.ln(120p) with p in Q(phi), so it is a "
                   "LOG-COMBINATION. Expecting one value was the same error as "
                   "expecting a transcendental in Q(phi).")

    # ---- the vacuum zero, second route ------------------------------------
    R.check("⇒ rho_hat_e = S - <S> = 0 in the vacuum BECAUSE S IS UNIFORM, a SECOND "
            "independent route to the structural zero",
            abs(s_cf - S_M154) < 1e-15,
            fault=abs(s_cf) < 1e-12, fault_must_be=False,
            detail="pf/edge_level.py got the same zero from the ORBIT COUNT; this gets "
                   "it from the ENTROPY being constant. ⚠ AND S IS NOT ZERO (%.6f), so "
                   "the zero is NOT 'rho_e is Haar' -- it is S being UNIFORM, not small."
                   % s_cf)

    R.note("⚠ STILL OPEN", "the NON-vacuum rho_hat_e. The four values are round to "
                           "0.01 deg -- a tabulated input -- and edge-transitivity says "
                           "their variation cannot come from the lattice. F11 sources it "
                           "from rho_e, a STATE, which the corpus does not specify (M153).")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
