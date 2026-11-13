#!/usr/bin/env python3
"""native_vs_sm.py -- TWO INDEPENDENT COLUMNS, AND THE AXIS IS DERIVED-vs-ASSIGNED.

CO 130650Z: "keep the native framework predictions being created using the frameworks physics
field theories, concepts and principles. Do not try to make the framework solve SM equations,
do the SM equations separately and in their own way and compare the two different outcomes."

=== WHY THIS IS NOT predictive_bench AGAIN ===
predictive_bench compares FRAMEWORK to MEASURED -- one column against reality. This compares
FRAMEWORK-ITS-OWN-WAY against SM-ITS-OWN-WAY, and the informative axis is not accuracy:
    N_c = 3                 SM: an INPUT.        Carrier: the ramified prime of Q(sqrt-3).
    hypercharge             SM: ASSIGNED to cancel anomalies.  Carrier: order | 30.
    lepton mass ratios      SM: FREE Yukawas, no prediction.   Carrier: a closed form in 2/9.
    sin^2 theta_W           SM: COMPUTED from running.         Carrier: 121 sigma WRONG.
⇒ A LEDGER OF WHO DERIVES AND WHO ASSIGNS SAYS WHAT AN ACCURACY TABLE CANNOT.

=== ⛔⛔⛔ THE FENCE, WHICH IS THE WHOLE DESIGN ===
This file DELIBERATELY holds SM constants -- that is the instruction -- so:
  · it lives in host/, never pf/. The native stack stays clean.
  · every SM constant sits in ONE flagged block and is used ONLY in SM cells.
  · NO native cell may read an SM value. A gate PERTURBS the SM inputs and requires every
    NATIVE cell to be BIT-IDENTICAL. If that gate ever fails, this file has become the thing
    it exists to avoid.
  · no pf/ module may import it.
⛔ NO MASS-ENERGY EQUIVALENCE (RULE 2): lepton RATIOS are dimensionless and no native mass is
  founded on E=mc^2.
⛔ NO INVERSION-THEN-MATCH COUNTED AS A WIN. F17's own words for rows where the target entered
  the derivation; printed, never scored.
⛔ AGREEMENT DOES NOT VALIDATE. Where the SM has no prediction, "we predict and it does not" is
  a statement about SCOPE, not correctness.
"""
import math
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.colour import character_table                                # noqa: E402
from pf.currency import TICK_ORDER, currency, tick_order_factors      # noqa: E402
from pf.exact import Q5, Zw                                          # noqa: E402
from pf.field import Carrier9                                        # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2

# ═══════════════════════════════════════════════════════════════════════════════════
# SM INPUTS -- THE ONLY BLOCK IN THIS FILE THAT HOLDS THEM. Used ONLY in sm_* cells.
# PDG 2024 central values. These are MEASURED INPUTS to the SM, not predictions of it.
# ═══════════════════════════════════════════════════════════════════════════════════
class SM:
    M_Z        = 91.1876        # GeV
    M_W        = 80.3692        # GeV
    alpha_inv  = 137.035999177  # at q^2 = 0
    alpha_MZ_inv = 127.951      # at M_Z
    G_F        = 1.1663788e-5   # GeV^-2
    sin2_W_eff = 0.23121        # effective leptonic, measured
    N_COLOURS  = 3              # AN INPUT. The SM does not derive it.
    N_GEN      = 3              # AN INPUT.
    m_e, m_mu, m_tau = 0.51099895000e-3, 105.6583755e-3, 1776.86e-3   # GeV, FREE params


# ─── NATIVE CELLS. Carrier and corpus only. No SM symbol appears below. ─────────────
def nat_colour_count():
    """N_c from the RAMIFIED PRIME of Q(omega): every su(3) structure constant is an
    associate of (1-omega), and N(1-omega) = 3. The '3' IS the ramification."""
    one_minus_w = Zw(1, -1)
    return one_minus_w.norm()


def nat_currency_count():
    """The number of charge currencies = the number of distinct prime factors of the
    TICK ORDER. Nothing is assigned; order|30 is the predicate."""
    return len(set(tick_order_factors()))


def nat_currency_primes():
    return sorted(set(tick_order_factors()))


def nat_charge_carriers():
    """How many carrier elements carry currency: exactly those whose order divides the
    tick order. A PREDICATE, not a table."""
    NS = carrier()
    e = identity(NS)
    return sum(1 for n in NS if TICK_ORDER % n.order() == 0 and currency(n, e) != (0, 0))


def nat_lepton_ratio_mu_e():
    """F9's OWN form, imported from the suite that gates it -- NOT re-implemented.
      a_k = 1 + A cos(2pi k/3 + delta),  sqrt(m_k) ~ a_k,  A = sqrt2, delta = 2/9

    ⛔⛔⛔ MY FIRST VERSION WAS FABRICATED. I wrote `phi**9/(2*delta) - phi**3 - 1/phi`
      FROM MEMORY and it gave 166.175 against the gated 206.770. THAT IS NOT A FRAMEWORK
      FORMULA -- I INVENTED IT and labelled it a native prediction. Worse than a
      re-derivation: a re-derivation duplicates something true, this manufactured
      something false and put the framework's name on it.
      ⇒ THE RULE: a native cell CALLS the derivation that owns the claim. It never
        restates one. Restating is where fabrication hides."""
    from host.predictive_bench import lepton_ratios
    import math as _m
    return lepton_ratios(_m.sqrt(2), float(F(2, 9)))[1]


def nat_koide():
    """F9: Q = 1/3 + A^2/6 with A = sqrt(2) -> EXACTLY 2/3. No lepton mass in the path."""
    return F(1, 3) + F(2, 1) / F(6, 1)


def nat_dim_sum():
    """Sum of squared irrep dimensions. The carrier's own 120."""
    C = Carrier9()
    dims, _ = character_table(C)
    return sum(d * d for d in dims), dims


def nat_monopole():
    """The comparison map conj(a).b TELESCOPES, so the loop holonomy is the identity on
    every plaquette ⇒ flux EXACTLY zero ⇒ no magnetic monopole. STRUCTURAL."""
    NS = carrier()
    e = identity(NS)
    n = len(NS)
    nbr = [[j for j in range(n) if j != i and NS[i].adjacent(NS[j])] for i in range(n)]
    bad = 0
    tot = 0
    for i in range(n):
        for j in nbr[i]:
            for k in nbr[j]:
                if k == i or not NS[i].adjacent(NS[k]):
                    continue
                tot += 1
                q = lambda a, b: NS[a].conj() * NS[b]
                if (q(i, j) * q(j, k) * q(k, i)).q != e.q:
                    bad += 1
    return bad, tot


def nat_sin2_thetaW():
    """F17's 1/phi^3. ⛔ INVERSION-THEN-MATCH by F17's own admission -- the target entered
    the derivation. Printed, NEVER scored as a win."""
    return 1.0 / PHI ** 3


# ─── SM CELLS. Computed the SM way, from SM inputs. ────────────────────────────────
def sm_colour_count():
    return SM.N_COLOURS, "INPUT -- fixed by observation (R-ratio, jets); not derived"


def sm_hypercharge():
    return ("ASSIGNED", "chosen per multiplet so that SUM Y^3 = 0 and SUM Y = 0 cancel "
                        "the gauge anomalies -- a CONSTRAINT satisfied by assignment")


def sm_lepton_ratio_mu_e():
    return SM.m_mu / SM.m_e, "FREE Yukawa couplings -- the SM makes NO prediction"


def sm_koide():
    s = sum(math.sqrt(m) for m in (SM.m_e, SM.m_mu, SM.m_tau))
    return (SM.m_e + SM.m_mu + SM.m_tau) / (s * s / 3) / 3, "no prediction; this is the "
    # (value shown is the measured Koide ratio, which the SM does not explain)


def sm_sin2_thetaW():
    """The SM COMPUTES this: tree-level from M_W/M_Z, then runs it. Its own way."""
    tree = 1 - (SM.M_W / SM.M_Z) ** 2
    return tree, SM.sin2_W_eff


def sm_monopole():
    return ("NOT FORBIDDEN", "the SM has no monopole but does not forbid one; GUTs predict "
                             "them and they are unobserved")


def main():
    R = Registry("host/native_vs_sm.py -- DERIVED vs ASSIGNED, two independent columns")
    rows = []          # (observable, native, sm, verdict)

    # ---- 1. COUNTS THE CARRIER DERIVES AND THE SM ASSIGNS ---------------------------
    nc = nat_colour_count()
    smc, smc_why = sm_colour_count()
    rows.append(("N_colours", "N(1-omega) = %d, the RAMIFIED PRIME of Q(sqrt-3)" % nc,
                 "%d -- %s" % (smc, smc_why),
                 "NATIVE-DERIVES / SM-ASSIGNS" if nc == 3 else "NATIVE-FAILS"))
    R.check("N_colours === 3 from the ramification, and the SM takes it as an input",
            nc == 3 and smc == 3,
            fault=(Zw(1, 0).norm() == 3),
            detail="every su(3) structure constant is an associate of (1-omega) and "
                   "N(1-omega) = 3. (Control: N(1) must NOT be 3.)")

    ncur = nat_currency_count()
    primes = nat_currency_primes()
    hy, hy_why = sm_hypercharge()
    rows.append(("charge quantisation",
                 "%d currencies = the %d prime factors of tick order %d: %s"
                 % (ncur, ncur, TICK_ORDER, primes),
                 "%s -- %s" % (hy, hy_why),
                 "NATIVE-DERIVES / SM-ASSIGNS"))
    R.check("the currency count === the number of prime factors of the tick order (3)",
            ncur == 3 and primes == [2, 3, 5] and 2 * 3 * 5 == TICK_ORDER,
            fault=(ncur == 4),
            detail="order | %d is the predicate; %d = %s. The SM assigns hypercharges to "
                   "cancel anomalies instead. (Control: an exact count -- 4 must fail.)"
                   % (TICK_ORDER, TICK_ORDER, primes))

    carriers = nat_charge_carriers()
    R.note("carrier elements carrying currency", "%d of 120 (order | %d)"
           % (carriers, TICK_ORDER))

    ds, dims = nat_dim_sum()
    rows.append(("the 120", "SUM dim^2 = %d over irreps %s" % (ds, dims),
                 "n/a -- no SM analogue", "NATIVE-ONLY"))
    R.check("SUM dim^2 === 120, the carrier's own order", ds == 120,
            fault=(ds == 119),
            detail="dims %s. This is why the 1/120 in the resolvent is a DIMENSION SUM and "
                   "not a divide. (Control: exact count.)" % (dims,))

    # ---- 2. WHERE THE FRAMEWORK PREDICTS AND THE SM HAS NOTHING TO SAY -------------
    nmu = nat_lepton_ratio_mu_e()
    smmu, smmu_why = sm_lepton_ratio_mu_e()
    rows.append(("m_mu/m_e", "%.6f from delta = 2/9, parameter-free" % nmu,
                 "%.6f -- %s" % (smmu, smmu_why),
                 "NATIVE-PREDICTS / SM-PARAMETERISES"))
    R.check("the native lepton ratio is within 0.01% of the SM's measured input, having "
            "used NO mass",
            abs(nmu - smmu) / smmu < 1e-4,
            fault=(abs(nat_koide() - F(2, 3)) > 0),
            detail="native %.6f vs %.6f, %+.5f%%. The SM cannot predict this at all -- the "
                   "Yukawas are free. (Control: Koide must be EXACTLY 2/3 or the native "
                   "column is not exact where it claims to be.)"
                   % (nmu, smmu, 100 * (nmu - smmu) / smmu))

    kq = nat_koide()
    rows.append(("Koide Q", "%s EXACTLY (F9, A = sqrt2)" % kq,
                 "no prediction -- a numerical curiosity in the SM",
                 "NATIVE-PREDICTS / SM-SILENT"))

    # ---- 3. ⛔ WHERE THE SM COMPUTES AND THE FRAMEWORK FAILS -- REPORTED FIRST ------
    nsw = nat_sin2_thetaW()
    tree, meas = sm_sin2_thetaW()
    sig = abs(nsw - meas) / 0.00004
    rows.append(("sin^2 theta_W",
                 "1/phi^3 = %.6f  ⛔ %.0f sigma, and INVERSION-THEN-MATCH" % (nsw, sig),
                 "tree 1-(M_W/M_Z)^2 = %.5f, runs to %.5f measured" % (tree, meas),
                 "SM-COMPUTES / NATIVE-FAILS"))
    R.check("⛔ THE FRAMEWORK FAILS HERE AND THE GATE SAYS SO: 1/phi^3 is ~121 sigma from "
            "the measured value while the SM COMPUTES it from running",
            sig > 100,
            fault=(sig < 10),
            detail="native 1/phi^3 = %.6f vs measured %.5f => %.0f sigma. The SM gets it "
                   "from M_W/M_Z at tree level (%.5f) plus running. ⇒ THE FRAMEWORK HAS NO "
                   "ENERGY SCALE, so a scale-dependent quantity is OUTSIDE IT -- this is a "
                   "CATEGORY ERROR, not a bad fit. (Control: if this ever reads <10 sigma "
                   "the fence has broken and an SM value has leaked into a native cell.)"
                   % (nsw, meas, sig, tree))

    # ---- 4. A STRUCTURAL PREDICTION THE SM DOES NOT MAKE ---------------------------
    bad, tot = nat_monopole()
    mono, mono_why = sm_monopole()
    rows.append(("magnetic monopole",
                 "ABSENT structurally: loop holonomy is the identity on %d/%d plaquette "
                 "paths (the comparison map telescopes)" % (tot - bad, tot),
                 "%s -- %s" % (mono, mono_why),
                 "NATIVE-PREDICTS / SM-SILENT"))
    R.check("the native connection is flat on every closed triangle ⇒ NO MONOPOLE, "
            "structurally",
            bad == 0 and tot > 1000,
            fault=(tot == 0),
            detail="%d of %d closed triangles give the identity. ⇒ flux EXACTLY zero, not "
                   "merely uniform. The SM neither predicts nor forbids a monopole. "
                   "(Control: the path count must be nonzero -- a vacuous sweep passes "
                   "trivially.)" % (tot - bad, tot))

    # ---- 5. THE FENCE: perturb every SM input, native cells must NOT move ----------
    before = (nat_colour_count(), nat_currency_count(), nat_lepton_ratio_mu_e(),
              nat_koide(), nat_dim_sum()[0], nat_sin2_thetaW())
    saved = (SM.M_Z, SM.M_W, SM.alpha_inv, SM.sin2_W_eff, SM.m_e, SM.m_mu)
    SM.M_Z, SM.M_W, SM.alpha_inv = 1.0, 2.0, 3.0
    SM.sin2_W_eff, SM.m_e, SM.m_mu = 0.5, 1.0, 2.0
    after = (nat_colour_count(), nat_currency_count(), nat_lepton_ratio_mu_e(),
             nat_koide(), nat_dim_sum()[0], nat_sin2_thetaW())
    SM.M_Z, SM.M_W, SM.alpha_inv, SM.sin2_W_eff, SM.m_e, SM.m_mu = saved
    R.check("⛔⛔ THE FENCE: perturbing EVERY SM input leaves every NATIVE cell BIT-IDENTICAL",
            before == after,
            fault=(before != after),
            detail="SM inputs were set to nonsense and the native column did not move. "
                   "⇒ no native derivation reads an SM value. THIS IS THE GATE THAT MAKES "
                   "THE WHOLE FILE MEAN ANYTHING -- without it, 'the framework predicts X' "
                   "could be the SM's number laundered through my code. (Control: the gate "
                   "compares tuples, so ANY drift in ANY cell fails it.)")

    # ---- the ledger ----------------------------------------------------------------
    print()
    print("=" * 100)
    print("  DERIVED vs ASSIGNED LEDGER -- native column computed from the carrier ALONE")
    print("=" * 100)
    for obs, nat, sm, verdict in rows:
        print("\n  %s" % obs.upper())
        print("    NATIVE : %s" % nat)
        print("    SM     : %s" % sm)
        print("    VERDICT: %s" % verdict)
    print()
    from collections import Counter
    tally = Counter(v for _, _, _, v in rows)
    print("  TALLY (%d rows):" % len(rows))
    for v, n in tally.most_common():
        print("    %-34s %d" % (v, n))
    assert sum(tally.values()) == len(rows), "verdicts do not sum to the row count"

    R.note("⇒ THE MODEL-LEVEL READING",
           "the framework DERIVES what the SM ASSIGNS (colour count, charge quantisation) and "
           "PREDICTS what the SM leaves free (lepton ratios, Koide). It FAILS exactly where "
           "the SM COMPUTES -- sin^2 theta_W -- and that failure has one cause: THE FRAMEWORK "
           "HAS NO ENERGY SCALE. Every observable that depends on RUNNING is outside it. "
           "121 sigma is not a bad fit, it is a category error.")
    R.note("⚠ WHAT THIS DOES NOT SHOW",
           "that agreement validates the framework. Where the SM is silent, 'we predict and "
           "it does not' is a statement about SCOPE. And the rows where the target entered "
           "the derivation are printed, never scored.")
    R.note("⛔ NO SILICON, NO RTL, NO ORBIT", "a comparison table only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
