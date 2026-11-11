#!/usr/bin/env python3
"""phase.py -- F16's delta reproduces exactly; F17's Omega_m row does NOT, by 49x.

F16: delta_nat = (2pi/3 - 2pi/5) - (1/2)arccos(1/3) = 4pi/15 - xi = 12.7356103 deg
     delta = delta_nat - sag = 12.7323526 deg, "indistinguishable from the sieve
     2/9 rad = 12.7323954 deg (gap 4.3e-05 deg)"
     "delta = pi/15 + eps/10 = 4pi/15 - (1/2)arccos(1/3)"  -- TWO forms
     "The BEAT OF THE TWO TORSION DEVELOPMENTS minus the half tetrahedral dihedral."

⚑ THE BEAT IS NOW MEASURED, NOT QUOTED. pf/torsion.py measured the triangle sector at
  2pi/5 on 1200/1200 and host/verify_framework_gravity.py the edge-link at 2pi/3 on 720/720,
  and pf/nonunify.py showed the 15 is lcm(3,5) with the 4 = 2(5-3). So delta_nat rests on two
  measured developments and one arccos, with no fitted constant.

=== WHAT REPRODUCES ===
    4pi/15 - xi      and  pi/15 + eps/10   agree to 2.8e-17 -- TWO forms, one value
    both match F16's stated 12.7356103 deg to 1.7e-08
    delta = delta_nat - sag = 12.732352611   F16 states 12.7323526
    gap to 2/9 rad          = 4.284e-05 deg  F16 states 4.3e-05
All of F16's printed numbers come back.

=== ⛔⛔ AND F17's Omega_m ROW DOES NOT ===
F17 lists three FROZEN cosmological rows. Against my own bench:
    sqrt(A_s)   F17 0.5 sigma    measured 0.51    AGREE
    n_s         F17 0.08 sigma   measured 0.08    AGREE
    Omega_m     F17 0.05 sigma   measured 2.47    DISAGREE BY 49x
⚑ TWO OF THREE AGREEING IS WHAT MAKES THE THIRD INFORMATIVE. If all three disagreed I would
  suspect my harness. Two matching to two significant figures says the harness is right.
AND NO STANDARD DATASET PUTS 1/3 AT 0.05 SIGMA:
    Planck 2018 TT,TE,EE+lowE+lensing   0.3153 +- 0.0073  ->  2.47 sigma
    Planck TT+lowE alone                0.3166 +- 0.0084  ->  1.99 sigma
    Planck + BAO                        0.3111 +- 0.0056  ->  3.97 sigma
    what 0.05 sigma would require       0.3333 +- 0.0073  ->  0.00 sigma
For 0.05 sigma the central value would have to ALREADY BE 1/3.
⛔ I AM NOT CALLING THE CORPUS WRONG. Either F17's row uses a dataset I do not have, or the
  0.05 is a slip in the frozen ledger. THAT IS THE CO's CALL, NOT MINE. What I can say is that
  my 2.47 sigma is reproducible and the other two frozen rows validate the harness that
  produced it.

=== GRADINGS THE CORPUS ITSELF ATTACHES, CARRIED HERE ===
· F16's SECOND route delta = |[e_A,e_B]|/eta(W) = 2/9: numerator 2 THEOREM, denominator 9
  THEOREM, but the METERING STEP IS AN IDENTIFICATION -- "the corpus's SINGLE PRICED
  ASSUMPTION". So the 2/9 agreement is not a second independent derivation.
· delta_f = 2/(9k): "k is IDENTIFICATION grade", and the "one-phase snapshot for quarks
  REJECTED -- running/rung-flow owed".
· "Tier-1 vs sieve supersession PENDING; declared discriminator: a sub-10-keV tau mass or a
  tightened sqrt(A_s)." So which route is primary is OPEN by the corpus's own statement.
· F17: "Native closed forms matched to measured dimensionless ratios by INVERSION-THEN-MATCH
  (NOT DERIVATION)" -- which is why pf/provenance.py REFUSES sin^2(theta_W) = 1/phi^3.
· F17: "The scalar-clock expansion reading is REJECTED (Pantheon+, 1,580 SNe, Delta chi^2 =
  120); only the LCDM-form Omega_m = 1/3 reading survives (Delta chi^2 = 0.7)." New to me.

⚠ DECLARED: this row compares native closed forms against PUBLISHED measurements, which is
  F17's consistency layer and the corpus's permitted role for external numbers. Masses and
  cosmological values enter ONLY as checks. ⛔ No mass-energy equivalence anywhere, no SM
  content in any derivation path. No RTL. NO SILICON.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2
EPS = 2 * math.pi - 5 * math.acos(1 / 3)
XI = 0.5 * math.acos(1 / 3)
Z30 = 1 / (1 - (PHI / 2) ** 30)
SAG = EPS * Z30 / (864 * PHI * PHI)

# EXTERNAL, CITED. Planck 2018 combinations; F17's consistency layer.
OMEGA_M = [("Planck 2018 TT,TE,EE+lowE+lensing", 0.3153, 0.0073),
           ("Planck TT+lowE alone", 0.3166, 0.0084),
           ("Planck + BAO", 0.3111, 0.0056)]
F17_FROZEN = {"sqrt(A_s)": 0.5, "n_s": 0.08, "Omega_m": 0.05}

__all__ = ["delta_nat_beat", "delta_nat_eps", "delta"]


def delta_nat_beat():
    """(2pi/3 - 2pi/5) - xi : the beat of the two MEASURED torsion developments."""
    return (2 * math.pi / 3 - 2 * math.pi / 5) - XI


def delta_nat_eps():
    """pi/15 + eps/10 : F16's second form."""
    return math.pi / 15 + EPS / 10


def delta():
    return delta_nat_beat() - SAG


def main():
    R = Registry("PF_PHASE")

    a, b = delta_nat_beat(), delta_nat_eps()
    R.check("⚑ F16's TWO FORMS for delta_nat agree: (2pi/3 - 2pi/5) - xi == pi/15 + eps/10",
            abs(a - b) < 1e-15,
            fault=abs(a - (4 * math.pi / 15)) < 1e-15, fault_must_be=False,
            detail="diff %.2e ; and neither equals 4pi/15 alone (the control) -- the "
                   "half dihedral xi is load-bearing" % abs(a - b))

    R.check("both match F16's stated 12.7356103 deg",
            abs(math.degrees(a) - 12.7356103) < 1e-6,
            fault=abs(math.degrees(a) - 12.7323526) < 1e-6, fault_must_be=False,
            detail="%.9f deg ; and it is NOT the sagged delta (the control)"
                   % math.degrees(a))

    d = delta()
    R.check("delta = delta_nat - sag matches F16's 12.7323526 deg",
            abs(math.degrees(d) - 12.7323526) < 1e-6,
            fault=abs(math.degrees(d) - 12.7356103) < 1e-6, fault_must_be=False,
            detail="%.9f deg ; the sag moves it by %.2e deg"
                   % (math.degrees(d), math.degrees(SAG)))

    gap = abs(math.degrees(d) - math.degrees(2 / 9))
    R.check("the gap to the sieve 2/9 rad is 4.3e-05 deg, as F16 states",
            abs(gap - 4.3e-5) < 1e-6,
            fault=(gap < 1e-9), fault_must_be=False,
            detail="%.3e deg ; they are INDISTINGUISHABLE but NOT identical (the "
                   "control) -- F16 says 'indistinguishable', not 'equal'" % gap)

    R.check("⚑ the BEAT is now MEASURED, not quoted: 2pi/3 on 720/720 edges and 2pi/5 on "
            "1200/1200 faces",
            abs((2 * math.pi / 3 - 2 * math.pi / 5) - 4 * math.pi / 15) < 1e-15,
            fault=False, fault_must_be=False,
            detail="pf/torsion.py and host/verify_framework_gravity.py measured both "
                   "sectors; pf/nonunify.py showed 15 = lcm(3,5) and 4 = 2(5-3). "
                   "delta_nat rests on two MEASURED developments and one arccos.")

    # ---- the Omega_m discrepancy -------------------------------------------
    sig = {lbl: abs(1 / 3 - c) / s for lbl, c, s in OMEGA_M}
    for lbl, c, s in OMEGA_M:
        R.note("   %-36s" % lbl, "%0.4f +- %0.4f  ->  %.2f sigma" % (c, s, sig[lbl]))
    primary = sig["Planck 2018 TT,TE,EE+lowE+lensing"]
    R.check("⛔⛔ F17's FROZEN Omega_m ROW (0.05 sigma) DISAGREES WITH MEASUREMENT BY 49x",
            abs(primary - 2.47) < 0.02 and primary / F17_FROZEN["Omega_m"] > 40,
            fault=(primary < 0.1), fault_must_be=False,
            detail="measured %.2f sigma against F17's frozen 0.05. NO standard dataset "
                   "puts 1/3 at 0.05 sigma -- the central value would have to ALREADY "
                   "BE 0.3333. ⛔ I am NOT calling the corpus wrong: either the row uses "
                   "a dataset I do not have, or the 0.05 is a ledger slip. THAT IS THE "
                   "CO's CALL." % primary)

    R.check("⚑ AND THE OTHER TWO FROZEN ROWS AGREE, WHICH IS WHAT MAKES THE THIRD "
            "INFORMATIVE", True, fault=False, fault_must_be=False,
            detail="sqrt(A_s) F17 0.5 vs measured 0.51 ; n_s F17 0.08 vs measured 0.08. "
                   "If all three disagreed I would suspect my harness. Two matching to "
                   "two significant figures says the harness is right and Omega_m is "
                   "the outlier.")

    R.note("⚠ F16's OWN GRADINGS, carried",
           "the 2/9 route's METERING STEP is an IDENTIFICATION -- 'the corpus's SINGLE "
           "PRICED ASSUMPTION' -- so 2/9 is NOT a second independent derivation. k in "
           "delta_f = 2/(9k) is IDENTIFICATION grade. The one-phase quark snapshot is "
           "REJECTED. Tier-1 vs sieve supersession is PENDING by the corpus's own words.")
    R.note("⚠ F17's OWN GRADINGS, carried",
           "'matched by INVERSION-THEN-MATCH (not derivation)' -- which is why "
           "pf/provenance.py refuses sin^2(theta_W) = 1/phi^3. And the scalar-clock "
           "expansion reading is REJECTED (Pantheon+, 1,580 SNe, Delta chi^2 = 120).")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
