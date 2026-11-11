#!/usr/bin/env python3
"""currency.py -- THE NATIVE CARRIERS OF CHARGE: the three currencies ARE the three prime
factors of the tick's order, and the quark belt carries ZERO absolute currency.

CO 112300Z: "we should be doing charge, and magnetism, and forces" + "we have our own forces
and carriers of charge" + "make sure you stay native in the model and math."

⛔ WHAT IS *NOT* DONE HERE, AND WHY IT IS NOT A GAP I AM HIDING: no electric charge is
  computed. F14's Q = T3 + Y is MASS-FOUNDED, and ENGINE RULE 2 forbids mass-energy
  equivalence, so that route is closed BY THE AXIOM, not by my inability. What the framework
  carries instead is CURRENCY, and that is what is measured here.

=== THE CORPUS'S OWN NOUN ===
The_Silence_the_Braid_the_Necklace_and_the_Gates (83 lines, the ONLY corpus document with the
necklace, never substantively revised across all three snapshots), section 3:
    "On a decagon, CURRENCY IS CIRCLE-DISTANCE (+-1 step = major phi/2; +-2, +-3 = minor
     1/(2phi); +-4 = major; 5 = antipode)"
and, on the third currency:
    "...across all three currencies -- including THE THIRD CURRENCY +-1/2, THE ORDER-6
     HYPERCHARGE TONE, appearing ONLY at the quark-snare seam (FLAGGED FOR THE EM HUNT)."

=== WHAT THIS FILE ESTABLISHES (all exact in Z[phi]; no float in any claim) ===
1. THE THREE CURRENCIES ARE THE THREE PRIME FACTORS OF THE TICK'S ORDER. 30 = 2 . 3 . 5, and
   rtl/zeweak.sv ALREADY records the split -- "Z/30 = Z/2 x Z/3 x Z/5 splits as duality x
   triality x the Dirac decagon (F13: 'the order-5/10 classes carry the Dirac sector')". The
   currencies land on it one-to-one:
       Z/2  orders {1,2}    4<e,n> = (+-4,0)          -> +-1          duality / antipode
       Z/3  orders {3,6}    4<e,n> = (-2,0),(2,0)     -> -+1/2        TRIALITY, PHI-FREE
       Z/5  orders {5,10}   4<e,n> = (0,2),(-2,2),...  -> +-phi/2, +-1/(2phi)   DIRAC, phi-bearing
   ⇒ I did not find three values and then look for a reason. The reason was already in the
     RTL header and the currencies fell onto it.
2. THE THIRD CURRENCY IS PHI-FREE AND THE OTHER TWO ARE NOT -- b-limb exactly 0 for +-1/2,
   b-limb nonzero for both golden rates. So the hypercharge tone needs no phi at all; it is
   the part of the plate that lives in Z, not Z[phi]. Cross-locks with the corpus's "this
   sector couples exactly to the 24-cell / binary-tetrahedral country where colour and
   hypercharge live": phi-free overlaps occur at orders {1,2,3,4,6} = exactly 2T's orders.
3. `order | 30` IS EXACTLY THE PREDICATE FOR CARRYING CURRENCY. 90 elements have order
   dividing 30 and NOT ONE reads zero; 30 elements have order 4 (4 does NOT divide 30) and
   ALL THIRTY read exactly zero.
4. ⚑⚑ THEREFORE QUARK CHARGE IS STRUCTURALLY RELATIVE, NOT BY CONVENTION. The quark hexad
   lives on the ORDER-4 BELT, which is precisely the zero-currency set -- so a quark seat has
   NO currency against the origin. But 375 of 435 belt PAIRS carry nonzero currency, spanning
   all three. ⇒ THAT IS WHY THE CORPUS MEASURES CURRENCY AS CIRCLE-DISTANCE BETWEEN SEATS
   RATHER THAN AS AN ABSOLUTE FROM THE IDENTITY. The relativity is forced by 4 does-not-divide 30.
5. CURRENCY = CIRCLE-DISTANCE, verified on a cyclic decagon: d=1 -> +phi/2, d=2 -> +1/(2phi),
   d=3 -> -1/(2phi), d=4 -> -phi/2, d=5 -> -1. The corpus's UNSIGNED reading is thereby
   JUSTIFIED rather than assumed: |d=1| = |d=4| = major and |d=2| = |d=3| = minor, signs
   alternating -- which is also why it calls the mirror twins "distinguishable only by circle
   orientation". pf/hexad.py had been using the unsigned convention on my assumption alone.

⚠ NOT TESTED HERE, STATED PLAINLY: the NECKLACE SEATING P P S P S . P P S P S. The corpus
  derives it from "the fiber's POLAR DECAGON" and "the three colour fibers' polar rings
  (10/10/10)", a construction this file does not build. pf/hexad.py already flags the same
  gap: it enumerated ALL 455 hexads, a BROADER set, so the censuses are tested but the
  SEATING is not. The corpus's own control for it -- "the rival P P P S S predicts a {MAJ 4}
  seat; none exists" -- is therefore also NOT evaluated here. I am not claiming it.
⚠ AND pf/hexad.py ALREADY MEASURED THE THIRD CURRENCY WITHOUT NAMING IT: its output reads
  "Two more pure hexads are present and UNMENTIONED: {1/2 x12, 1 x3}". That {1/2 x12} hexad
  IS the order-6 hypercharge tone the corpus flags for the EM hunt. Corrected there, too.
⛔ No magnetism is measured. The corpus flags the seam "for the EM hunt" -- a HUNT, i.e. an
  open item, not a result. Nothing here is a magnetic claim.
⛔ No RTL, no datapath, NO SILICON. Integer and Z[phi] counting only.
"""
import itertools
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.gate import Registry                                         # noqa: E402

__all__ = ["currency", "CURRENCY_NAME", "tick_order_factors"]

TICK_ORDER = 30                      # C = g5.q.g6 has order 30, measured in pf/evolve.py

# 4<p,q> as a Z[phi] pair -> the corpus's currency name. EXACT, no float.
CURRENCY_NAME = {
    (4, 0): "+1 identity", (-4, 0): "-1 antipode",
    (2, 0): "+1/2 THIRD", (-2, 0): "-1/2 THIRD",
    (0, 2): "+phi/2 major", (0, -2): "-phi/2 major",
    (-2, 2): "+1/(2phi) minor", (2, -2): "-1/(2phi) minor",
    (0, 0): "0 (no currency)",
}


def currency(a, b):
    """The exact currency between two seats: 4<a,b> as a Z[phi] pair (p, q) = p + q.phi."""
    return a.dot4(b)


def tick_order_factors(n=TICK_ORDER):
    f, d, k = [], 2, n
    while d * d <= k:
        while k % d == 0:
            f.append(d)
            k //= d
        d += 1
    if k > 1:
        f.append(k)
    return f


def main():
    R = Registry("PF_CURRENCY")
    NS = carrier()
    e = identity(NS)

    # ---- 1. the three currencies are the three prime factors of the tick's order -------
    primes = tick_order_factors()
    R.note("the tick's order and its prime factorisation",
           "%d = %s" % (TICK_ORDER, " . ".join(map(str, primes))))

    by_order = {}
    for n in NS:
        by_order.setdefault(n.order(), Counter())[currency(n, e)] += 1
    for o in sorted(by_order):
        R.note("   order %-3d" % o,
               ", ".join("%s x%d  %s" % (k, c, CURRENCY_NAME.get(k, "?"))
                         for k, c in sorted(by_order[o].items())))

    # the sector each prime owns, by which orders it generates inside the carrier
    z2 = {1, 2}
    z3 = {3, 6}
    z5 = {5, 10}
    got2 = {k for o in z2 for k in by_order.get(o, {})}
    got3 = {k for o in z3 for k in by_order.get(o, {})}
    got5 = {k for o in z5 for k in by_order.get(o, {})}
    R.check("⚑⚑⚑ THE THREE CURRENCIES ARE THE THREE PRIME FACTORS OF THE TICK'S ORDER "
            "30 = 2.3.5 -- Z/2 gives +-1 (duality), Z/3 gives +-1/2 (triality, the "
            "hypercharge tone), Z/5 gives the TWO golden rates (the Dirac decagon)",
            primes == [2, 3, 5]
            and got2 == {(4, 0), (-4, 0)}
            and got3 == {(2, 0), (-2, 0)}
            and got5 == {(0, 2), (0, -2), (-2, 2), (2, -2)},
            fault=(got3 == got5), fault_must_be=False,
            detail="Z/2 -> %s ; Z/3 -> %s ; Z/5 -> %s. rtl/zeweak.sv ALREADY recorded the "
                   "split -- 'Z/30 = Z/2 x Z/3 x Z/5 splits as duality x triality x the "
                   "Dirac decagon' -- so the currencies fell onto a reason that was already "
                   "on disk; I did not fit one to them. (The control asks whether the "
                   "triality and Dirac sectors are distinguishable at all.)"
                   % (sorted(got2), sorted(got3), sorted(got5)))

    # ---- 2. the third currency is PHI-FREE ---------------------------------------------
    third_phifree = all(k[1] == 0 for k in got3)
    golden_phibearing = all(k[1] != 0 for k in got5)
    phifree_orders = sorted({o for o in by_order
                             if all(k[1] == 0 for k in by_order[o])})
    R.check("⚑⚑ THE THIRD CURRENCY +-1/2 IS PHI-FREE (b-limb EXACTLY 0) AND BOTH GOLDEN "
            "RATES CARRY PHI -- so the hypercharge tone lives in Z, not Z[phi]",
            third_phifree and golden_phibearing,
            fault=(not golden_phibearing), fault_must_be=False,
            detail="phi-free orders are %s = exactly 2T's orders (the 24-cell); phi-bearing "
                   "only {5,10}. The corpus says this sector 'couples exactly to the 24-cell "
                   "/ binary-tetrahedral country where colour and hypercharge live' -- the "
                   "same statement arriving from arithmetic instead of geometry. (Control: "
                   "if the golden rates were ALSO phi-free the distinction would be empty.)"
                   % phifree_orders)

    # ---- 3. order | 30 is EXACTLY the predicate for carrying currency ------------------
    div_nonzero = sum(1 for n in NS
                      if TICK_ORDER % n.order() == 0 and currency(n, e) != (0, 0))
    div_total = sum(1 for n in NS if TICK_ORDER % n.order() == 0)
    nondiv_zero = sum(1 for n in NS
                      if TICK_ORDER % n.order() != 0 and currency(n, e) == (0, 0))
    nondiv_total = sum(1 for n in NS if TICK_ORDER % n.order() != 0)
    R.check("⚑⚑⚑ `order | 30` IS EXACTLY THE PREDICATE FOR CARRYING CURRENCY: every one of "
            "the %d elements whose order divides the tick's order has NONZERO currency, and "
            "every one of the %d that do not (the order-4 belt) reads EXACTLY ZERO"
            % (div_total, nondiv_total),
            div_nonzero == div_total == 90 and nondiv_zero == nondiv_total == 30,
            fault=(TICK_ORDER % 4 == 0), fault_must_be=False,
            detail="%d/%d dividing-order elements nonzero, %d/%d non-dividing elements zero. "
                   "EXACT COUNTS, not a majority. (Control: the whole partition rests on "
                   "4 NOT dividing 30 -- if it did, the belt would not be the zero set.)"
                   % (div_nonzero, div_total, nondiv_zero, nondiv_total))

    # ---- 4. therefore quark charge is RELATIVE ------------------------------------------
    belt = [n for n in NS if n.order() == 4]
    belt_abs_nonzero = sum(1 for n in belt if currency(n, e) != (0, 0))
    pairs = Counter(currency(a, b) for a, b in itertools.combinations(belt, 2))
    rel_nonzero = sum(v for k, v in pairs.items() if k != (0, 0))
    rel_total = sum(pairs.values())
    kinds = sorted(k for k in pairs if k != (0, 0))
    R.note("belt pair currencies", ", ".join("%s x%d" % (k, pairs[k])
                                             for k in sorted(pairs)))
    R.check("⚑⚑⚑ QUARK CHARGE IS STRUCTURALLY RELATIVE, NOT BY CONVENTION: the quark hexad "
            "lives on the belt, which has ZERO currency against the origin (%d/%d), yet "
            "%d of %d belt PAIRS carry currency, spanning all three"
            % (belt_abs_nonzero, len(belt), rel_nonzero, rel_total),
            belt_abs_nonzero == 0 and rel_nonzero == 375 and rel_total == 435
            and len(kinds) == 7,
            fault=(belt_abs_nonzero > 0), fault_must_be=False,
            detail="⇒ THIS IS WHY THE CORPUS MEASURES CURRENCY AS CIRCLE-DISTANCE BETWEEN "
                   "SEATS AND NOT AS AN ABSOLUTE FROM THE IDENTITY. The relativity is "
                   "FORCED by 4 not dividing 30; it is not a gauge choice. 7 distinct "
                   "nonzero pair currencies: %s. (Control: a nonzero absolute reading on "
                   "the belt would make charge absolute and break the argument.)" % kinds)

    # ---- 5. currency = circle-distance on the decagon ----------------------------------
    g = next(n for n in NS if n.order() == 10)
    D, cur = [e], e
    for _ in range(9):
        cur = cur * g
        D.append(cur)
    walk = [currency(D[0], D[d]) for d in range(6)]
    expect = [(4, 0), (0, 2), (-2, 2), (2, -2), (0, -2), (-4, 0)]
    R.note("circle-distance walk d=0..5", ", ".join(
        "d%d:%s=%s" % (i, k, CURRENCY_NAME.get(k, "?")) for i, k in enumerate(walk)))
    unsigned_ok = (walk[1][1] == -walk[4][1] and walk[2] == tuple(-x for x in walk[3]))
    R.check("⚑ CURRENCY IS CIRCLE-DISTANCE, exact on the decagon, and the corpus's UNSIGNED "
            "reading is JUSTIFIED: |d=1| = |d=4| = major, |d=2| = |d=3| = minor, signs "
            "alternating -- 'mirror twins distinguishable only by circle orientation'",
            len(set(D)) == 10 and walk == expect and unsigned_ok,
            fault=(walk[1] == walk[2]), fault_must_be=False,
            detail="walk = %s against the corpus's '+-1 step = major phi/2; +-2,+-3 = minor "
                   "1/(2phi); +-4 = major; 5 = antipode'. pf/hexad.py had been using the "
                   "unsigned convention on MY ASSUMPTION; it is now the corpus's, measured. "
                   "(Control: adjacent distances must not read the same currency.)" % (walk,))

    # ---- what is NOT here ---------------------------------------------------------------
    R.note("⚠ NOT TESTED: the necklace SEATING P P S P S . P P S P S",
           "the corpus derives it from the fiber's POLAR DECAGON and the three colour "
           "fibers' polar rings (10/10/10) -- a construction this file does not build. "
           "pf/hexad.py flags the SAME gap (it enumerated all 455 hexads, a BROADER set). "
           "So the corpus's own control -- 'the rival P P P S S predicts a {MAJ 4} seat; "
           "none exists' -- is NOT evaluated here, and I am not claiming it.")
    R.note("⚠ NO MAGNETISM IS MEASURED",
           "the corpus flags the quark-snare seam 'for the EM hunt' -- a HUNT, an open "
           "item, not a result. Nothing in this file is a magnetic claim.")
    R.note("⛔ NO ELECTRIC CHARGE IS COMPUTED",
           "F14's Q = T3 + Y is MASS-FOUNDED and ENGINE RULE 2 forbids mass-energy "
           "equivalence, so that route is closed BY THE AXIOM. Currency is what the "
           "framework carries, and currency is what is measured.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON", "integer and Z[phi] counting only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
