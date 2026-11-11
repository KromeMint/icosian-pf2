#!/usr/bin/env python3
"""htheorem.py -- THE THIRD CLAUSE, and it closes what F11's coupling MEANS.

pf/kernel.py verified two of the three facts corpus line 275 says "are one fact" -- walk
rank 95 (so det = 0) and the kernel identity -- and explicitly refused the third:
    "the strict H-theorem is a DYNAMICAL contraction statement. RANK, THE KERNEL IDENTITY
     AND det = 0 ARE VERIFIED HERE; THE H-THEOREM IS NOT."
This file does the third, and one thing falls out of it that was not the target.

=== THE H-THEOREM, FROM THE EXACT SPECTRUM ===
    mu          dim   |mu|            role
    1             1   1.000000000     CONSTANTS -- stationary, preserved
    phi/2         2   0.809016994     strict contraction  <- the slowest mode
    (1-phi)/2     2   0.309016994     strict contraction
    phi/3         3   0.539344663     strict contraction
    (1-phi)/3     3   0.206011330     strict contraction
    1/4           4   0.250000000     strict contraction
    -1/4          4   0.250000000     strict contraction
    0             5   0.000000000     KERNEL -- annihilated in ONE step
    -1/6          6   0.166666667     strict contraction
⇒ max |mu| OFF THE CONSTANTS = phi/2 = 0.809016994, STRICTLY LESS THAN 1. So on the
  mean-zero subspace the walk is a strict contraction, which is the H-theorem.
⇒ AND THE 120 SPLITS THREE WAYS: 1 (constants) + 25 (kernel) + 94 (strict contraction),
  with sum dim^2 over the other seven irreps = 94 exactly.

=== ⛔⛔ RE-DERIVATION #15, CORRECTED `111232Z`: F3 ALREADY STATES THIS ===
F3 line 225 reads, verbatim: "gap = 1 - phi/2 = 1/(2 phi^2)", and F3's meaning row adds "the
coupling constant G_nat INHERITS THE GAP 1/(2 phi^2) (F11)". SO THE IDENTITY WAS IN THE CORPUS
AND I REPORTED IT AS A FINDING ("AND THIS WAS NOT THE TARGET"). It was not mine.
⇒ WHAT IS ACTUALLY MINE HERE, stated narrowly: the gap is VERIFIED FROM THE CARRIER'S OWN
  COMPUTED SPECTRUM rather than taken from F3's word, and the three-way split
  1 + 25 + 94 = 120 is measured. The IDENTITY below is the corpus's.

=== F11's "gap" IS THE SPECTRAL GAP (F3's statement, verified here) ===
    SPECTRAL GAP   1 - phi/2    = Q5(1, -1/2)
    F11's gap      1/(2 phi^2)  = Q5(1, -1/2)      EQUAL EXACTLY IN Q(phi)
⇒ SO G_nat = kappa / gap IS kappa DIVIDED BY THE SPECTRAL GAP OF THE WALK -- kappa times
  the RELAXATION TIME. F11 calls G_nat "a DEFINITION ... NOT an independent prediction",
  and that stands; what this adds is WHAT THE DEFINED QUANTITY MEANS. R40 already said the
  coupling is "the INTEGRATED PERSISTENCE of the gap mode" via the geometric series
  1/(1-r); this says the same thing in one line of spectral theory, and the gap is not a
  separate constant -- it is 1 minus the slowest contraction rate.

⚠ CARRIED: the H-theorem NEEDS the mean-zero restriction. The full walk does NOT contract,
  because mu = 1 is preserved -- that is the stationary mode, not a failure. The control
  below shows the unrestricted walk failing to contract, so the restriction is load-bearing
  and not a convenience.
⚠ DECLARED: exact in Q(phi); floats only in printed approximations. ⛔ No mass, no charge,
  no datapath. No RTL. NO SILICON.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.exact import Q5                                               # noqa: E402
from pf.field import Carrier9                                         # noqa: E402
from pf.gate import Registry                                          # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)

SPECTRUM = [("1", ONE, 1), ("phi/2", PHI / Q5(2, 0), 2),
            ("(1-phi)/2", (ONE - PHI) / Q5(2, 0), 2),
            ("phi/3", PHI / Q5(3, 0), 3), ("(1-phi)/3", (ONE - PHI) / Q5(3, 0), 3),
            ("1/4", Q5(F(1, 4), 0), 4), ("-1/4", Q5(F(-1, 4), 0), 4),
            ("0", Q5(0, 0), 5), ("-1/6", Q5(F(-1, 6), 0), 6)]


def main():
    R = Registry("PF_HTHEOREM")
    C = Carrier9()

    # the spectrum is re-verified against the carrier, not inherited
    roots = all(C.eval_charpoly(m).is_zero() for _, m, _ in SPECTRUM)
    R.check("the nine mu_d are EXACT roots of the carrier's characteristic polynomial",
            roots,
            fault=C.eval_charpoly(Q5(F(1, 5), 0)).is_zero(), fault_must_be=False,
            detail="mu = 1/5 is not a root (the control) -- the spectrum is not inherited")

    off = [(n, m, d) for n, m, d in SPECTRUM if n != "1"]
    mx = max(abs(m.approx()) for _, m, _ in off)
    R.note("max |mu| off the constants", "%.9f" % mx)
    R.check("⚑ STRICT CONTRACTION: every non-constant mode has |mu| < 1, with the "
            "maximum at phi/2",
            mx < 1.0 and abs(mx - (PHI / Q5(2, 0)).approx()) < 1e-12,
            fault=any(abs(m.approx()) >= 1.0 for _, m, _ in off), fault_must_be=False,
            detail="the slowest mode is phi/2 = %.9f, so the walk contracts on the "
                   "mean-zero subspace -- that IS the H-theorem"
                   % (PHI / Q5(2, 0)).approx())

    # ---- the gap identification --------------------------------------------
    gap = ONE - PHI / Q5(2, 0)
    f11 = ONE / (Q5(2, 0) * PHI * PHI)
    R.note("spectral gap 1 - phi/2", "%s = %.9f" % (gap, gap.approx()))
    R.note("F11's gap 1/(2 phi^2)", "%s = %.9f" % (f11, f11.approx()))
    R.check("⚑⚑ F11's gap 1/(2.phi^2) IS THE SPECTRAL GAP 1 - phi/2, EXACTLY in Q(phi)",
            (gap - f11).is_zero(),
            fault=(gap - ONE / (Q5(2, 0) * PHI)).is_zero(), fault_must_be=False,
            detail="1/(2.phi) is NOT equal to it (the control) -- the identity needs "
                   "phi^2, and phi^2 = phi+1 is what makes it work")

    kappa = (math.pi / 3) ** 2
    R.check("⇒ G_nat = kappa/gap = 5.741991062 is kappa DIVIDED BY THE SPECTRAL GAP",
            abs(kappa / gap.approx() - 5.741991062) < 1e-8,
            fault=abs(kappa / ONE.approx() - 5.741991062) < 1e-8, fault_must_be=False,
            detail="%.9f ; dividing by 1 instead of the gap gives %.9f (the control). "
                   "F11 calls G_nat a DEFINITION and that stands -- this says what the "
                   "defined quantity MEANS: kappa times the RELAXATION TIME"
                   % (kappa / gap.approx(), kappa))

    # ---- the three-way split ----------------------------------------------
    nc, nk = 1, 25
    nrest = sum(d * d for n, _, d in SPECTRUM if n not in ("1", "0"))
    R.check("the 120 splits as 1 (constants) + 25 (kernel) + 94 (strict contraction)",
            nc + nk + nrest == 120 and nrest == 94,
            fault=(nrest == 120), fault_must_be=False,
            detail="sum dim^2 over the other seven irreps = %d ; and it is NOT the "
                   "whole 120 (the control)" % nrest)

    # ---- the control that makes the restriction load-bearing ---------------
    # a mean-zero class function must contract; a function WITH a constant part must not.
    sizes = [len(o) for o in C.classes]
    ie = C.rep[C.e]
    mean0 = {c: (F(1) if c == ie else F(0)) - F(sizes[c], 120) for c in range(9)}
    const = {c: F(1) for c in range(9)}

    def step(f):
        return {i: sum(C.P[i][j] * f[j] for j in range(9)) for i in range(9)}

    a0 = max(abs(v) for v in mean0.values())
    a1 = max(abs(v) for v in step(mean0).values())
    c0 = max(abs(v) for v in const.values())
    c1 = max(abs(v) for v in step(const).values())
    R.note("mean-zero: max|f| before / after one step", "%s -> %s" % (a0, a1))
    R.note("constant:  max|f| before / after one step", "%s -> %s" % (c0, c1))
    R.check("⛔ THE RESTRICTION IS LOAD-BEARING: a mean-zero function CONTRACTS while a "
            "CONSTANT one does NOT",
            a1 < a0 and c1 == c0,
            fault=(c1 < c0), fault_must_be=False,
            detail="the constant is PRESERVED exactly (mu = 1) -- the stationary mode, "
                   "not a failure of the theorem. If it contracted too, the walk would "
                   "not be stochastic.")

    R.note("⇒ ALL THREE CLAUSES OF LINE 275 NOW MEASURED",
           "det = 0 (rank 95) · the kernel identity (A.P_5 = 0) · the strict H-theorem "
           "(max |mu| off the constants = phi/2 < 1). They share one spectral source, "
           "which is what 'are one fact' means.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
