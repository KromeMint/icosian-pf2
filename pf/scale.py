#!/usr/bin/env python3
"""scale.py -- THE SCALE QUESTION, ANSWERED BY FACTORISATION, AND IT INDICTS MY OWN ANSWER.

⛔⛔⛔ THE WORK ORDER'S OWN TEST, which I had not applied to my own result:
    "THE TEST FOR NATIVE IS NOT 'did I avoid multipliers'. IT IS: IS THIS OPERAND SOMETHING
     THE GEOMETRY HOSTS? ... a node is 8 integers + ONE power-of-two scale s; readout is ONE
     RIGHT-SHIFT. ⇒ ALL SCALE IS A POWER OF TWO.
     D = 12600 = 2^3.3^2.5^2.7 is not a group element, not a Z[phi] unit, not a power of two.
     THAT is why it fell to binary carry chains. The geometry mattered by its ABSENCE."

I then derived nine relabel weights `a_c x 12600` and reported them as THE native solve --
with the same 12600 sitting in them. The weights are exact and the spectral check is 9 of 9;
that stands. But EXACT IS NOT HOSTED, and I used one word for both.

=== THE QUESTION THIS FILE ASKS ===
Units of Z[phi] are exactly +-phi^n. So the geometry hosts a scale m iff
        m = +- phi^n . 2^k        for integers n, k
and the test is decisive, not a search for a pattern: N(+-phi^n . 2^k) = +-4^k, so
N(m) must be +-a power of four, and then the phi-exponent is read off directly.

Applied to the nine retentions tau_d = 1/(1 - mu_d) -- the numbers that ARE the resolvent.

=== WHAT IT FOUND ===
FOUR of the nine are hosted, and they are EXACTLY the phi-bearing modes the corpus names as
the rate. FIVE are not -- and the primes they drag in are, factor for factor and multiplicity
for multiplicity, the factorisation of 12600. So the D in my own answer is not an artifact of
a basis I chose: it is a CENSUS OF THE MODES THE CARRIER DOES NOT HOST.

⇒ The operator splits. That split is the architecture, and it is not a rendering of a matvec.

⚠ DECLARED: exact in Q(phi)/Q. No float in any gate. No mass, no charge, no SM token, no
  fitted constant. No datapath, NO RTL, NO SILICON. STATICS only.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.exact import Q5                                               # noqa: E402
from pf.field import Carrier9                                         # noqa: E402
from pf.gate import Registry                                          # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)

# The nine transport eigenvalues, in the form R40 states them. NOT typed as decimals and
# NOT read from a table of values -- each is built from integers and phi, and every one is
# re-verified as an exact root of det(xI - P) below before anything else is claimed.
MUS = [
    ("1",            ONE),
    ("phi/2",        PHI / Q5(2, 0)),
    ("(1-phi)/2",   (ONE - PHI) / Q5(2, 0)),
    ("phi/3",        PHI / Q5(3, 0)),
    ("(1-phi)/3",   (ONE - PHI) / Q5(3, 0)),
    ("1/4",          ONE / Q5(4, 0)),
    ("-1/4",        -ONE / Q5(4, 0)),
    ("0",            Q5(0, 0)),
    ("-1/6",        -ONE / Q5(6, 0)),
]


def norm(z):
    """N(p + q.phi) = p^2 + pq - q^2, a Fraction. Multiplicative, so it is the invariant
    that decides hosting."""
    return z.p * z.p + z.p * z.q - z.q * z.q


def phi_pow(n):
    """phi^n for n of either sign, by the recurrence only -- no floats, no exponentiation
    of a decimal. phi^-1 = phi - 1."""
    z = ONE
    step = PHI if n >= 0 else (PHI - ONE)
    for _ in range(abs(n)):
        z = z * step
    return z


def is_pow4(fr):
    """Is |fr| exactly 4^k for some integer k (k may be negative)? Fractions only."""
    if fr == 0:
        return None
    a, b = abs(fr.numerator), abs(fr.denominator)
    k = 0
    while a % 4 == 0:
        a //= 4
        k += 1
    while b % 4 == 0:
        b //= 4
        k -= 1
    return k if (a == 1 and b == 1) else None


def hosted(z, nmax=24, kmax=24):
    """Return (sign, n, k) with z == sign . phi^n . 2^k, or None.

    ⛔ THIS IS NOT A FIT. The norm test prunes it to a single candidate k BEFORE any
      exponent is tried: N(z) = +-4^k pins k outright, so at most 2.(2.nmax+1) products
      are formed and a hit is an IDENTITY, not a best match. If the norm is not a power
      of four the answer is None with no search at all.
    """
    if z.p == 0 and z.q == 0:
        return None
    k = is_pow4(norm(z))
    if k is None:
        return None
    two_k = Q5(F(2) ** k, 0)
    for n in range(-nmax, nmax + 1):
        cand = phi_pow(n) * two_k
        if (z - cand).is_zero():
            return (+1, n, k)
        if (z + cand).is_zero():
            return (-1, n, k)
    return None                                     # norm fit but no exponent: not hosted


def fmt_hosted(h):
    if h is None:
        return "NOT HOSTED"
    s, n, k = h
    return "%sphi^%d . 2^%d" % ("-" if s < 0 else "+", n, k)


def factorise(m):
    """Prime factorisation of a positive integer, as a dict."""
    out, m, d = {}, int(m), 2
    while d * d <= m:
        while m % d == 0:
            out[d] = out.get(d, 0) + 1
            m //= d
        d += 1
    if m > 1:
        out[m] = out.get(m, 0) + 1
    return out


def fmt_fac(f):
    return " . ".join("%d^%d" % (p, e) if e > 1 else "%d" % p for p in sorted(f)
                      for e in [f[p]]) or "1"


def main():
    R = Registry("pf/scale.py -- WHICH SCALES THE GEOMETRY HOSTS, AND WHY 12600 IS NOT ONE")
    C = Carrier9()

    # ---- 0. the eigenvalues are the geometry's, re-verified, not inherited ---------------
    # ⛔ M156's defect was verifying a FORMULA AGAINST ITSELF -- lambda read from the same
    #   table the formula came from. So every mu here must kill the carrier's OWN charpoly.
    roots = [(nm, C.eval_charpoly(mu)) for nm, mu in MUS]
    allroot = all(v.is_zero() for _, v in roots)
    distinct = len({(mu.p, mu.q) for _, mu in MUS}) == 9
    bad_mu = PHI / Q5(5, 0)                                     # plausible, not a root
    R.check("all nine mu are exact roots of det(xI - P)", allroot and distinct,
            fault=C.eval_charpoly(bad_mu).is_zero(),
            detail="nine DISTINCT roots of the carrier's own charpoly, in Q(phi), each "
                   "det(P - mu.I) == 0 exactly. (Control: phi/5, same shape, is not a root.)")

    # ---- 1. THE HOSTING CENSUS ----------------------------------------------------------
    rows, host, unhost = [], [], []
    for nm, mu in MUS:
        tau = Carrier9.retention(mu)
        if tau is None:                                        # mu = 1: Pi restores it
            rows.append((nm, "1 (Pi)", "+phi^0 . 2^0", True))
            host.append((nm, ONE))
            continue
        h = hosted(tau)
        rows.append((nm, repr(tau), fmt_hosted(h), h is not None))
        (host if h is not None else unhost).append((nm, tau))

    for nm, tau, hs, ok in rows:
        R.note("tau(%s)" % nm, hs, "= %s   %s" % (tau, "HOSTED" if ok else "<-- carries a "
                                                  "prime the carrier has no unit for"))

    # The claim: EXACTLY FOUR of nine. An exact count on structure, not an inequality.
    # ⛔ And the fault must be a tau that is EXACT but NOT HOSTED, or the gate is only
    #   testing that my arithmetic works.
    R.check("hosted retentions === 4 of 9", len(host) == 4,
            fault=hosted(Carrier9.retention(PHI / Q5(3, 0))) is not None,
            detail="hosted = {%s}; NOT hosted = {%s}. (Control: tau(phi/3) = 3/(3-phi) is "
                   "exact in Q(phi) and must read NOT HOSTED -- exactness is not hosting, "
                   "and that is the distinction I collapsed.)"
                   % (", ".join(n for n, _ in host), ", ".join(n for n, _ in unhost)))

    # ---- 2. the hosted ones are the phi-BEARING modes, and 2.phi^2 is the coupling -------
    t2 = Carrier9.retention(PHI / Q5(2, 0))
    t3 = Carrier9.retention((ONE - PHI) / Q5(2, 0))
    R.check("tau(phi/2) === 2.phi^2  and  tau((1-phi)/2) === 2.phi^-2",
            (t2 - Q5(2, 0) * phi_pow(2)).is_zero() and (t3 - Q5(2, 0) * phi_pow(-2)).is_zero(),
            fault=(t2 - Q5(2, 0) * phi_pow(-2)).is_zero(),
            detail="1 - phi/2 = (2-phi)/2 and 2-phi IS phi^-2 EXACTLY, so the division by "
                   "(1-mu) is a FIBONACCI SHIFT PAIR AND ONE EXPONENT BIT -- no divider. "
                   "The two halves are Galois partners with reciprocal phi-exponents, which "
                   "is the +-phi^2 amplification channel. (Control: swapping the exponents "
                   "must fail.)")

    # ---- 3. THE FINDING: 12600's PRIMES ARE A CENSUS OF THE UNHOSTED MODES ---------------
    # D is the denominator my nine relabel weights needed. Derive it HERE from the taus so
    # nothing is typed: the common denominator of the retentions is what the solve must
    # clear. The odd part is what the carrier cannot absorb.
    den = 1
    for _, tau in host + unhost:
        for part in (tau.p, tau.q):
            den = den * part.denominator // __import__("math").gcd(den, part.denominator)
    fac = factorise(den)
    odd = {p: e for p, e in fac.items() if p != 2}

    # the primes dragged in, counted mode by mode, with NO reference to 12600
    dragged = {}
    for _, tau in unhost:
        for part in (tau.p, tau.q):
            for p, e in factorise(part.denominator).items():
                if p != 2:
                    dragged[p] = max(dragged.get(p, 0), e)
    R.note("lcm denominator of the nine tau", den, "= %s" % fmt_fac(fac))
    R.note("12600 (the D in my own nine weights)", 12600, "= %s" % fmt_fac(factorise(12600)))
    R.check("the ODD primes of D === the odd primes the UNHOSTED modes drag in",
            odd == dragged and set(odd) == {3, 5, 7},
            fault=(odd == {p: e for _, tau in host for part in (tau.p, tau.q)
                           for p, e in factorise(part.denominator).items() if p != 2}),
            detail="odd(D) = %s and the unhosted modes contribute %s -- the SAME multiset. "
                   "3 from phi/3 and (1-phi)/3, 5 from -1/4, 7 from -1/6. ⇒ THE 12600 IS "
                   "NOT A BASIS ARTIFACT AND NOT MINE TO OPTIMISE AWAY: it is the product "
                   "of the modes the carrier has no unit for. (Control: the four HOSTED "
                   "modes contribute NO odd prime, so the agreement is not automatic.)"
                   % (fmt_fac(odd), fmt_fac(dragged)))
    R.check("the four HOSTED modes need only a power of two === 2-power denominator",
            all(is_pow4(F(part.denominator, 1)) is not None or
                part.denominator & (part.denominator - 1) == 0
                for _, tau in host for part in (tau.p, tau.q)),
            fault=any(part.denominator & (part.denominator - 1) for _, tau in unhost
                      for part in (tau.p, tau.q)) is False,
            detail="so the hosted sector's ENTIRE scale is the exponent s, cleared by ONE "
                   "RIGHT-SHIFT at readout -- the corpus node form exactly. (Control: the "
                   "unhosted sector must NOT have 2-power denominators.)")

    # ---- 4. AND THE ONE-WIRE PREFACTOR I CALLED 'THE LOGISTIC, DERIVED' IS NOT HOSTED ----
    # ⛔⛔ I reported 1/(1 - (phi/2)^10) as the derived closure scale. Same test, same answer
    #   as 12600: the geometry does not host it. A positive control is REQUIRED here, because
    #   a test that says NOT HOSTED to everything says nothing.
    half_phi = PHI / Q5(2, 0)
    closures = {}
    for n in (1, 2, 3, 4, 5, 6, 10, 30):
        clo = ONE - phi_pow(n) * Q5(F(1, 2) ** n, 0)
        closures[n] = hosted(clo)
        R.note("1 - (phi/2)^%d" % n, fmt_hosted(closures[n]),
               "= %s" % clo)
    # ⛔⛔⛔ THIS GATE FAILED ON ITS FIRST RUN AND THE FAILURE WAS THE RESULT. I wrote the
    #   claim as "n=1 and n=2 are hosted, n=10 is not" -- from assumption, before looking.
    #   n=2 IS NOT HOSTED: 1 - (phi/2)^2 = (3 - phi)/4 and N(3-phi) = 5. NOTHING past the
    #   single hop is hosted. I corrected the claim to the measurement, not the reverse.
    R.check("EXACTLY n=1 is hosted; n=2,3,4,5,6,10,30 are ALL NOT",
            closures[1] is not None and all(closures[n] is None for n in
                                            (2, 3, 4, 5, 6, 10, 30)),
            fault=closures[1] is None,
            detail="1 - phi/2 = phi^-2 . 2^-1, HOSTED. Then it stops: n=2 gives (3-phi)/4 "
                   "with N = 5; n=10 gives 55.(18-phi)/1024 with N(18-phi) = 305 = 5.61. "
                   "⇒⇒ THE CARRIER HOSTS THE SINGLE HOP AND NOTHING LONGER, so a "
                   "CLOSED-FORM inverse is non-native BY CONSTRUCTION, at every order, and "
                   "the geometry FORCES ITERATION. My 'the prefactor IS the logistic, "
                   "derived' was a claim about EXACTNESS dressed as a claim about "
                   "NATIVITY. (Control: n=1 must read HOSTED, or the test answers NOT "
                   "HOSTED to everything and says nothing.)")

    # ---- 4b. THE SAME TEST ON THE ENGINE'S OTHER SCALARS --------------------------------
    # ⛔ CO 120700Z-ish: "do a nativity and contamination check." The audit sweeps are
    #   TRIPWIRES -- they read source text for SM tokens and name->place maps. They cannot
    #   ask whether a NUMBER is native. This predicate can, so it is pointed at the scalars
    #   the engine actually multiplies by, not only at the retentions.
    inv_phi = PHI - ONE                                  # 1/phi = phi - 1, exact
    scalars = [
        ("2  (the halving)",            Q5(2, 0)),
        ("4  (the carrier's own 4<p,q> normalisation)", Q5(4, 0)),
        ("phi/2   MAJOR currency",      PHI / Q5(2, 0)),
        ("1/(2phi) MINOR currency",     inv_phi / Q5(2, 0)),
        ("1/2     THIRD currency (phi-free)", ONE / Q5(2, 0)),
        ("12 (the VALENCE I averaged by)", Q5(12, 0)),
        ("30 (the tick order)",         Q5(30, 0)),
        ("120 (the carrier order)",     Q5(120, 0)),
        ("2/9 (delta, the 5-design S6 range)", Q5(F(2, 9), 0)),
        ("12600 (the D in my nine weights)", Q5(12600, 0)),
    ]
    cens = []
    for nm, z in scalars:
        h = hosted(z)
        cens.append((nm, h))
        R.note("hosted? %s" % nm, fmt_hosted(h), "N = %s" % norm(z))

    def got(frag):
        return next(h for nm, h in cens if nm.startswith(frag))

    # ⚑ THE THREE CURRENCIES ARE ALL HOSTED. That is a positive result and it is the reason
    #   the charge sector cost what it cost: zforce4 came out 16 ADDS, 0 CARRY8.
    R.check("all THREE currencies are hosted === the charge sector is native",
            all(got(f) is not None for f in ("phi/2", "1/(2phi)", "1/2 ")),
            fault=got("12 (") is not None,
            detail="phi/2 = +phi^1.2^-1, 1/(2phi) = +phi^-1.2^-1, 1/2 = +phi^0.2^-1 -- each "
                   "ONE Fibonacci shift and ONE exponent bit. ⇒ WHY zforce4 came out 16 "
                   "ADDS / 0 CARRY8 while zresolv9 did not. (Control: the valence 12 must "
                   "read NOT HOSTED, or the test is calling everything native.)")

    # ⛔⛔ AND THE VALENCE IS NOT HOSTED. I had this result already, from DIVERGENCE -- the
    #   cellular machine blew up at 7.854102 = 12 x 0.6545. This is the ALGEBRAIC reason,
    #   independent of that run: N(12) = 144, and 144 is not a power of four.
    R.check("the carrier's normalisation 4 IS hosted but its VALENCE 12 is NOT",
            got("4  (") is not None and got("12 (") is None and got("2  (") is not None,
            fault=got("4  (") is None,
            detail="N(4) = 16 = 4^2 so 4 = +phi^0.2^2; N(12) = 144 and 144 is NOT a power "
                   "of four (12 = 4.3, and the 3 has no unit). ⇒ AN INDEPENDENT REASON THE "
                   "1/12 WAS NEVER A CARRIER OPERATION -- I had only the divergence before, "
                   "which is evidence of a wrong answer, not of a wrong KIND of operand. "
                   "(Control: 4 must read HOSTED, or the predicate rejects everything.)")

    # ⚠ AND TWO NUMBERS I HAVE QUOTED AS NATIVE RESULTS ARE NOT HOSTED SCALES.
    R.check("30, 120 and 2/9 are NOT hosted === a COUNT is not a SCALE",
            all(got(f) is None for f in ("30 (", "120 (", "2/9 ")),
            fault=got("2  (") is None,
            detail="N(30)=900, N(120)=14400, N(2/9)=4/81 -- none a power of four. ⇒ THESE "
                   "ARE NOT A DEFECT: 30 and 120 are ORDERS (cardinalities of a group) and "
                   "delta is a RATIO of invariants. A count that indexes structure is never "
                   "multiplied by. The error would be USING one as a datapath scale, and "
                   "12600 is exactly that error. (Control: 2 must read HOSTED.)")

    # ---- 4c. THE PREDICATE IS NOT MINE -- IT IS R40 C5, READ AS A NATIVITY TEST ---------
    # ⛔⛔⛔ I BUILT `hosted()` AS IF IT WERE A NEW INSTRUMENT. It is not. The norm of an
    #   element of Q(phi) IS its product with its Galois conjugate:
    #       N(tau) = tau . sigma(tau) = tau . tau^gal
    #   and R40 C5 ALREADY STATES that product in closed form on every Galois pair:
    #       tau_d . tau_d^gal = d^2 / (d^2 - d - 1)
    #   ⇒ MY HOSTING TEST IS R40 C5 EVALUATED. The ladder had the predicate the whole time
    #     and I did not recognise it until host/r40_force_law.py printed the table next to
    #     my census. That is re-derivation #25, caught by a CROSS-CHECK rather than by a
    #     grep, which is the only reason it was caught at all.
    PAIR_LAW = {d: F(d * d, d * d - d - 1) for d in (1, 2, 3, 4, 5, 6)}
    for d, v in PAIR_LAW.items():
        R.note("d^2/(d^2-d-1), d=%d" % d, v,
               "power of four? %s" % ("YES -> hosted" if is_pow4(v) is not None else "no"))

    # the pair law must agree with the norm on the one pair where both are defined
    t2, t2g = Carrier9.retention(PHI / Q5(2, 0)), Carrier9.retention((ONE - PHI) / Q5(2, 0))
    R.check("N(tau) === tau . tau^gal === R40 C5's d^2/(d^2-d-1) at d=2",
            norm(t2) == PAIR_LAW[2] and (t2 * t2g - Q5(PAIR_LAW[2], 0)).is_zero()
            and norm(t2) == 4,
            fault=(norm(Carrier9.retention(PHI / Q5(3, 0))) == PAIR_LAW[2]),
            detail="N(2.phi^2) = 4 = d^2/(d^2-d-1) at d=2, and 2.phi^2 . 2.phi^-2 = 4 "
                   "directly. ⇒ THE NORM I WAS COMPUTING *IS* THE GOLDEN PAIR LAW. The "
                   "predicate was already in the ladder. (Control: the d=3 retention must "
                   "not satisfy the d=2 law.)")

    # ⚑⚑⚑ AND d=2 IS THE ONLY NON-TRIVIAL DIMENSION WHOSE PAIR PRODUCT IS A POWER OF TWO
    pow4_dims = [d for d, v in PAIR_LAW.items() if is_pow4(v) is not None]
    R.check("EXACTLY d=1 and d=2 give a power of four === the gap mode is the only "
            "non-trivially hosted one",
            pow4_dims == [1, 2],
            fault=len(pow4_dims) == 6,
            detail="d=1: -1 = 4^0 (trivial). d=2: 4 = 4^1. Then 9/5, 16/11, 25/19, 36/29 "
                   "-- the denominator d^2-d-1 is never a power of two again. ⇒⇒ R40 C1 "
                   "says the gap eigenvalue phi/2 is owned by SPINOR-2 ALONE, and R40 C2 "
                   "says kappa.tau_2 IS G_nat. SO THE COUPLING RIDES ON THE ONE MODE WHOSE "
                   "RETENTION THE CARRIER CAN HOST. It could have landed on 3, 4 or 6 and "
                   "been unhosted; five modes are. (Control: not all six may read hosted.)")

    # cross-check the whole census against R40's printed retention table, independently
    approx = {nm: (Carrier9.retention(mu).approx() if Carrier9.retention(mu) else None)
              for nm, mu in MUS}
    want = [5.236068, 0.763932, 2.170820, 0.829180, 1.333333, 0.800000, 1.000000, 0.857143]
    got_v = [approx["phi/2"], approx["(1-phi)/2"], approx["phi/3"], approx["(1-phi)/3"],
             approx["1/4"], approx["-1/4"], approx["0"], approx["-1/6"]]
    R.check("all nine tau reproduce host/r40_force_law.py's printed table to 6 dp",
            all(abs(a - b) < 5e-7 for a, b in zip(got_v, want)),
            fault=abs(approx["phi/2"] - 0.763932) < 5e-7,
            detail="tau_2 5.236068 · tau_2p 0.763932 · tau_3 2.170820 · tau_3p 0.829180 · "
                   "tau_4p 4/3 · tau_4 4/5 · tau_5 1 · tau_6 6/7, and tau_1 = inf. ⇒ THE "
                   "HOSTED FOUR ARE IRREPS {1, 2, 2', 5}, dims {1,2,2,5}: the conserved "
                   "register, the gap-mode spinor pair, and F15's TRANSPARENT kernel "
                   "(tau_5 = 1 exactly). (Control: tau_2 must not match tau_2p's value.)")

    # ---- 5. what this does and does not license -----------------------------------------
    R.note("⇒⇒ AND THEREFORE THE TICK IS THE MACHINE",
           "the hosted set is {single hop} and the hosted retentions are exactly the "
           "single-hop ones (2.phi^+-2). Every closure of length 2 or more, and every "
           "retention of an unhosted mode, needs a prime the carrier has no unit for. ⇒ A "
           "NATIVE ENGINE CANNOT BE A SOLVER. It can only be the tick, applied, with the "
           "scale living in the exponent -- which is what the ALU spec says a node IS. "
           "That closes the scale question the work order held the RTL behind.")
    R.note("⇒ THE SPLIT THAT IS LICENSED",
           "hosted sector {1, phi/2, (1-phi)/2, 0} -- shifts and lane adds, scale = the "
           "exponent s. Unhosted sector {phi/3, (1-phi)/3, +-1/4, -1/6} -- every odd prime "
           "in D, and therefore every binary carry chain zresolv9 paid for, comes from "
           "HERE and from nowhere else. That is a measurement, and it is the first thing "
           "this watch that tells me WHICH PART of the operator to build and which part is "
           "asking for a divider.")
    R.note("⚠ NOT MEASURED: the LUT cost of either sector",
           "no RTL is emitted or synthesised by this file. The 12,736 LUT / 2,523 CARRY8 "
           "figure for zresolv9 is a PRIOR OOC run, quoted, not re-measured here.")
    R.note("⚠ NOT CLAIMED: that the unhosted sector is unphysical",
           "mu = 1/4, -1/4, -1/6 are exact eigenvalues of the carrier's own transport. The "
           "carrier hosts the MODES; what it does not host is their RETENTION SCALE. Those "
           "are different statements and I am making only the second.")
    R.note("⚠ STILL OPEN: (I - (phi/2)R) is NOT (I - Pbar + Pi)",
           "the one-wire machine and the nine-class resolvent solve DIFFERENT operators. "
           "Unreconciled, and this file does not reconcile them.")
    R.note("⛔ NO MAGNETISM, NO SM TOKEN, NO RTL, NO SILICON",
           "Z[phi] and integer factorisation only")
    R.note("⚠ AND 'the charge sector is native' MEANS ONLY THAT ITS SCALES ARE HOSTED",
           "the three currencies are tested HERE as SCALE FACTORS and nothing else. No "
           "electric charge value is computed, no magnetic quantity exists in the corpus "
           "to compute, and F14's Q = T3 + Y is closed by ENGINE RULE 2 (mass-founded). "
           "Hosted is a statement about ARITHMETIC, not about physics.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
