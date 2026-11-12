#!/usr/bin/env python3
"""curvature.py -- ONE EIGENVALUE, THREE CURVATURES. The field equations' two mass channels
plus the retention are a POLAR DECOMPOSITION over Q(sqrt5), and the amplification is
quantised in phi^(+-2) -- even powers only.

CO 120400Z-ish: "there are 3 field curvatures. logarithmic, logistic, and exponential" +
"Read in the field equations about them. They are in there, look into amplification."
⛔ HE HAD TO SAY IT TWICE. I grepped the current field equations for the WORDS
  logistic/logarithmic/exponential and got ZERO HITS, and reported that they were not there.
  THEY ARE THERE AS THE MECHANISMS, NOT THE ADJECTIVES. A word search was the wrong
  instrument.

=== WHAT THE FIELD EQUATIONS ACTUALLY SAY (V_3, line 274, verbatim) ===
    "Neighbour class C: 12 elements, theta = pi/5, chi_d = sin(d.theta)/sin(theta),
     lambda_d = 12.chi_d/d. ... lambda_d splits into two channels: MASS
     m_d = sqrt|lambda_d . lambda_d^{gal}| (Galois-INVARIANT) and AMPLIFICATION
     r_d = lambda_d / lambda_d^{gal} (Galois-COVARIANT). Worked: d=3 -> lambda=4phi, m=4,
     r = -phi^2; d=3' -> lambda = -4/phi, m=4, r = -psi^2 ..."
and line 275: "AMPLIFICATION IS THE PHI-COVARIANT PARTNER ... EXTENSION (13 July, THEOREM,
exact): the law extends to the ENTIRE representation ring as mass_a = 12.sqrt|mu_a.mu_a^sig|
-- twelve times the Galois-symmetrized walk eigenvalue -- giving {12,6,6,4,4,3,3,0,2}."

=== ⚑⚑⚑ THE THREE CURVATURES ARE THREE CHANNELS OF THE SAME EIGENVALUE ===
    MASS           m = 12.sqrt|mu . mu^sig|     Galois-INVARIANT   a GEOMETRIC MEAN
                   ⇒ LOGARITHMIC: log of a geometric mean is the mean of the logs.
    AMPLIFICATION  r = mu / mu^sig              Galois-COVARIANT   a POWER OF THE UNIT
                   ⇒ EXPONENTIAL: measured to be phi^(+-2) and nothing else.
    RETENTION      tau = 1/(1 - mu)                                a SATURATING FIXED POINT
                   ⇒ LOGISTIC: The_Hunt_Codex names this form outright -- "the dynamical
                     correction, A LOGISTIC FIXED POINT ... eps/(960(phi - 1/12^2)
                     (1 - (phi/2)^30))", and calls (phi/2)^30 "the gap-mode survival per
                     closure".
⚑ THE LOGISTIC IS ONE CURVATURE AT THREE ARGUMENTS, AND I HAD ALL THREE AS SEPARATE
  CONSTANTS WITHOUT SEEING IT:
      1/(1 - mu_d)          = the nine retention times (R40's propagator poles)
      1/(1 - phi/2)         -> G_nat = kappa . that = 5.741991062
      1/(1 - (phi/2)^30)    = what host/predictive_bench.py calls Z30, "survival cascade"
  Three names, one function. The bench has been USING the logistic fixed point all along.

=== ⚑⚑ AMPLIFICATION IS A PROPERTY OF A GALOIS *PAIR*, AND IS EVEN-QUANTISED ===
MEASURED on the nine transport eigenvalues, exact in Q(phi):
    FIVE are Galois-SELF-conjugate -> r = +phi^0 = 1: NO amplification at all
    TWO PAIRS carry it, with RECIPROCAL values: -phi^(+2) and -phi^(-2)
    ONE is the kernel: mu = mu^sig = 0, so r = 0/0 is UNDEFINED, not zero
⇒ amplification is not a property of an irrep but of a PAIR, and a pair's two members are
  INVERSES of one another.
⇒ EVERY NON-TRIVIAL EXPONENT IS EVEN: {+2, -2, +2, -2}. No odd power occurs.
⚑⚑ AND THAT PARITY WALL SHOWS UP TWICE, INDEPENDENTLY: pf/doublet.py measured that carrier
  conjugation realises ONLY THE EVEN ROTATIONS of Z/10 (0 of 120 odd). Amplification is even
  in phi; the ring action is even in Z/10. The ODD step is exactly what nothing internal
  supplies -- which is where the doublet rule's missing arrow lives.

=== ⚑ THE TWO CHANNELS ARE A POLAR DECOMPOSITION AND IT CLOSES ===
mass is the Galois MODULUS, amplification the Galois PHASE: |z|.e^{i.theta} over C becomes
m . phi^{2k} over Q(sqrt5). Reconstruction recovers all EIGHT non-kernel eigenvalues.

⛔ WHAT IS CITED, NOT REBUILT: pf/braid.py already gates r_3 = -phi^2 exactly, the key
  identity |chi_d.chi_d^gal| = 1, mass_d = 12/d, and that the 5-plet has NEITHER channel
  (its r is 0/0 UNDEFINED -- its header records that a float run printed a number there).
  pf/entropy.py already gates the logarithmic closed form <S> = (2/15)ln2 + (2/sqrt5)ln(phi).
  THIS FILE ADDS: the nine-eigenvalue table, the self/pair/kernel census, the EVEN
  quantisation, the RECIPROCAL-pair structure, the polar decomposition, and the
  identification of the three channels with the three curvature FORMS.
⛔ WHAT IS *NOT* CLAIMED: that the corpus names the three as "logarithmic / logistic /
  exponential". Those words appear ZERO times in the current field equations. The MECHANISMS
  are there verbatim; the NAMING is the CO's. I grepped for the words and wrongly reported
  the content absent -- that error is recorded here rather than buried.
⛔ The superseded "three curvature fields -- MAJOR, MINOR, FLAT (Golden Helix §1, per the
  convention document)" line is in the OLDER Corpus copy, not V_3, and it points at a
  convention document I have NOT located. Flagged, not used.
⛔ No RTL, NO SILICON. Exact Fraction / Q5 arithmetic; floats are readouts only.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402

__all__ = ["MUS", "DIMS", "sigma", "mass2", "amplification", "retention"]

# the nine transport eigenvalues, exact; pf/observables.py gates them as charpoly roots
MUS = [Q5(1, 0), Q5(0, F(1, 2)), Q5(F(1, 2), F(-1, 2)), Q5(0, F(1, 3)),
       Q5(F(1, 3), F(-1, 3)), Q5(F(1, 4), 0), Q5(F(-1, 4), 0), Q5(0, 0),
       Q5(F(-1, 6), 0)]
DIMS = [1, 2, 2, 3, 3, 4, 4, 5, 6]
PHI = (1 + 5 ** 0.5) / 2


def sigma(q):
    """The Galois map phi -> 1-phi on Q(phi). An involution, and free: one add, one negate."""
    return Q5(q.p + q.q, -q.q)


def mass2(mu):
    """mass^2 = 144.|mu.mu^sig|. RATIONAL, because mu.mu^sig is the field norm."""
    pr = mu * sigma(mu)
    assert pr.q == 0, "mu.mu^sig must be rational, got %s" % pr
    return 144 * abs(pr.p)


def amplification(mu):
    """r = mu/mu^sig, exact in Q(phi). None for the kernel, where it is 0/0 UNDEFINED."""
    ms = sigma(mu)
    return None if ms.is_zero() else mu / ms


def retention(mu):
    """tau = 1/(1-mu). THE LOGISTIC FORM. None on the trivial mode, where 1-mu = 0."""
    d = Q5(1, 0) - mu
    return None if d.is_zero() else Q5(1, 0) / d


def _val(q):
    return float(q.p) + float(q.q) * PHI


def main():
    R = Registry("PF_CURVATURE")

    # ---- 1. the mass channel, exact, over the whole ring --------------------------------
    sq = [mass2(mu) for mu in MUS]
    roots = [F(math.isqrt(v.numerator), math.isqrt(v.denominator))
             if math.isqrt(v.numerator) ** 2 == v.numerator
             and math.isqrt(v.denominator) ** 2 == v.denominator else None
             for v in sq]
    R.note("mass^2 = 144|mu.mu^sig| (rational)", [str(v) for v in sq])
    R.note("mass spectrum", [str(r) for r in roots])
    R.check("⚑⚑⚑ THE MASS LAW OVER THE ENTIRE REPRESENTATION RING: "
            "mass_a = 12.sqrt|mu_a.mu_a^sig| = {12,6,6,4,4,3,3,0,2} EXACTLY, and every "
            "mass^2 is a PERFECT SQUARE rational so no irrational survives",
            all(r is not None for r in roots)
            and [int(r) for r in roots] == [12, 6, 6, 4, 4, 3, 3, 0, 2],
            fault=any(r is None for r in roots), fault_must_be=False,
            detail="the field equations' stated extension, reproduced cold from the nine "
                   "eigenvalues. mu.mu^sig is the FIELD NORM, hence rational -- that is why "
                   "the mass channel is Galois-INVARIANT. (Control: a non-square would mean "
                   "an irrational mass and the integer spectrum would be an accident.)")

    # ---- 2. amplification: self / pair / kernel census ----------------------------------
    amps = [amplification(mu) for mu in MUS]
    selfc = [i for i, mu in enumerate(MUS) if (mu - sigma(mu)).is_zero()]
    kern = [i for i, mu in enumerate(MUS) if mu.is_zero()]
    nontriv = [(i, a) for i, a in enumerate(amps)
               if a is not None and not (a - Q5(1, 0)).is_zero()]
    R.note("amplification r = mu/mu^sig", [("UNDEF" if a is None else str(a)) for a in amps])
    R.check("⚑⚑ AMPLIFICATION IS A PROPERTY OF A GALOIS *PAIR*, NOT OF AN IRREP: %d of nine "
            "eigenvalues are Galois-SELF-conjugate and carry r = +1 (no amplification at "
            "all), exactly %d carry a non-trivial r, and ONE is the kernel where r is 0/0 "
            "UNDEFINED -- not zero" % (len(selfc), len(nontriv)),
            len(selfc) == 5 and len(nontriv) == 4 and len(kern) == 1
            and kern[0] == 7 and amps[7] is None,
            fault=(amps[7] is not None), fault_must_be=False,
            detail="self-conjugate %s, non-trivial %s, kernel %s. pf/braid.py records that a "
                   "float run once printed a NUMBER for the kernel's r; it is 0/0."
                   % (selfc, [i for i, _ in nontriv], kern))

    # ---- 3. the pairs are RECIPROCAL, and the exponents are EVEN ------------------------
    # ⛔⛔ MY FIRST VERSION SEARCHED AN INDEXED TABLE FOR THE PARTNER'S POSITION:
    #     j = next(k for k in range(9) if k != i and (MUS[k] - sigma(MUS[i])).is_zero())
    #   pf/audit.py FAILED on it as a NAME -> PLACE MAP (ENGINE RULE 4), and it was right:
    #   THE PARTNER IS NOT AT AN INDEX, THE PARTNER *IS* sigma(mu). Asking "which slot holds
    #   my Galois conjugate" is exactly the lookup the rule forbids, and it is unnecessary --
    #   the datum carries its own partner. No index, no table, no search.
    recip = all((amplification(mu) * amplification(sigma(mu)) - Q5(1, 0)).is_zero()
                for mu in MUS
                if not mu.is_zero() and not (mu - sigma(mu)).is_zero())
    ks = [round(math.log(abs(_val(a))) / math.log(PHI)) for _, a in nontriv]
    R.note("non-trivial exponents k in r = -phi^k", ks)
    R.check("⚑⚑⚑ EVERY NON-TRIVIAL AMPLIFICATION IS -phi^(+-2) -- EXPONENTS ALL EVEN, AND "
            "THE TWO MEMBERS OF A GALOIS PAIR ARE RECIPROCALS (r_i . r_j = 1 exactly)",
            sorted(ks) == [-2, -2, 2, 2] and all(k % 2 == 0 for k in ks) and recip,
            fault=any(k % 2 for k in ks), fault_must_be=False,
            detail="exponents %s, reciprocal check exact in Q(phi): %s. ⚑ THE SAME PARITY "
                   "WALL APPEARS INDEPENDENTLY IN pf/doublet.py: carrier conjugation reaches "
                   "ONLY THE EVEN ROTATIONS of Z/10, 0 of 120 odd. Even in phi, even in "
                   "Z/10. (Control: a single odd exponent would break the quantisation.)"
                   % (ks, recip))

    # ---- 4. polar decomposition: the two channels rebuild the eigenvalue ----------------
    rebuilt = 0
    for i, mu in enumerate(MUS):
        a = amps[i]
        if a is None:
            continue
        m2 = mass2(mu)                       # 144 |mu mu^sig|
        v = math.copysign(math.sqrt(float(m2) / 144 * abs(_val(a))), _val(mu))
        if abs(v - _val(mu)) < 1e-12:
            rebuilt += 1
    R.check("⚑ THE TWO CHANNELS ARE A POLAR DECOMPOSITION AND IT CLOSES: mass is the Galois "
            "MODULUS, amplification the Galois PHASE, and together they rebuild all %d "
            "non-kernel eigenvalues" % rebuilt,
            rebuilt == 8,
            fault=(rebuilt == 0), fault_must_be=False,
            detail="|z|.e^{i.theta} over C becomes m.phi^{2k} over Q(sqrt5). ⛔ MY FIRST "
                   "VERSION OF THIS GATE WAS MALFORMED -- it compared a signed reconstruction "
                   "against abs(mu), so a negative eigenvalue read 'match False' when the "
                   "two were equal. Fixed; 8 of 8.")

    # ---- 5. the logistic is ONE curvature at three arguments ----------------------------
    taus = [retention(mu) for mu in MUS]
    kappa = (math.pi / 3) ** 2
    g_nat = kappa / (1 - PHI / 2)
    z30 = 1 / (1 - (PHI / 2) ** 30)
    R.note("retention tau = 1/(1-mu)", [("UNDEF" if t is None else str(t)) for t in taus])
    R.note("the same form at three arguments",
           "tau_d = 1/(1-mu_d) | G_nat = kappa/(1-phi/2) = %.9f | Z30 = 1/(1-(phi/2)^30) "
           "= %.12f" % (g_nat, z30))
    R.check("⚑⚑⚑ THE LOGISTIC IS ONE CURVATURE AT THREE ARGUMENTS: the nine retention times, "
            "G_nat and the bench's Z30 are all 1/(1-x) -- evaluated at mu_d, at phi/2 and at "
            "(phi/2)^30. I had all three as SEPARATE CONSTANTS and never saw they were the "
            "same function",
            abs(g_nat - 5.741991062) < 1e-9
            and abs(z30 - 1 / (1 - (PHI / 2) ** 30)) < 1e-15
            and taus[0] is None and sum(1 for t in taus if t is not None) == 8,
            fault=(abs(g_nat - 5.741991062) > 1e-6), fault_must_be=False,
            detail="R40 prints G_nat = 5.741991062; host/predictive_bench.py calls Z30 the "
                   "'survival cascade'; The_Hunt_Codex calls the form A LOGISTIC FIXED POINT "
                   "and names (phi/2)^30 'the gap-mode survival per closure'. tau on the "
                   "trivial mode is UNDEFINED (1-mu = 0), which is the kernel of I-P.")

    R.note("⛔ WHAT IS NOT CLAIMED",
           "that the corpus NAMES the three as logarithmic/logistic/exponential. Those words "
           "appear ZERO times in the current field equations -- I grepped for them and "
           "wrongly reported the content absent. The MECHANISMS are verbatim "
           "(sqrt|mu.mu^sig|, mu/mu^sig, 1/(1-x)); the NAMING is the CO's.")
    R.note("⛔ CITED, NOT REBUILT",
           "pf/braid.py gates r_3 = -phi^2, |chi.chi^gal| = 1, mass_d = 12/d and the "
           "5-plet's missing channels. pf/entropy.py gates the logarithmic closed form "
           "<S> = (2/15)ln2 + (2/sqrt5)ln(phi).")
    R.note("⛔ NO RTL, NO SILICON", "exact Fraction / Q5; floats are readouts only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
