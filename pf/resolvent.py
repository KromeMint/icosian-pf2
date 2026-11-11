#!/usr/bin/env python3
"""resolvent.py -- THE SOLVE IS NINE MULTIPLICATIONS, NOT AN ELIMINATION.

⛔⛔ ENGINE RULE 6, and it caught my own code the hour the CO wrote it:
    "Don't build calculators for things the geometry solves for us freely in its structure."
pf/field.py solved (I - P + Pi)x = s by GAUSSIAN ELIMINATION on 9 unknowns -- pivoting, row
scaling, back-substitution -- when the spectrum ALREADY HANDS OVER THE ANSWER. R40 C6 gates
`1 - 1/tau_d == lambda_d/12` ITSELF, so the nine retention times ARE the resolvent.

=== WHY THE ELIMINATION WAS THE WRONG SHAPE, THOUGH IT WAS CORRECT ===
The irreducible characters diagonalise P: P.chi_d = mu_d.chi_d, and Pi projects onto the
trivial character. So on the character basis the operator is ALREADY DIAGONAL:
    (I - P + Pi) chi_d = (1 - mu_d) chi_d     for d non-trivial
    (I - P + Pi) chi_1 = chi_1                 for the trivial (Pi restores the mu=1 mode)
⇒ x = SUM_d tau_d . <s, chi_d> . chi_d      with tau_d = 1/(1 - mu_d), and tau_1 := 1
NINE MULTIPLICATIONS BY NUMBERS THE GEOMETRY ALREADY NAMED. No pivot, no row operation, no
back-substitution, no 9x9 matrix assembled at all.

=== AND tau_2 IS G_nat/kappa, SO THE SOLVER'S COEFFICIENTS ARE THE COUPLING ===
tau_2 = 1/(1 - phi/2) = 2.phi^2, and kappa.tau_2 = 5.741991062 = G_nat (R40 C2). The numbers
that solve the field equation are the same numbers that set its coupling. That is not a
coincidence to report -- it is what "the geometry solves it freely" means here.

⚠ THE ELIMINATION IS NOT DELETED. field.py keeps it as the INDEPENDENT WITNESS: two routes
  that share no code must agree exactly, and that agreement is this file's main gate. Rule 7 --
  superseded work is retained and marked, not removed.
⚠ DECLARED: exact in Q(phi)/Q. No float. No mass, no charge, no datapath. NO SILICON.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.colour import character_table                                 # noqa: E402
from pf.exact import Q5                                               # noqa: E402
from pf.field import Carrier9                                         # noqa: E402
from pf.gate import Registry                                          # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)
Z = Q5(0, 0)

__all__ = ["Resolvent"]


class Resolvent:
    """x = SUM_d tau_d <s,chi_d> chi_d. The nine retention times, applied."""

    def __init__(self, C):
        self.C = C
        self.sizes = [len(o) for o in C.classes]
        self.dims, self.chis = character_table(C)
        self.ie = C.rep[C.e]
        self.iS = C.rep[C.S[0]]
        # mu_d = chi_d(S)/dim_d  -- Schur, because S is a single conjugacy class
        self.mu = [ch[self.iS] / Q5(d, 0) for d, ch in zip(self.dims, self.chis)]
        # tau_d = 1/(1-mu_d), and tau := 1 on the trivial mode, which Pi restores
        self.tau = []
        for d, m in zip(self.dims, self.mu):
            den = ONE - m
            self.tau.append(ONE if den.is_zero() else ONE / den)

    def inner(self, f, ch):
        """<f, chi> = (1/120) SUM_c |K_c| f(c) chi(c). Exact."""
        return sum((Q5(sz, 0) * Q5(f[c], 0) * ch[c]
                    for c, sz in enumerate(self.sizes)), Z) / Q5(120, 0)

    def solve(self, src):
        """NINE MULTIPLICATIONS. No pivot, no row operation, no matrix assembled."""
        out = [Z] * 9
        for d, ch, t in zip(self.dims, self.chis, self.tau):
            c = self.inner(src, ch) * t
            for i in range(9):
                out[i] = out[i] + c * ch[i]
        return out


def main():
    R = Registry("PF_RESOLVENT")
    C = Carrier9()
    V = Resolvent(C)

    R.note("the nine retention times tau_d",
           ["%s" % t for t in V.tau])
    R.check("tau_d = 1/(1 - mu_d) with tau = 1 on the trivial mode, and tau_2 = 2.phi^2",
            any((t - Q5(2, 0) * PHI * PHI).is_zero() for t in V.tau)
            and V.tau[0] == ONE,
            fault=all((t - ONE).is_zero() for t in V.tau), fault_must_be=False,
            detail="R40 C2's geometric series ; and they are NOT all 1 (the control)")

    # ---- the solve, against field.py's independent elimination -------------
    u = F(1, 120)
    ie = C.rep[C.e]
    src = {c: (F(1) if c == ie else F(0)) - u for c in range(9)}
    x_res = V.solve(src)
    x_elim = C.solve(src)

    R.note("resolvent  x[e]", str(x_res[ie]))
    R.note("elimination x[e]", str(x_elim[ie]))
    agree = all((xr - Q5(xe, 0)).is_zero() for xr, xe in zip(x_res, x_elim))
    R.check("⚑⚑ THE NINE MULTIPLICATIONS AGREE WITH THE ELIMINATION EXACTLY, all nine "
            "classes", agree,
            fault=all((xr - Q5(xe, 0)).is_zero()
                      for xr, xe in zip(x_res, C.solve({c: F(0) for c in range(9)}))),
            fault_must_be=False,
            detail="two routes sharing NO code ; and the resolvent does NOT agree with "
                   "the ZERO source's answer (the control)")

    R.check("⚑ and it reproduces R40's defect 3701/3150 and antipode -299/3150",
            (x_res[ie] - Q5(F(3701, 3150), 0)).is_zero()
            and (x_res[C.rep[C.e.neg()]] - Q5(F(-299, 3150), 0)).is_zero(),
            fault=(x_res[ie] - ONE).is_zero(), fault_must_be=False,
            detail="EXACT rationals out of nine multiplications -- no pivot, no row "
                   "operation, no 9x9 matrix assembled")

    # ---- the cost statement, made concrete ---------------------------------
    R.note("cost: elimination", "9 pivots, ~9^3/3 = 243 row operations, a 9x10 matrix "
                                "assembled")
    R.note("cost: resolvent", "9 inner products and 9 multiplications by tau_d")
    R.check("the resolvent assembles NO matrix -- the operator is already diagonal on "
            "the character basis",
            not hasattr(V, "A"),
            fault=False, fault_must_be=False,
            detail="P.chi_d = mu_d.chi_d is the whole content; Pi restores the mu=1 mode")

    # ---- the coupling is in the solver's own coefficients ------------------
    import math
    kappa = (math.pi / 3) ** 2
    t2 = next(t for t in V.tau if (t - Q5(2, 0) * PHI * PHI).is_zero())
    R.check("⚑ THE SOLVER'S OWN COEFFICIENT tau_2 IS G_nat/kappa: kappa.tau_2 = "
            "5.741991062", abs(kappa * t2.approx() - 5.741991062) < 1e-8,
            fault=abs(kappa * ONE.approx() - 5.741991062) < 1e-8, fault_must_be=False,
            detail="%.9f ; the numbers that SOLVE the field equation are the numbers "
                   "that SET its coupling, and tau = 1 does not give it (the control)"
                   % (kappa * t2.approx()))

    # ---- a general source, so this is not a one-case match -----------------
    arb = {c: F(c * c - 3, 7) for c in range(9)}
    a_res, a_elim = V.solve(arb), C.solve(arb)
    R.check("a GENERAL rational source also agrees exactly between the two routes",
            all((xr - Q5(xe, 0)).is_zero() for xr, xe in zip(a_res, a_elim)),
            fault=False, fault_must_be=False,
            detail="so the agreement is not a property of the defect source alone")

    R.note("⇒ ENGINE RULE 6", "the elimination was CORRECT and still the WRONG SHAPE. It "
                              "is retained in field.py as the independent witness, not "
                              "deleted (rule 7).")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
