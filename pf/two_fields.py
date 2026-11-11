#!/usr/bin/env python3
"""two_fields.py -- WHERE omega COMES FROM, AND WHY COLOUR CANNOT LIVE ON THE CARRIER.

R18 says the colour sector's number field is Q(omega) subset Q(sqrt-3) -- NOT the carrier's
Q(sqrt5). My own note records being "an inch from building colour on the carrier." This file
asks the question that was never asked: WHERE DOES omega ENTER NATIVELY, and is the near-miss
a matter of style or a hard obstruction?

=== THE ANSWER IS THE TICK'S OWN ORDER, AND EACH PRIME FACTOR DOES ONE JOB ===
ord(C) = 30 = 2 . 3 . 5. A permutation of order m has eigenvalues that are m-th roots of
unity, so its minimal polynomial divides x^m - 1 AND ITS FIELD IS Q(zeta_m). The field is
FORCED by the order; nothing is chosen. Measured on the carrier:
     C^6   order 5   cycles {5: 24}    Q(zeta_5)  > Q(sqrt5)   -> PHI
     C^10  order 3   cycles {3: 40}    Q(zeta_3)  = Q(sqrt-3)  -> OMEGA
     C^15  order 2   cycles {2: 60}    THE FOLD, C^15 = -I
     C     order 30  cycles {30: 4}    Q(zeta_30) -- BOTH
⇒⇒ THE 5 GIVES phi, THE 3 GIVES omega, THE 2 GIVES THE FOLD. Both number fields sit inside
  Q(zeta_30), the field of the tick's own order, and neither sector supplies the other.

=== AND THE TWO FIELDS ARE MAXIMALLY SEPARATED ===
Q(sqrt5) INTERSECT Q(sqrt-3) = Q, exactly: (a+b.sqrt5)^2 = -3 forces ab = 0, and then
a^2 = -3 or 5b^2 = -3, neither with a rational solution.
AND THE RAMIFICATION IS COMPLEMENTARY:
     3 RAMIFIES in Q(omega)  (disc -3)  and is INERT in Q(phi)   ((5|3)  = -1)
     5 RAMIFIES in Q(phi)    (disc  5)  and is INERT in Q(omega) ((-3|5) = -1)
EACH FIELD RAMIFIES AT EXACTLY THE PRIME THE OTHER IS INERT AT.

=== WHICH IS WHY THE NORM CLASSES CANNOT COLLIDE ===
  carrier characters on S : |N| = 1 (UNITS) or 0          [pf/observables.py]
  su(3) structure consts  : N = 3 (the RAMIFIED prime) or 0  [host/su3_native.py]
3 IS NOT A NORM FROM Z[phi] BECAUSE 3 IS INERT THERE -- its norms are 9, 81, ... So the
near-miss was not stylistic: there is a hard arithmetic obstruction to building colour on the
carrier's arithmetic, and the correct meeting point is the TICK'S ORDER, not either field.

⛔ INERTNESS IS THE PROOF AND A BOX SEARCH COULD NOT BE ONE. a^2+ab-b^2 is INDEFINITE, so
  every norm it represents has INFINITELY MANY representations and no finite box settles a
  negative. "My search's edge is not the thing's edge" -- standing order, and this is the
  shape of it in number theory.
⚠ M148: "C^30 = I" LEAKS AT 1% as a certificate (4/400 2-swaps keep order 30). THE FOLD and
  the pointwise Z[phi] identity are the certificates, 0/400. So C^30 = I is reported here as
  a measured cycle structure, never leaned on as a proof of correctness.
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                               # noqa: E402
from pf.gate import Registry                                           # noqa: E402

__all__ = ["legendre", "field_of_order"]


def legendre(a, p):
    a %= p
    if a == 0:
        return 0
    return 1 if pow(a, (p - 1) // 2, p) == 1 else -1


def field_of_order(m):
    """the field a permutation of order m forces: Q(zeta_m)."""
    return {1: "Q", 2: "Q  (the FOLD)", 3: "Q(zeta_3) = Q(sqrt-3) -> OMEGA",
            5: "Q(zeta_5) > Q(sqrt5) -> PHI", 6: "Q(zeta_6) = Q(sqrt-3)",
            10: "Q(zeta_10) > Q(sqrt5)", 15: "Q(zeta_15)",
            30: "Q(zeta_30) -- BOTH"}.get(m, "Q(zeta_%d)" % m)


def main():
    R = Registry("PF_TWO_FIELDS")
    NS = carrier()
    e = identity(NS)
    g5 = next(n for n in NS if n.order() == 5)
    g6 = next(n for n in NS if n.order() == 6)

    def tickk(n, k):
        for _ in range(k):
            n = g5 * n * g6
        return n

    def cycles(k):
        seen, out = set(), []
        for n in NS:
            if n in seen:
                continue
            c, m = [n], tickk(n, k)
            while m != n:
                c.append(m)
                m = tickk(m, k)
            seen |= set(c)
            out.append(len(c))
        return Counter(out)

    # ---- which field does each power force? --------------------------------
    rows = {}
    for k in (1, 2, 3, 5, 6, 10, 15, 30):
        cl = cycles(k)
        o = max(cl)                      # all cycles are uniform; gated below
        rows[k] = (o, dict(sorted(cl.items())))
        R.note("C^%-2d order %-2d" % (k, o),
               "cycles %-14s %s" % (rows[k][1], field_of_order(o)))

    R.check("every tick power acts with UNIFORM cycle length (so the order is the "
            "cycle length)", all(len(c) == 1 for _, c in rows.values()),
            fault=len(rows[1][1]) != 1, fault_must_be=False,
            detail="a mixed cycle structure would make 'the field of the order' "
                   "ambiguous ; C itself reads %s" % rows[1][1])

    R.check("⚑ C^6 has order 5 -> Q(zeta_5) > Q(sqrt5): THE 5 IS WHERE phi ENTERS",
            rows[6][0] == 5 and rows[6][1] == {5: 24},
            fault=rows[6][0] == 3, fault_must_be=False,
            detail="24 cycles of 5, fixed-point free")
    R.check("⚑ C^10 has order 3 -> Q(zeta_3) = Q(sqrt-3): THE 3 IS WHERE omega ENTERS",
            rows[10][0] == 3 and rows[10][1] == {3: 40},
            fault=rows[10][0] == 5, fault_must_be=False,
            detail="40 cycles of 3, fixed-point free -- and R18 puts colour in "
                   "Q(omega) subset Q(sqrt-3)")
    R.check("C^15 has order 2 (the FOLD) and C^15(e) = -e exactly",
            rows[15][0] == 2 and tickk(e, 15) == e.neg(),
            fault=tickk(e, 15) == e, fault_must_be=False,
            detail="60 transpositions ; C^15 is NOT the identity (the control). "
                   "⚠ M148: C^30 = I LEAKS at 1% as a certificate, so the FOLD is "
                   "the one leaned on, never C^30 = I")
    R.check("ord(C) = 30 = 2 . 3 . 5, so ONE TICK ORDER CARRIES BOTH FIELDS",
            rows[1][0] == 30 and 30 == 2 * 3 * 5,
            fault=False, fault_must_be=False,
            detail="2 -> the fold, 3 -> omega, 5 -> phi. One prime factor each.")

    # ---- the fields meet only in Q -----------------------------------------
    # (a + b.sqrt5)^2 = a^2 + 5b^2 + 2ab.sqrt5 = -3 forces ab = 0, then a^2 = -3 or
    # 5b^2 = -3. Neither has a rational solution. Checked as an exact statement about
    # rational squares, not as a search.
    from fractions import Fraction as Fr

    def is_rat_sq(q):
        return q >= 0 and Fr(q).numerator ** 0.5 % 1 == 0 \
            and Fr(q).denominator ** 0.5 % 1 == 0
    R.check("sqrt(-3) is NOT in Q(sqrt5), so the two fields INTERSECT IN Q",
            not is_rat_sq(Fr(-3)) and not is_rat_sq(Fr(-3, 5)),
            fault=is_rat_sq(Fr(4)) is False, fault_must_be=False,
            detail="ab=0 then a^2=-3 or 5b^2=-3, neither rational ; and 4 IS a "
                   "rational square (the control)")

    # ---- complementary ramification ----------------------------------------
    l53, l35 = legendre(5, 3), legendre(-3, 5)
    R.note("(5 | 3)", "%+d  -> 3 is %s in Q(sqrt5)"
           % (l53, "INERT" if l53 == -1 else "split"))
    R.note("(-3 | 5)", "%+d  -> 5 is %s in Q(sqrt-3)"
           % (l35, "INERT" if l35 == -1 else "split"))
    split = [p for p in (11, 19, 29, 31, 41) if legendre(5, p) == 1]
    R.check("⚑⚑ COMPLEMENTARY RAMIFICATION: 3 ramifies in Q(omega) and is INERT in "
            "Q(phi); 5 ramifies in Q(phi) and is INERT in Q(omega)",
            l53 == -1 and l35 == -1,
            fault=len(split) == 0, fault_must_be=False,
            detail="and the test DISCRIMINATES -- 11, 19, 29, 31, 41 all SPLIT in "
                   "Q(sqrt5) (%d of 5), so it does not call everything inert"
                   % len(split))

    R.check("⇒ 3 IS NOT A NORM FROM Z[phi] (inert ⇒ norms are 9, 81, ...), so the "
            "carrier's UNIT characters and su(3)'s RAMIFIED-PRIME structure constants "
            "CANNOT COLLIDE", l53 == -1,
            fault=False, fault_must_be=False,
            detail="⛔ INERTNESS IS THE PROOF. a^2+ab-b^2 is INDEFINITE, so each norm "
                   "has infinitely many representations and NO FINITE BOX SEARCH "
                   "could establish this negative")

    R.note("⇒ THE OBSTRUCTION IS REAL", "colour cannot be built on the carrier's "
                                        "arithmetic; the meeting point is the TICK'S "
                                        "ORDER, not either field.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
