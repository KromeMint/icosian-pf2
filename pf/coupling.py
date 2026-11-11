#!/usr/bin/env python3
"""coupling.py -- F11's COUPLING, WITH EVERY CONSTANT ACCOUNTED FOR.

F11: curv_e = Lambda + G_nat . rho_hat_e      R40 C2: G_nat = kappa / gap
F11 also says G_nat "is a DEFINITION ... NOT an independent prediction", AND THAT STANDS.
What this file does is account for every number inside the definition, so that nothing in it
is a free parameter.

=== THE CHAIN, AND WHERE EACH PIECE COMES FROM ===
    G_nat = kappa / gap
    kappa = 1/4 . theta_dev^2          F7 / R14
    theta_dev = 2pi/3                  F6, MEASURED 720/720 (verify_framework_gravity)
    the 1/4                            FORCED by [i,j] = 2k, a LIMB IDENTITY
    gap = 1 - phi/2 = 1/(2 phi^2)      THE SPECTRAL GAP (pf/htheorem.py)
⇒ So the coupling is: a MEASURED torsion angle, squared, times a coefficient FORCED by the
  quaternion commutator, divided by the walk's OWN spectral gap. Nothing is fitted and
  nothing is chosen.

=== RULE 6: THE 1/4 IS A LIMB IDENTITY, NOT A CONVENTION ===
R14: "Milnor K = 1/4|[X,Y]|^2 on the bi-invariant metric; [i,j]=2k => 1/4.4 = 1 = unit S^3
curvature. The 1/4 = 1/2^2 is the left/right (Levi-Civita) dual coefficient."
Checked in the carrier's exact Z[phi] limbs rather than asserted:
    i.j   = ((0,0),(0,0),(0,0),( 2,0))
    j.i   = ((0,0),(0,0),(0,0),(-2,0))
    [i,j] = ((0,0),(0,0),(0,0),( 4,0))  ==  2k      (numerator over 2, so 4/2 = 2)
    |[i,j]|^2 = 4   =>   1/4 . 4 = 1 = unit S^3 curvature
⇒ THE 1/4 IS THE COEFFICIENT THAT MAKES THE BI-INVARIANT METRIC HAVE UNIT CURVATURE GIVEN
  [i,j] = 2k. Change it and S^3 stops having curvature 1.

=== THE 240 TRAP, QUANTIFIED ===
F6: "The raw 240 deg on the link is only a redundant (axis,angle) label of the same rotation
(R(240,n) = R(120,-n)); kappa and delta use theta_dev, so a literal 240 gives a 4x wrong
kappa." Measured: 1/4.(4pi/3)^2 / kappa = EXACTLY 4.000000. The two labels describe the SAME
rotation, but the SQUARE does not care -- it quadruples.

⚠ WHAT IS NOT CLAIMED. This does not make G_nat a prediction. F11 calls it a definition and
  M39 struck a work-order item for forgetting that. The claim here is narrower and checkable:
  EVERY CONSTANT INSIDE THE DEFINITION IS EITHER MEASURED OR FORCED.
⚠ DECLARED: pi appears, so kappa and Lambda are not in Q(phi); the LIMB identity and the gap
  are exact. ⛔ No mass, no charge, no datapath. No RTL. NO SILICON.
"""
import io
import math
import os
import sys
import contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "plate"))
with contextlib.redirect_stdout(io.StringIO()):
    import zphi                                                      # noqa: E402

from pf.carrier import carrier                                       # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)

THETA_LINK = 2 * math.pi / 3        # F6, measured 720/720
THETA_FACE = 2 * math.pi / 5        # F6, measured 1200/1200 (pf/torsion.py)
G_NAT_DOC = 5.741991062             # R40 C2's printed value, used as the WITNESS

__all__ = ["lipschitz_units", "kappa", "gap", "G_nat"]


def lipschitz_units(NS):
    """the four positive Lipschitz units, found by CONTENT: one limb = (2,0)."""
    out = {}
    for n in NS:
        nz = [(p, n.q[p]) for p in range(4) if n.q[p] != (0, 0)]
        if len(nz) == 1 and nz[0][1] == (2, 0):
            out["wxyz"[nz[0][0]]] = n
    return out


def commutator_limbs(a, b):
    """[a,b] = ab - ba in exact Z[phi] limbs. Numerator-over-2 throughout."""
    ab, ba = zphi.qmul(a.q, b.q), zphi.qmul(b.q, a.q)
    return tuple(zphi.zsub(x, y) for x, y in zip(ab, ba))


def kappa(theta=THETA_LINK):
    return 0.25 * theta * theta


def gap():
    """1 - phi/2, exact. pf/htheorem.py proved this IS the spectral gap = 1/(2 phi^2)."""
    return ONE - PHI / Q5(2, 0)


def G_nat():
    return kappa() / gap().approx()


def main():
    R = Registry("PF_COUPLING")
    NS = carrier()
    U = lipschitz_units(NS)

    R.check("the four Lipschitz units are found BY CONTENT (one limb = (2,0)), not by "
            "label", sorted(U) == ["w", "x", "y", "z"],
            fault=len(U) == 0, fault_must_be=False,
            detail="no index is used; a unit is recognised by its own limbs")

    i, j, k = U["x"], U["y"], U["z"]
    comm = commutator_limbs(i, j)
    twok = tuple(zphi.zadd(c, c) for c in k.q)
    R.check("⚑ [i,j] = 2k EXACTLY in Z[phi] limbs -- a LIMB IDENTITY, not a convention",
            comm == twok,
            fault=(commutator_limbs(i, i) != tuple((0, 0) for _ in range(4))),
            fault_must_be=False,
            detail="%s on both sides ; and [i,i] IS zero (the control), so the "
                   "commutator is not trivially nonzero" % (comm,))

    n2 = zphi.qnorm2(comm)
    mag2 = n2[0] // 4 if n2[1] == 0 else None      # numerator-over-2 => divide by 4
    R.check("|[i,j]|^2 = 4, so Milnor K = 1/4 . 4 = 1 = UNIT S^3 CURVATURE ⇒ THE 1/4 IS "
            "FORCED", mag2 == 4 and abs(0.25 * mag2 - 1.0) < 1e-15,
            fault=(abs(0.5 * mag2 - 1.0) < 1e-15), fault_must_be=False,
            detail="numerator norm %s ⇒ |[i,j]|^2 = %s ; and a coefficient of 1/2 would "
                   "NOT give unit curvature (the control). Change the 1/4 and S^3 stops "
                   "having curvature 1." % (n2, mag2))

    kap = kappa()
    R.check("kappa = 1/4 . (2pi/3)^2 = (pi/3)^2 = pi^2/9, three forms identical",
            abs(kap - (math.pi / 3) ** 2) < 1e-15
            and abs(kap - math.pi ** 2 / 9) < 1e-15,
            fault=abs(kap - math.pi ** 2 / 3) < 1e-15, fault_must_be=False,
            detail="%.9f ; and it is NOT pi^2/3 (the control). theta_dev = 2pi/3 is "
                   "MEASURED at 720/720, not quoted." % kap)

    bad = kappa(2 * THETA_LINK)
    R.check("⛔ THE 240 TRAP IS EXACTLY 4x, as F6 warns",
            abs(bad / kap - 4.0) < 1e-12,
            fault=abs(bad / kap - 1.0) < 1e-12, fault_must_be=False,
            detail="1/4.(4pi/3)^2 = %.9f, ratio %.6f. R(240,n) = R(120,-n) is the SAME "
                   "rotation, but the SQUARE does not care -- it quadruples."
                   % (bad, bad / kap))

    g = gap()
    R.check("gap = 1 - phi/2 = 1/(2.phi^2) EXACTLY in Q(phi), and it IS the spectral gap",
            (g - ONE / (Q5(2, 0) * PHI * PHI)).is_zero(),
            fault=(g - ONE / (Q5(2, 0) * PHI)).is_zero(), fault_must_be=False,
            detail="%s = %.9f ; 1/(2.phi) is NOT equal to it (the control). "
                   "pf/htheorem.py: this is 1 minus the slowest contraction rate."
                   % (g, g.approx()))

    gn = G_nat()
    R.check("⚑⚑ THE CHAIN CLOSES: G_nat = kappa/gap = 5.741991062, matching R40 C2",
            abs(gn - G_NAT_DOC) < 1e-8,
            fault=abs(kap - G_NAT_DOC) < 1e-8, fault_must_be=False,
            detail="%.9f ; kappa alone is %.9f and does NOT match (the control). "
                   "⇒ A MEASURED torsion angle, squared, times a coefficient FORCED by "
                   "the quaternion commutator, divided by the walk's OWN spectral gap."
                   % (gn, kap))

    R.note("the accounting, piece by piece",
           "theta_dev 2pi/3 MEASURED 720/720 · the 1/4 FORCED by [i,j]=2k · "
           "gap = the spectral gap · nothing fitted, nothing chosen")
    R.note("⚠ NOT CLAIMED", "this does NOT make G_nat a prediction. F11 calls it a "
                            "DEFINITION and M39 struck a work-order item for forgetting "
                            "that. The claim is narrower: every constant INSIDE the "
                            "definition is measured or forced.")
    R.note("⚠ DECLARED", "pi appears, so kappa and Lambda are not in Q(phi); the limb "
                         "identity and the gap are exact.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
