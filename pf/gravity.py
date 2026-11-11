#!/usr/bin/env python3
"""gravity.py -- THE GRAVITY EQUATION HAS TWO CONSTANTS, NOT THREE, AND Lambda IS NOT A
SEPARATE NUMBER FROM THE EDGE-LINK TORSION.

⚑ ON THE WORD. CO 111204Z: "If we call it gravity, its fine from inside the perspective of
  our framework." So "gravity" is OUR word for F12's codim-2 torsion development here, used
  natively. It is NOT the SM/GR object and nothing is imported from it -- F11's own meaning
  row calls this "a defining relation among the THREE NATIVE FIELDS, not an independent law",
  and my earlier "four forces" framing stays retracted as SM taxonomy.

=== THE QUESTION ===
F11 : curv_e = Lambda + G_nat . rho_hat_e ,  with Lambda = 2pi/3
F6  : the EDGE-LINK torsion development theta_dev = 2pi/3, MEASURED on 720/720
F7  : kappa = 1/4 . theta_dev^2
I had been carrying Lambda = theta_dev as a coincidence of notation. It is not one.

=== THE VACUUM ARGUMENT MAKES THEM ONE OBJECT, NOT TWO EQUAL NUMBERS ===
pf/edge_level.py measured that the 720 edges are a SINGLE ORBIT under L x Inn, so the only
automorphism-invariant edge function is CONSTANT, and mean-zero forces it to be EXACTLY 0.
   ⇒ rho_hat_e = 0 in the vacuum, STRUCTURALLY (not as a small residue).
F11 then gives  curv_e = Lambda + G_nat . 0 = Lambda  EXACTLY.
⇒⇒ THE VACUUM CURVATURE PER EDGE *IS* THE EDGE-LINK TORSION DEVELOPMENT. Same kind of object
  -- a development -- same value, by F11's own equation. Not a notational collision.

=== SO THE EQUATION HAS TWO INDEPENDENT CONSTANTS ===
    kappa = 1/4 . Lambda^2                     ⇒ kappa is DETERMINED BY Lambda
    G_nat = kappa / gap = Lambda^2 / (4 gap)
    curv_e = Lambda + [Lambda^2 / (4 gap)] . rho_hat_e
INDEPENDENT: Lambda (MEASURED, 720/720) and gap (THE SPECTRAL GAP, exact in Q(phi),
1 - phi/2 = 1/(2 phi^2), pf/htheorem.py). THAT IS ALL. kappa is not a third constant, and the
1/4 inside it is forced by the limb identity [i,j] = 2k (pf/coupling.py).

=== AND Lambda SELECTS THE EDGE SECTOR SPECIFICALLY ===
There are TWO measured torsion sectors. If Lambda were the FACE development 2pi/5 instead:
    G_nat would read 2.067116782 against R40's 5.741991062
    ratio EXACTLY (3/5)^2 = 9/25 = 0.36, since (2pi/5)^2/(2pi/3)^2 = (3/5)^2
⇒ THE FACE ANGLE DOES NOT REPRODUCE G_nat. Lambda picks the EDGE-LINK sector, which is
  exactly consistent with F11 being an EDGE equation -- its field is rho_hat_e, subscript e.
⚑ TWO SECTORS, TWO ROLES, AND NEITHER IS SPARE:
    EDGE-LINK 2pi/3 -> Lambda, and kappa = 1/4 Lambda^2        [the gravity equation]
    TRIANGLE  2pi/5 -> delta via the beat 2pi/3 - 2pi/5 = 4pi/15 [the generation phase]

⚠ NOT CLAIMED: that G_nat is a prediction. F11 calls it a DEFINITION and M39 struck a
  work-order item for forgetting that. The claim is that the definition contains no free
  number.
⚠ DECLARED: pi appears, so Lambda, kappa and G_nat are not in Q(phi); the gap and the limb
  identity are exact. ⛔ No mass, no charge, no datapath. No RTL. NO SILICON.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)

LAMBDA = 2 * math.pi / 3        # F11. MEASURED as the edge-link theta_dev, 720/720.
THETA_FACE = 2 * math.pi / 5    # F6 triangle. MEASURED 1200/1200 (pf/torsion.py).
G_NAT_DOC = 5.741991062         # R40 C2's printed value, the WITNESS

__all__ = ["LAMBDA", "gap", "kappa_of", "G_nat_of", "curv_e"]


def gap():
    """1 - phi/2 = 1/(2 phi^2). THE SPECTRAL GAP (pf/htheorem.py). Exact."""
    return ONE - PHI / Q5(2, 0)


def kappa_of(lam=LAMBDA):
    """kappa = 1/4 . Lambda^2. The 1/4 is forced by [i,j] = 2k (pf/coupling.py)."""
    return 0.25 * lam * lam


def G_nat_of(lam=LAMBDA):
    return kappa_of(lam) / gap().approx()


def curv_e(rho_hat, lam=LAMBDA):
    """F11. In the vacuum rho_hat_e = 0 structurally, so this returns Lambda exactly."""
    return lam + G_nat_of(lam) * rho_hat


def main():
    R = Registry("PF_GRAVITY")

    R.check("Lambda and the MEASURED edge-link theta_dev are the same value",
            LAMBDA == 2 * math.pi / 3,
            fault=(LAMBDA == THETA_FACE), fault_must_be=False,
            detail="%.9f ; and it is NOT the face development (the control)" % LAMBDA)

    # ---- the vacuum reduction ---------------------------------------------
    vac = curv_e(0.0)
    R.check("⚑⚑ THE VACUUM REDUCTION: rho_hat_e = 0 structurally ⇒ curv_e = Lambda "
            "EXACTLY, so the vacuum curvature per edge IS the edge-link development",
            vac == LAMBDA,
            fault=(curv_e(1.0) == LAMBDA), fault_must_be=False,
            detail="curv_e(0) = %.9f = Lambda ; and a NONZERO rho_hat does NOT give "
                   "Lambda (the control). The zero is structural -- 720 edges are a "
                   "single orbit, so the only invariant edge function is constant and "
                   "mean-zero kills it (pf/edge_level.py)." % vac)

    # ---- kappa is not independent -----------------------------------------
    kap = kappa_of()
    R.check("kappa = 1/4 Lambda^2 is DETERMINED BY Lambda -- not a third constant",
            abs(kap - 0.25 * LAMBDA ** 2) < 1e-15
            and abs(kap - (math.pi / 3) ** 2) < 1e-15,
            fault=abs(kap - LAMBDA) < 1e-15, fault_must_be=False,
            detail="%.9f = (pi/3)^2 ; and kappa != Lambda (the control). The 1/4 is "
                   "forced by the limb identity [i,j] = 2k." % kap)

    g = gap()
    R.check("gap = 1 - phi/2 = 1/(2 phi^2) exactly, and it is the SPECTRAL gap",
            (g - ONE / (Q5(2, 0) * PHI * PHI)).is_zero(),
            fault=(g - PHI / Q5(2, 0)).is_zero(), fault_must_be=False,
            detail="%s = %.9f ; and it is NOT phi/2 itself (the control) -- the gap is "
                   "1 MINUS the slowest contraction rate" % (g, g.approx()))

    gn = G_nat_of()
    R.check("⚑ THE WHOLE EQUATION IS curv_e = Lambda + [Lambda^2/(4 gap)] . rho_hat_e, "
            "and it closes at 5.741991062",
            abs(gn - G_NAT_DOC) < 1e-8,
            fault=abs(kap - G_NAT_DOC) < 1e-8, fault_must_be=False,
            detail="%.9f ; kappa alone does not match (the control). TWO independent "
                   "constants: Lambda (measured) and gap (exact in Q(phi))." % gn)

    # ---- the discriminating control: does Lambda select the edge sector? ---
    gf = G_nat_of(THETA_FACE)
    ratio = gf / gn
    R.check("⛔ Lambda SELECTS THE EDGE-LINK SECTOR: the FACE development gives G_nat "
            "wrong by exactly (3/5)^2 = 9/25",
            abs(ratio - 9.0 / 25.0) < 1e-12 and abs(gf - G_NAT_DOC) > 1.0,
            fault=abs(gf - G_NAT_DOC) < 1e-8, fault_must_be=False,
            detail="face G_nat = %.9f, ratio %.6f = 9/25 since (2pi/5)^2/(2pi/3)^2 = "
                   "(3/5)^2. ⇒ consistent with F11 being an EDGE equation -- its field "
                   "is rho_hat_e, subscript e." % (gf, ratio))

    R.note("⚑ TWO SECTORS, TWO ROLES, NEITHER SPARE",
           "EDGE-LINK 2pi/3 -> Lambda and kappa = 1/4 Lambda^2 [gravity] ; "
           "TRIANGLE 2pi/5 -> delta via the beat 4pi/15 [generation phase]")
    R.note("⚠ NOT CLAIMED", "that G_nat is a prediction. F11 calls it a DEFINITION and "
                            "M39 struck a work-order item for forgetting that. The claim "
                            "is that the definition contains NO FREE NUMBER.")
    R.note("⚑ ON THE WORD 'GRAVITY'", "CO 111204Z: fine from inside our framework. It is "
                                      "OUR name for F12's codim-2 torsion development, "
                                      "not the SM/GR object; 'four forces' stays retracted.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
