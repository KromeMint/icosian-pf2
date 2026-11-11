#!/usr/bin/env python3
"""kernel.py -- THE KERNEL IDENTITY, verified by exact rank on the 120-node walk.

Corpus line 275 (THEOREM): "the 5-plet carries the only zero walk eigenvalue; its
25-dimensional isotypic block is the ENTIRE kernel of the tick (walk rank 95 = 120 - 25),
so det = 0, the strict H-theorem, and the massless matter floor are one fact -- what
adjacency cannot see it cannot weigh, and cannot un-happen."

⛔ WHY THIS NEEDED ITS OWN MEASUREMENT. pf/observables.py measured lambda_5 = 0, which is an
  EIGENVALUE statement on the NINE-CHANNEL reduction. "Rank 95" is a statement about the
  FULL 120-NODE walk, and "the isotypic block IS the kernel" is stronger than "there is a
  zero eigenvalue": a zero eigenvalue of multiplicity 25 could in principle sit anywhere.
  Containment plus equal dimension is what makes it an identity, and neither follows from
  the nine-channel spectrum alone.

=== WHAT IS MEASURED, EXACTLY OVER Q ===
  rank of the 120x120 adjacency                 : 95          (claimed 95)
  kernel dimension                              : 25 = 5^2
  rank of the dim-5 isotypic projector          : 25
  nonzero entries of A . P_5                    : 0 of 14,400
⇒ image(P_5) is contained in ker(A) AND has the same dimension, so ker(A) = image(P_5)
  EXACTLY. The 25-dimensional dim-5 isotypic block IS the entire kernel.
⇒ det(A) = 0 follows from rank 95 < 120.

=== WHY BOTH MATRICES ARE FUNCTIONS OF x^-1 y, WHICH IS WHY THEY COMMUTE ===
  A[x][y]   = 1 iff x^-1 y is in S            -- the right-Cayley adjacency
  P_d[x][y] = (d/120) . chi_d(x^-1 y)         -- the isotypic projector
Both are convolution operators on the group algebra, built from CONTENT: the inverse is the
quaternion conjugate and the class is found by the group op. NO INDEX, NO TABLE.

⚠ NOT CLAIMED: "the strict H-theorem" is a DYNAMICAL statement about contraction on the
  complement of the kernel. This file verifies the RANK and the KERNEL IDENTITY, and det = 0
  which follows. It does NOT verify the H-theorem, and the corpus's "are one fact" is not
  evidence I have produced for that third clause.
⚠ DECLARED: exact rationals; no float anywhere. ⛔ "Massless matter floor" is the corpus's
  phrase; NO MASS ENTERS HERE -- F15's audit reads "clean (NO MASS INPUT)" and the dim-5
  weight is a DIMENSIONLESS spectral zero. No RTL. NO SILICON.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.colour import character_table                                 # noqa: E402
from pf.field import Carrier9                                         # noqa: E402
from pf.gate import Registry                                          # noqa: E402

__all__ = ["adjacency", "isotypic", "rank"]


def rank(M):
    """exact rank over Q by Gauss-Jordan. No tolerance, no pivoting heuristic."""
    M = [row[:] for row in M]
    n, m, r = len(M), len(M[0]), 0
    for c in range(m):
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


def adjacency(C, inv):
    S = set(C.S)
    return [[F(1) if (inv[x] * y) in S else F(0) for y in C.nodes] for x in C.nodes]


def isotypic(C, inv, d, ch):
    """P_d[x][y] = (d/120) chi_d(x^-1 y). Rational entries when chi_d is rational."""
    return [[F(d, 120) * F(ch[C.rep[inv[x] * y]].p) for y in C.nodes] for x in C.nodes]


def main():
    R = Registry("PF_KERNEL")
    C = Carrier9()
    dims, chis = character_table(C)
    inv = {n: n.conj() for n in C.nodes}      # unit quaternions: inverse = conjugate

    R.check("the inverse is the quaternion CONJUGATE on all 120 (so x^-1 y is content, "
            "not a lookup)",
            all((inv[n] * n) == C.e for n in C.nodes),
            fault=all((n * n) == C.e for n in C.nodes), fault_must_be=False,
            detail="and n.n is NOT the identity in general (the control)")

    A = adjacency(C, inv)
    rA = rank(A)
    R.note("rank of the 120x120 adjacency over Q", rA)
    R.note("kernel dimension", 120 - rA)
    R.check("⚑ WALK RANK IS 95 = 120 - 25, so det = 0 -- as line 275 states",
            rA == 95 and 120 - rA == 25,
            fault=(rA == 120), fault_must_be=False,
            detail="a full-rank walk would have an empty kernel and no massless "
                   "floor (the control)")

    i5 = next(k for k, d in enumerate(dims) if d == 5)
    ch5 = chis[i5]
    R.check("chi_5 is RATIONAL on every class, so the projector is exactly rational",
            all(c.q == 0 for c in ch5),
            fault=all(c.q == 0 for c in chis[1]), fault_must_be=False,
            detail="chi for a dim-2 irrep is NOT rational -- it carries phi (the control)")

    P5 = isotypic(C, inv, 5, ch5)
    rP = rank(P5)
    R.check("the dim-5 isotypic projector has rank 5^2 = 25", rP == 25,
            fault=(rP == 5), fault_must_be=False,
            detail="multiplicity in the regular rep is dim^2, NOT dim (the control)")

    bad = 0
    for i in range(120):
        row = A[i]
        for j in range(120):
            if sum(row[k] * P5[k][j] for k in range(120)) != 0:
                bad += 1
    R.check("⚑⚑ A . P_5 = 0 EXACTLY, all 14,400 entries", bad == 0,
            fault=False, fault_must_be=False,
            detail="%d nonzero ; so image(P_5) is INSIDE ker(A)" % bad)

    R.check("⇒ THEREFORE ker(A) = image(P_5): containment PLUS equal dimension makes it "
            "an IDENTITY, not an inclusion",
            bad == 0 and rP == 120 - rA,
            fault=False, fault_must_be=False,
            detail="rank(P_5) = %d and dim ker(A) = %d -- equal, so the 25-dim dim-5 "
                   "isotypic block IS the entire kernel" % (rP, 120 - rA))

    # control: the trivial projector is NOT annihilated
    P1 = [[F(1, 120)] * 120 for _ in range(120)]
    nz = sum(1 for i in range(3) for j in range(3)
             if sum(A[i][k] * P1[k][j] for k in range(120)) != 0)
    R.check("⛔ CONTROL: A does NOT annihilate the TRIVIAL projector", nz == 9,
            fault=(nz == 0), fault_must_be=False,
            detail="%d of 9 probed entries nonzero -- A kills the 5-block and nothing "
                   "else of what it was handed" % nz)

    R.note("⚠ NOT CLAIMED", "the 'strict H-theorem' is a DYNAMICAL contraction statement. "
                            "Rank, the kernel identity and det = 0 are verified here; the "
                            "H-theorem is NOT, and 'are one fact' is the corpus's claim, "
                            "not evidence I have produced for that clause.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
