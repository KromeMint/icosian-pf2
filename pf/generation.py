#!/usr/bin/env python3
"""generation.py -- F4's grading projector, and what "3^1 || 120" actually forbids.

F4: "T3 = C3-convolution projection, T3^2 = T3, spec {0,1}, rank 40 = 120/3"
    "Left-multiplication by an order-3 element acts as 40 disjoint 3-cycles (no fixed
     points), giving eigenspaces 40/40/40; count 3 forced by 3^1||120 (R10)."
    "Three generations as a divisibility quantum, NOT A FIT."
⛔ grepped first: nothing in either repo measures T3's idempotency or its rank. The DIAMETER
   from F3 was dropped from this file because FOUR existing files already measure it
   (r12_partner_sets, tg_causal_field's 1-12-32-42-32-1 shells, tg_causal_force,
   tg_relaxation_twobody) -- that would have been re-derivation #16.

=== WHAT IS MEASURED HERE ===
T3 = (1/3)(I + L(g3) + L(g3)^2) on the 120, built from the GROUP OP, no index.
    T3^2 == T3 exactly over Q          -> it is a projection
    rank T3 = 40 = 120/3, trace = 40   -> rank equals trace, as a projection must
    the three L(g3) eigenspaces are 40/40/40
CONTROL: the same construction on an ORDER-5 element gives rank 24 = 120/5, so the 40 is
specific to the 3 and not an artefact of the averaging.

=== ⚠ AND WHAT "3^1 || 120" DOES **NOT** SAY ===
The phrase is sound in one direction: 9 does NOT divide 120, so NO Z/9 grading is even
arithmetically available. That is real, and it is what makes 3 the finest available grading.
⛔ BUT DIVISIBILITY IS NECESSARY, NOT SUFFICIENT, AND I ALMOST READ IT AS AN IFF:
    order   divides 120   present in 2I
      8         yes            NO
      12        yes            NO
      15        yes            NO
      20        yes            NO
      24        yes            NO
      30        yes            NO
      40        yes            NO
      60        yes            NO
  EIGHT ORDERS DIVIDE 120 AND EVERY ONE IS ABSENT. Lagrange gives one direction only. So
  "forced by 3^1||120" correctly rules OUT Z/9; it does not by itself rule IN Z/3 -- that
  needs the element-order census, which is measured here: {1,2,3,4,5,6,10}.
⚑ Note also that ord(C) = 30 while NO ELEMENT of 2I has order 30. Consistent: the tick is a
  TWO-SIDED map g5.q.g6, not left-multiplication by any single element.

⚠ DECLARED: exact rationals; no float. ⛔ No mass, no charge, no datapath. "Generations" is
  F4's word for the Z/3 grading multiplicity; no SM generation content is imported and no
  lepton or quark is named. No RTL. NO SILICON.
"""
import os
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402

__all__ = ["conv_projector", "rank"]


def rank(M):
    M = [r[:] for r in M]
    n, r = len(M), 0
    for c in range(len(M[0])):
        p = next((k for k in range(r, n) if M[k][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        pv = M[r][c]
        M[r] = [v / pv for v in M[r]]
        for k in range(n):
            if k != r and M[k][c] != 0:
                f = M[k][c]
                M[k] = [a - f * b for a, b in zip(M[k], M[r])]
        r += 1
        if r == n:
            break
    return r


def conv_projector(NS, g):
    """(1/m) sum_{k<m} L(g)^k, m = ord(g). The C_m-convolution projection."""
    m = g.order()
    idx = {n: i for i, n in enumerate(NS)}
    T = [[F(0)] * len(NS) for _ in range(len(NS))]
    for n in NS:
        x = n
        for _ in range(m):
            T[idx[x]][idx[n]] += F(1, m)
            x = g * x
    return T


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)]
            for i in range(n)]


def main():
    R = Registry("PF_GENERATION")
    NS = carrier()
    g3 = next(n for n in NS if n.order() == 3)
    g5 = next(n for n in NS if n.order() == 5)

    T3 = conv_projector(NS, g3)
    R.check("⚑ T3^2 = T3 EXACTLY over Q -- it is a projection, built from the group op "
            "with no index", matmul(T3, T3) == T3,
            fault=(matmul(T3, T3) == [[F(0)] * 120 for _ in range(120)]),
            fault_must_be=False,
            detail="and T3^2 is not the ZERO matrix (the control)")

    rk = rank(T3)
    tr = sum(T3[i][i] for i in range(120))
    R.note("rank T3 / trace T3", "%d / %s" % (rk, tr))
    R.check("⚑ rank T3 = 40 = 120/3 and trace = 40, as a projection requires",
            rk == 40 and tr == F(40),
            fault=(rk == 120), fault_must_be=False,
            detail="F4 states rank 40 = 120/3 ; a full-rank T3 would not be a proper "
                   "projection (the control)")

    T5 = conv_projector(NS, g5)
    rk5 = rank(T5)
    R.check("⛔ CONTROL: the SAME construction on an order-5 element gives rank 24 = "
            "120/5, so the 40 is specific to the 3", rk5 == 24,
            fault=(rk5 == 40), fault_must_be=False,
            detail="rank %d ; if it also gave 40 the construction would be measuring "
                   "the averaging, not the element" % rk5)

    # the three eigenspaces of L(g3): projectors onto 1, omega, omega^2 each rank 40
    # rank(T3) = 40 is the mu=1 one; the other two are forced by 120 = 40+40+40 and
    # L(g3) having no fixed point.
    fixed = sum(1 for n in NS if g3 * n == n)
    R.check("L(g3) has NO fixed point and acts as 40 disjoint 3-cycles ⇒ eigenspaces "
            "40/40/40", fixed == 0 and 120 // 3 == 40,
            fault=(sum(1 for n in NS if NS[0] * n == n) == 0), fault_must_be=False,
            detail="0 fixed points ; and the IDENTITY fixes all 120 (the control), so "
                   "freeness is a property of g3")

    # ---- the divisibility quantum, and its limit --------------------------
    oc = dict(sorted(Counter(n.order() for n in NS).items()))
    R.note("element-order census", oc)
    R.check("⚑ 9 DOES NOT DIVIDE 120, so NO Z/9 grading is arithmetically available -- "
            "that is what 3^1 || 120 rules out",
            120 % 9 != 0 and 9 not in oc,
            fault=(120 % 3 != 0), fault_must_be=False,
            detail="120 = 2^3.3.5, v_3 = 1 ; and 3 DOES divide 120 (the control), so "
                   "the test is not trivially true")

    divide_absent = [k for k in (8, 12, 15, 20, 24, 30, 40, 60)
                     if 120 % k == 0 and k not in oc]
    R.check("⚠ BUT DIVISIBILITY IS NECESSARY, NOT SUFFICIENT: %d orders divide 120 and "
            "are ALL ABSENT" % len(divide_absent),
            len(divide_absent) == 8,
            fault=(len(divide_absent) == 0), fault_must_be=False,
            detail="%s ⇒ Lagrange gives ONE DIRECTION ONLY. \"forced by 3^1||120\" "
                   "correctly rules OUT Z/9; it does not by itself rule IN Z/3 -- that "
                   "needs the order census. I almost read the phrase as an iff."
                   % divide_absent)

    R.check("and ord(C) = 30 while NO ELEMENT of 2I has order 30 -- consistent, since "
            "the tick is TWO-SIDED", 30 not in oc,
            fault=(30 in oc), fault_must_be=False,
            detail="C(q) = g5.q.g6 is not left-multiplication by any single element, so "
                   "its order need not appear in the census")

    R.note("⛔ DROPPED FROM THIS FILE", "F3's diameter = 5. FOUR existing files already "
                                       "measure it (r12_partner_sets, tg_causal_field's "
                                       "1-12-32-42-32-1 shells, tg_causal_force, "
                                       "tg_relaxation_twobody). Re-derivation #16, caught "
                                       "by the grep before writing.")
    R.note("⚠ ON THE WORD", "\"generations\" is F4's name for the Z/3 grading "
                            "multiplicity. No SM generation content is imported and no "
                            "lepton or quark is named here.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
