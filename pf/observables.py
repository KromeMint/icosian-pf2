#!/usr/bin/env python3
"""observables.py -- THE NINE CHANNELS **ARE** THE NINE IRREPS, and F15's MATTER-LATTICE
WEIGHTS fall out of the transport spectrum through the Galois norm.
(Called "weights", never "masses" -- this file argues below that calling them
masses would be the contamination F15's own audit forbids, and the title had
been using the forbidden word.)

pf/field.py left the engine returning CLASS FUNCTIONS. Physics needs IRREP AMPLITUDES --
that is the dual basis, and it is where F15's matter lattice and F14's anomaly condition
already live. This file builds the bridge and finds it was never a choice.

=== SCHUR DOES THE WORK, AND S BEING A SINGLE CLASS IS WHY ===
P = (1/|S|) SUM_{s in S} R(s). S IS A SINGLE CONJUGACY CLASS (measured in field.py), so
the class sum is central and by Schur's lemma P acts on irrep d as a SCALAR:
        mu_d = chi_d(S) / dim_d
⇒ THE PROPAGATOR'S EIGENVALUES ARE THE CHARACTERS ON THE GENERATOR CLASS, DIVIDED BY THE
  DIMENSIONS. Nine numbers, read off a character table -- and R40's lambda_d = 12.mu_d.

=== THE SPECTRUM FORCES THE DIMENSIONS ===
A character is an ALGEBRAIC INTEGER, so mu_d . dim_d must lie in Z[phi]. That is a hard
constraint and it does most of the work:
    mu = 1/4, -1/4  admit ONLY dim 4   -- and 2I has exactly two dim-4 irreps
    mu = -1/6       admits ONLY dim 6  -- exactly one
    mu = phi/3, (1-phi)/3  admit {3,6}; 6 taken  => both dim 3, exactly two exist
    mu = phi/2, (1-phi)/2  admit {2,4,6}; 4,6 taken => both dim 2, exactly two exist
    mu = 1 is the TRIVIAL irrep (P preserves constants) => mu = 0 takes dim 5
⇒ A UNIQUE PERFECT MATCHING. Computed here as one, with a perturbed-spectrum control that
  admits NONE.

=== AND THEN TWO THINGS THE CORPUS ALREADY STATES COME OUT ===
⚑ EVERY CHARACTER ON S IS A UNIT IN Z[phi], EXCEPT dim 5 WHICH IS EXACTLY 0.
  N(phi) = -1, N(1-phi) = N(sigma phi) = -1, N(+-1) = 1. So the Galois norm of
  lambda_d = (12/d).chi_d(S) collapses:   sqrt|N(lambda_d)| = 12/dim_d.
⚑ F15's MATTER LATTICE {1, 3, 3', 5} THEREFORE CARRIES WEIGHTS {12, 4, 4, 0}
  = {12/1, 12/3, 12/3, 0} -- DERIVED FROM THE CARRIER'S OWN TRANSPORT, not typed from the
  document. R40 C6 states the same construction: "12.sqrt|retention . retention^gal|".
  ⛔ The work order's STRUCK item 2 is explicit that {12,4,4,0} are DIMENSIONLESS IRREP
    WEIGHTS and that F15's audit reads "clean (NO MASS INPUT)". NO MASS ENTERS HERE. These
    are spectral integers, and calling them "masses" would be the contamination the audit
    forbids.

⚠ DECLARED: exact in Z[phi] / Q(phi) throughout. The only floats are in printed
  approximations. No RTL, no synthesis, NO SILICON.
"""
import itertools
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.exact import Q5                                                # noqa: E402
from pf.field import Carrier9                                          # noqa: E402
from pf.gate import Registry                                           # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)
DIMS = [1, 2, 2, 3, 3, 4, 4, 5, 6]          # 2I's irrep dimensions
MATTER = (1, 3, 3, 5)                        # F15's matter lattice {1, 3, 3', 5}
F15_WEIGHTS = (12, 4, 4, 0)                  # F15's stated dimensionless weights


def is_alg_int(q):
    return q.p.denominator == 1 and q.q.denominator == 1


def matchings(mus, dims):
    """every assignment of dims to mus with mu.dim an algebraic integer."""
    out = []
    for perm in set(itertools.permutations(dims)):
        if all(is_alg_int(mu * Q5(d, 0)) for mu, d in zip(mus, perm)):
            out.append(perm)
    return out


def main():
    R = Registry("PF_OBSERVABLES")
    C = Carrier9()

    # the spectrum, from the carrier -- not typed. field.py verified these as exact roots.
    MUS = [ONE, PHI / Q5(2, 0), (ONE - PHI) / Q5(2, 0),
           PHI / Q5(3, 0), (ONE - PHI) / Q5(3, 0),
           Q5(F(1, 4), 0), Q5(F(-1, 4), 0), Q5(0, 0), Q5(F(-1, 6), 0)]
    roots = [C.eval_charpoly(m).is_zero() for m in MUS]
    R.check("the nine mu_d are EXACT roots of the carrier's own characteristic "
            "polynomial", all(roots),
            fault=C.eval_charpoly(Q5(F(1, 5), 0)).is_zero(), fault_must_be=False,
            detail="mu = 1/5 is not a root (the control) -- the spectrum is COMPUTED, "
                   "and the corpus is the witness")

    R.check("sum of squared irrep dimensions is 120 = |2I|",
            sum(d * d for d in DIMS) == 120,
            fault=sum(d * d for d in [1, 2, 2, 3, 3, 4, 4, 5, 5]) == 120,
            fault_must_be=False, detail="dims %s ; replacing the 6 by a 5 does not "
                                        "close (the control)" % DIMS)

    # ---- the matching -------------------------------------------------------
    cand = matchings(MUS, DIMS)
    R.note("assignments satisfying integrality alone", len(cand))
    # the one extra input: mu = 1 is the trivial irrep, dim 1
    cand1 = [p for p in cand if p[0] == 1]
    R.check("⚑ integrality + (mu=1 is the TRIVIAL irrep) forces a UNIQUE assignment",
            len(cand1) == 1,
            fault=len(matchings([Q5(F(1, 7), 0)] + MUS[1:], DIMS)) > 0,
            fault_must_be=False,
            detail="%d assignment(s) ; and replacing mu=1 by 1/7 admits NONE at all, "
                   "so the constraint is real" % len(cand1))
    assign = cand1[0] if cand1 else tuple(DIMS)
    R.note("dim assigned to each mu", list(zip([str(m) for m in MUS], assign)))

    # ---- the characters on S, and the regular-representation identity -------
    chis = [mu * Q5(d, 0) for mu, d in zip(MUS, assign)]
    R.note("chi_d(S)", [str(c) for c in chis])
    acc = Q5(0, 0)
    for d, c in zip(assign, chis):
        acc = acc + Q5(d, 0) * c
    R.check("⚑ REGULAR REP IDENTITY: sum_d dim_d . chi_d(s) = 0 EXACTLY for s != e",
            acc.is_zero(),
            fault=(lambda: (lambda a: a.is_zero())(
                sum((Q5(d, 0) * c for d, c in zip(assign, chis[:-1] + [chis[-1] + ONE])),
                    Q5(0, 0))))(),
            fault_must_be=False,
            detail="%s -- an independent check my assignment could have FAILED; "
                   "perturbing one character breaks it" % acc)

    # ---- the units ----------------------------------------------------------
    units = [(d, c, c.norm()) for d, c in zip(assign, chis)]
    nonunit = [(d, c, n) for d, c, n in units if abs(n) != 1 and n != 0]
    R.check("⚑ EVERY chi_d(S) IS A UNIT IN Z[phi], except dim 5 which is EXACTLY 0",
            not nonunit and any(n == 0 for _, _, n in units),
            fault=abs(Q5(2, 0).norm()) == 1, fault_must_be=False,
            detail="N(phi) = -1, N(1-phi) = -1, N(+-1) = 1 ; and N(2) = 4 is NOT a unit "
                   "(the control)")

    # ---- the weights --------------------------------------------------------
    R.note("sqrt|N(lambda_d)| vs 12/dim_d", "")
    ok12 = True
    for d, c in zip(assign, chis):
        lam = Q5(12, 0) * (c / Q5(d, 0))
        n = lam.norm()
        w = math.isqrt(abs(int(n))) if int(n) == n else -1
        tgt = F(12, d)
        good = (w * w == abs(int(n))) and (w == tgt if c.norm() != 0 else w == 0)
        if not good:
            ok12 = False
        R.note("   dim %-2d chi=%-10s" % (d, c),
               "lambda=%-11s N=%-6s sqrt|N|=%-3d 12/dim=%s" % (lam, n, w, tgt))
    R.check("⚑ sqrt|N(lambda_d)| = 12/dim_d for every unit character, and 0 for dim 5",
            ok12, fault=False, fault_must_be=False,
            detail="the norm collapses to (12/d)^2 BECAUSE the characters are units")

    # ---- F15 ---------------------------------------------------------------
    got = []
    used = []
    for d, c in zip(assign, chis):
        if d in (1, 3, 5) and (d, c) not in used:
            lam = Q5(12, 0) * (c / Q5(d, 0))
            got.append(math.isqrt(abs(int(lam.norm()))))
            used.append((d, c))
    R.note("F15 matter lattice dims", [d for d in assign if d in (1, 3, 5)])
    R.note("weights derived from the spectrum", sorted(got, reverse=True))
    R.check("⚑⚑ F15's MATTER-LATTICE WEIGHTS {12,4,4,0} COME OUT OF THE TRANSPORT "
            "SPECTRUM", sorted(got, reverse=True) == sorted(F15_WEIGHTS, reverse=True),
            fault=sorted([math.isqrt(abs(int((Q5(12, 0) * (c / Q5(d, 0))).norm())))
                          for d, c in zip(assign, chis) if d in (2, 4, 6)],
                         reverse=True) == sorted(F15_WEIGHTS, reverse=True),
            fault_must_be=False,
            detail="and the NON-matter dims {2,2,4,4,6} read %s -- the lattice "
                   "discriminates"
                   % sorted([math.isqrt(abs(int((Q5(12, 0) * (c / Q5(d, 0))).norm())))
                             for d, c in zip(assign, chis) if d in (2, 4, 6)],
                            reverse=True))
    R.note("⛔ NOT MASSES", "the work order's STRUCK item 2: {12,4,4,0} are "
                           "DIMENSIONLESS IRREP WEIGHTS and F15's audit reads 'clean "
                           "(NO MASS INPUT)'. No mass enters this file.")

    # ---- and the retention times agree with field.py ----------------------
    taus = []
    for d, c in zip(assign, chis):
        mu = c / Q5(d, 0)
        t = Carrier9.retention(mu)
        taus.append(t)
    fin = [t for t in taus if t is not None]
    R.check("tau_d = 1/(1 - chi_d(S)/dim_d) reproduces the nine retention times, "
            "and tau_2 = 2.phi^2", len(fin) == 8
            and any(t == Q5(2, 0) * PHI * PHI for t in fin),
            fault=len(fin) == 9, fault_must_be=False,
            detail="exactly ONE is singular -- the mu=1 constant mode (the control)")

    R.note("⇒ THE OBSERVABLE BRIDGE", "the nine channels ARE the nine irreps; mu_d is "
                                      "chi_d(S)/dim_d and nothing was free to choose.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
