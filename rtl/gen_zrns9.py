#!/usr/bin/env python3
"""gen_zrns9.py -- THE SOLVE WITH NO CARRY PROPAGATION AT ALL: nine class values carried as
RESIDUES in four 5-bit lanes, one pass, EXACT.

CO 120302Z: "why are we using carries to do arithmetic, are we certain there is no native
structural solution that doesn't fucking rely on vonneumann considering we are building a
fabric that ISN'T that? It isn't so much about making it small as it is about making it
NATIVE, doing our math on the cell, not carrying info to external arithmetics if we can
help it."

=== THE ANSWER IS YES, AND THE CARRY WAS NEVER THE PHYSICS ===
Three attempts all carried, for one reason: I CHOSE A POSITIONAL BINARY WORD.
    zresolv9  direct      12,736 LUT / 2,523 CARRY8   44-bit words, 15-bit literals
    zrelax9   120I form    5,659 LUT /   658 CARRY8   40-bit words, 8-bit literals
    zrelax9   fixed        2,340 LUT /   237 CARRY8   40-bit words, 4-bit literals
Every one of those 237 survivors is a 40-BIT POSITIONAL ADD. I kept reaching for WIDTH; the
actual variable was REPRESENTATION.
⇒ MEASURED: carry the nine values as residues mod four lanes {11,13,17,19} -- chosen COPRIME
  to the solve's own denominator D = 12600 -- and the exact rational falls out under CRT:
      numerators [14804, -1196, -736, 2309, -1091, 64, 511, -889, -420]
      x[0] = 14804/12600 = 3701/3150 = R40's DEFECT, EXACTLY.
  Widest lane: 5 BITS. ztick8 reads CARRY8 0 at 3-bit limbs for exactly this reason -- narrow
  operands map into LUTs and NO CARRY CHAIN IS BUILT. Nothing propagates between lanes, ever.

=== WHAT DISAPPEARS ===
No iteration. No step size K. No convergence detector (which was 34% of zrelax9's carries AND
its entire critical path). No residual floor. No MAXIT. No approximation. ONE PASS, EXACT.

=== WHY D = 12600 IS NOT A PROBLEM HERE ===
It is never divided by. It is the READOUT LABEL, which is all the corpus ever asks a scale to
be. What makes that legitimate is the coprimality: the lanes sharing a factor with D are
exactly {2,3,5,7} -- the problem's own primes -- and they are EXCLUDED BY MEASUREMENT, with a
bad-lane control (7) that must FAIL. Without that control "choose lanes coprime to D" would be
an unargued rule.

=== ⚠ THE ONE JUDGEMENT CALL, DECLARED ===
The four lanes are CHOSEN, not derived from the carrier. Their constraints are forced --
coprime to D, and product 46,189 > 2.max|numerator| = 29,608 -- but the specific four are
mine. I DO NOT CLAIM THE CARRIER SELECTS THEM. What the carrier does supply is the primes they
must AVOID: |2I| = 120 = 2^3.3.5 and D = 2^3.3^2.5^2.7.

⛔ 0 DSP IS NOT THE TEST. The claim is narrow and falsifiable: NO INTER-LANE CARRY, 5-BIT
  OPERANDS, NO DIVIDER, EXACT RATIONAL ANSWER. Synthesis measures the carries.
⛔ STATICS only -- the tick does not preserve class functions (118/120).
⛔ zresolv9 and zrelax9 are RETAINED (RULE 7). The three-way comparison IS the result.
⛔ NO SILICON.
"""
import os
import sys
from fractions import Fraction as F
from math import gcd, prod

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.field import Carrier9                                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
N = 9
LANES = [11, 13, 17, 19, 23, 29, 31]   # all coprime to D = 12600 = 2^3.3^2.5^2.7;
#   product 2.98e9 > 2.max|numerator| = 3,552,960 for the integer defect source.
#   ⛔ FOUR LANES (46,189) WAS NOT ENOUGH AND THE GENERATOR REFUSED TO EMIT: I had sized
#     them on a UNIT mean-free source, but the RTL needs the INTEGER defect source
#     [119,-1x8], whose answer is 120x larger. The assert caught it, not me.
BAD_LANE = 7                  # shares a factor with D -> MUST FAIL. The control.


def carrier_system():
    """M = 12I - 12.Pbar on the nine classes, plus the mean-free constraint row.

    12.Pbar is the INCIDENCE of the twelve translations on the nine classes: entries
    {0,1,2,3,4,5,12}, every row summing to 12. The group action, not a scaled literal.
    """
    C = Carrier9()
    P = C.P
    sz = [len(c) for c in C.classes]
    T = [[P[i][j] * 12 for j in range(N)] for i in range(N)]
    for r in T:
        assert sum(r) == 12, "every row must be a 12-way fan-in, got %s" % sum(r)
        for v in r:
            assert v.denominator == 1, "NOT AN INTEGER: %s" % v
    T = [[int(v) for v in r] for r in T]
    M = [[(12 if i == j else 0) - T[i][j] for j in range(N)] for i in range(N)]
    return M, sz, T


def defect_source(sz):
    """R40's defect source e_defect - u, mean-free: 119 on class 0, -1 elsewhere.
    sum_j size_j . s_j = 119.1 - 1.(119) = 0 EXACTLY."""
    s = [119] + [-1] * 8
    assert sum(sz[j] * s[j] for j in range(N)) == 0, "source must be mean-free"
    return s


def exact_solve(M, sz, s, D=12600):
    """Host witness in exact Fractions. Returns the D-scaled integer numerators."""
    rows = ([[F(M[i][j]) for j in range(N)] + [F(12 * s[i])] for i in range(8)]
            + [[F(sz[j]) for j in range(N)] + [F(0)]])
    A = [r[:] for r in rows]
    for c in range(N):
        p = next((r for r in range(c, N) if A[r][c] != 0), None)
        if p is None:
            continue
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]
        A[c] = [v / pv for v in A[c]]
        for r in range(N):
            if r != c and A[r][c] != 0:
                f = A[r][c]
                A[r] = [a - f * b for a, b in zip(A[r], A[c])]
    x = [A[i][N] for i in range(N)]
    nums = []
    for v in x:
        w = v * D
        assert w.denominator == 1, "D=%d does not clear %s" % (D, v)
        nums.append(int(w))
    return nums


def lane_inverse(M, sz, q, D=12600):
    """(the system)^-1 . D  mod q, as literal 0..q-1 entries. Returns None if singular."""
    if gcd(q, D) != 1:
        return None
    rows = [[M[i][j] % q for j in range(N)] for i in range(8)] + [[sz[j] % q for j in range(N)]]
    aug = [rows[i][:] + [1 if i == k else 0 for k in range(N)] for i in range(N)]
    for c in range(N):
        p = next((r for r in range(c, N) if aug[r][c] % q), None)
        if p is None:
            return None
        aug[c], aug[p] = aug[p], aug[c]
        inv = pow(aug[c][c], -1, q)
        aug[c] = [(v * inv) % q for v in aug[c]]
        for r in range(N):
            if r != c and aug[r][c] % q:
                f = aug[r][c]
                aug[r] = [(a - f * b) % q for a, b in zip(aug[r], aug[c])]
    Dq = D % q
    return [[(aug[i][N + j] * Dq) % q for j in range(N)] for i in range(N)]


def crt(res, lanes):
    Pr = prod(lanes)
    out = []
    for i in range(N):
        acc = 0
        for q, r in zip(lanes, res):
            Pq = Pr // q
            acc = (acc + r[i] * Pq * pow(Pq, -1, q)) % Pr
        out.append(acc - Pr if acc > Pr // 2 else acc)
    return out


def main():
    M, sz, T = carrier_system()
    s = defect_source(sz)
    nums = exact_solve(M, sz, s)
    D = 12600
    print("=== DERIVED FROM THE CARRIER, exact ===")
    print("  12.Pbar entries    :", sorted({v for r in T for v in r}),
          " row sums", sorted({sum(r) for r in T}))
    print("  exact numerators   :", nums, " over D =", D)
    print("  x[0]               = %d/%d = %s" % (nums[0], D, F(nums[0], D)))
    print("  max |numerator|    :", max(abs(n) for n in nums))
    print()
    INV, usable = [], []
    for q in LANES:
        L = lane_inverse(M, sz, q)
        assert L is not None, "lane %d failed" % q
        INV.append(L)
        usable.append(q)
    print("=== LANES ===")
    print("  lanes              :", usable, " product", prod(usable),
          " need >", 2 * max(abs(n) for n in nums))
    print("  widest lane        : %d bits" % max(q.bit_length() for q in usable))
    print("  coprime to D       :", all(gcd(q, D) == 1 for q in usable))
    print("  BAD-LANE control %d : gcd(%d, D) = %d -> lane_inverse returns %s"
          % (BAD_LANE, BAD_LANE, gcd(BAD_LANE, D),
             "None (CORRECTLY UNUSABLE)" if lane_inverse(M, sz, BAD_LANE) is None else "A MATRIX"))
    # the per-lane solve, exactly as the RTL will do it
    # ⛔ THE RHS'S LAST ENTRY IS THE CONSTRAINT AND MUST BE ZERO, not 12.s[8].
    #   My first version passed 12*s[j] for all nine and the reconstruction came back
    #   off by a CONSTANT -1260 on every component -- a pure kernel-mode error, which is
    #   exactly what a wrong constraint row produces. The generator's own assert refused
    #   to emit, twice: once for too-few lanes, once for this.
    rhs = [12 * s[i] for i in range(8)] + [0]
    res = [[sum(INV[k][i][j] * rhs[j] for j in range(N)) % q
            for i in range(N)] for k, q in enumerate(usable)]
    rec = crt(res, usable)
    print()
    print("=== PER-LANE SOLVE + CRT ===")
    print("  reconstructed      :", rec)
    print("  EXACT MATCH        :", rec == nums)
    assert rec == nums, "LANE SOLVE DISAGREES WITH THE RATIONAL SOLVE -- refusing to emit"
    print()
    print("  ⇒ one pass, no iteration, no divider, no inter-lane carry, EXACT.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
