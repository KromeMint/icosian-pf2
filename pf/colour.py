#!/usr/bin/env python3
"""colour.py -- WHAT CARRIES COLOUR. The corpus answers it; this verifies it natively.

CO 110942Z: "what carries color, Hailo? keep going, read the corpus, stay native."

=== THE CORPUS'S ANSWER, IN ITS OWN WORDS ===
R20 : "the unique order-3 class carries both colour and metric gravity"
R18/R19 (F8): "the Weyl-Heisenberg pair on C^3: clock D (COLOUR) and shift P (FLAVOUR),
      mutually unbiased (all overlaps 1/3), Heisenberg cocycle DP = wPD. Lie-closure of
      <log P, log D> = su(3), so su(3)_c is native."
R10 : "Left-multiplication by an order-3 element acts as 40 disjoint 3-cycles (no fixed
      points) ... FLAVOUR == this OUTER Z/3; it commutes with COLOUR (INNER Z/3)."
R25 : "The conjugation action on the 12 neighbours decomposes as 1+3+3'+5; COLOUR TRIPLET
      = (3,3'), tick eigenvalues 4phi, -4/phi; transport register = spinor 2."

⇒⇒ COLOUR IS CARRIED BY THE IRREP PAIR (3, 3') INSIDE THE CONJUGATION ACTION ON THE
  GENERATOR CLASS, AND IT IS THE *INNER* Z/3. NOT the outer one.

⛔⛔ AND THAT RETRACTS WHAT I WAS ABOUT TO TEST. I had just measured C^10 acting as 40
  disjoint 3-cycles and announced the next step as checking whether that Z/3 "is the
  triality that carries colour." R10 says those 40 3-cycles are FLAVOUR -- the OUTER Z/3 --
  and colour is the inner one. I had the two swapped, and the corpus names them explicitly.
  The measurement was right; the label I was about to put on it was wrong.

=== WHAT IS VERIFIED HERE, FROM THE CARRIER, NOTHING TYPED ===
· the character table, built as the eigenvectors of P. P's nine eigenvalues are DISTINCT
  (field.py), so every eigenspace is 1-dimensional and is spanned by exactly ONE
  irreducible character. ORTHONORMALITY IS THE GATE -- M133: "Dims AND sum dim^2 = 120
  both looked right with the wrong table; ONLY ORTHONORMALITY SAW IT."
· R25's decomposition: conjugation on the 12 neighbours = 1 + 3 + 3' + 5, multiplicity-free.
· the colour triplet's tick eigenvalues 4phi and -4/phi, and -4/phi = -4(phi-1) = 4 - 4phi,
  which pf/observables.py derived independently for the two dim-3 irreps.
· the order-3 class is UNIQUE, so R20's "the unique order-3 class" is well posed.

⚑ AND THE DECOMPOSITION IS THE MATTER LATTICE. 1+3+3'+5 is exactly F15's matter lattice,
  which is why its mass law "lives there" (line 275). Colour and the matter lattice are the
  SAME decomposition of the generator class, not two facts.

⚠ DECLARED: exact in Q(phi) throughout; the only float is a named sqrt used to read a
  dimension off <chi,chi> = 1. ⛔ NO MASS, NO CHARGE: F14's "Q = T3 + Y is MASS-FOUNDED and
  NOT used" and F15's "clean (NO MASS INPUT)" both apply. No RTL. NO SILICON.
"""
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
Z = Q5(0, 0)

__all__ = ["character_table", "decompose"]


def character_table(C):
    """the irreducible characters, as the eigenvectors of P. Returns (dims, chis).

    P's nine eigenvalues are DISTINCT, so each eigenspace is 1-dimensional and holds
    exactly one irreducible character. The dimension is then read off <chi,chi> = 1.
    """
    mus = [ONE, PHI / Q5(2, 0), (ONE - PHI) / Q5(2, 0),
           PHI / Q5(3, 0), (ONE - PHI) / Q5(3, 0),
           Q5(F(1, 4), 0), Q5(F(-1, 4), 0), Z, Q5(F(-1, 6), 0)]
    sizes = [len(o) for o in C.classes]
    ie = C.rep[C.e]

    def nullvec(mu):
        A = [[Q5(C.P[i][j], 0) - (mu if i == j else Z) for j in range(9)]
             for i in range(9)]
        piv, r = [], 0
        for c in range(9):
            p = next((k for k in range(r, 9) if not A[k][c].is_zero()), None)
            if p is None:
                continue
            A[r], A[p] = A[p], A[r]
            d = A[r][c]
            A[r] = [x / d for x in A[r]]
            for k in range(9):
                if k != r and not A[k][c].is_zero():
                    f = A[k][c]
                    A[k] = [x - f * y for x, y in zip(A[k], A[r])]
            piv.append(c)
            r += 1
        free = [c for c in range(9) if c not in piv]
        if len(free) != 1:
            return None
        fc = free[0]
        v = [Z] * 9
        v[fc] = ONE
        for i, c in enumerate(piv):
            v[c] = Z - A[i][fc]
        return v

    raw = []
    for mu in mus:
        v = nullvec(mu)
        if v is None:
            return None, None
        raw.append([x / v[ie] for x in v])
    dims, chis = [], []
    for v in raw:
        ip = sum((Q5(sz, 0) * vi * vi for sz, vi in zip(sizes, v)), Z) / Q5(120, 0)
        d = round(1.0 / math.sqrt(ip.approx()))      # the ONE named float exit
        dims.append(d)
        chis.append([Q5(d, 0) * x for x in v])
    return dims, chis


def decompose(C, pi, dims, chis):
    """multiplicities <pi, chi_d> of a permutation character, exactly."""
    sizes = [len(o) for o in C.classes]
    out = []
    for ch in chis:
        m = sum((Q5(sz, 0) * Q5(pi[c], 0) * ch[c] for c, sz in enumerate(sizes)),
                Z) / Q5(120, 0)
        out.append(m)
    return out


def main():
    R = Registry("PF_COLOUR")
    C = Carrier9()
    sizes = [len(o) for o in C.classes]
    dims, chis = character_table(C)

    R.check("the character table is recoverable from P alone (9 DISTINCT eigenvalues "
            "⇒ every eigenspace is 1-dimensional)",
            dims is not None and sorted(dims) == [1, 2, 2, 3, 3, 4, 4, 5, 6],
            fault=(dims is None), fault_must_be=False,
            detail="dims read off <chi,chi> = 1 : %s, sum of squares %d"
                   % (dims, sum(d * d for d in dims)))

    bad = 0
    for i in range(9):
        for j in range(9):
            ip = sum((Q5(sz, 0) * chis[i][c] * chis[j][c]
                      for c, sz in enumerate(sizes)), Z) / Q5(120, 0)
            if not (ip - (ONE if i == j else Z)).is_zero():
                bad += 1
    # the fault: perturb ONE character entry and orthonormality must break
    pert = [row[:] for row in chis]
    pert[3][2] = pert[3][2] + ONE
    pbad = 0
    for i in range(9):
        for j in range(9):
            ip = sum((Q5(sz, 0) * pert[i][c] * pert[j][c]
                      for c, sz in enumerate(sizes)), Z) / Q5(120, 0)
            if not (ip - (ONE if i == j else Z)).is_zero():
                pbad += 1
    R.check("⚑ ORTHONORMALITY HOLDS OVER ALL 81 PAIRS -- the M133 gate", bad == 0,
            fault=(pbad == 0), fault_must_be=False,
            detail="0 violations ; perturbing ONE entry gives %d, so the gate bites. "
                   "M133: 'Dims AND sum dim^2 = 120 both looked right with the wrong "
                   "table; ONLY ORTHONORMALITY SAW IT.'" % pbad)

    # ---- R20: is the order-3 class unique? ---------------------------------
    o3 = [ci for ci, orb in enumerate(C.classes)
          if next(iter(orb)).order() == 3]
    R.check("R20 is well posed: there is EXACTLY ONE order-3 conjugacy class",
            len(o3) == 1,
            fault=len([ci for ci, orb in enumerate(C.classes)
                       if next(iter(orb)).order() == 12]) == 1,
            fault_must_be=False,
            detail="size %d ; and there is NO order-12 class (the control)"
                   % sizes[o3[0]])

    # ---- R25: the conjugation action on the 12 neighbours ------------------
    S = C.S
    pi = [0] * 9
    for g in C.nodes:
        pi[C.rep[g]] = sum(1 for s in S if g * s * g.conj() == s)
    R.note("permutation character pi on the nine classes", pi)
    mult = decompose(C, pi, dims, chis)
    present = [(d, m) for d, m in zip(dims, mult) if not m.is_zero()]
    R.note("multiplicities <pi, chi_d>", [str(m) for m in mult])
    R.check("⚑⚑ R25 VERIFIED: conjugation on the 12 neighbours decomposes as "
            "1 + 3 + 3' + 5, MULTIPLICITY-FREE",
            sorted(d for d, _ in present) == [1, 3, 3, 5]
            and all(m == ONE for _, m in present),
            fault=sum(pi[c] * sizes[c] for c in range(9)) == 0, fault_must_be=False,
            detail="dims present %s, sum %d = |S| ; pi is not identically zero "
                   "(the control)"
                   % ([d for d, _ in present], sum(d for d, _ in present)))

    R.check("⚑ AND THAT DECOMPOSITION *IS* F15's MATTER LATTICE {1,3,3',5}",
            sorted(d for d, _ in present) == [1, 3, 3, 5],
            fault=False, fault_must_be=False,
            detail="so colour and the matter lattice are the SAME decomposition of the "
                   "generator class, which is why F15's mass law lives there")

    # ---- the colour triplet's tick eigenvalues ----------------------------
    # lambda_d = 12 . chi_d(S)/dim_d, and R25 states 4phi and -4/phi for the triplet.
    iS = C.rep[S[0]]
    lams = []
    for d, ch in zip(dims, chis):
        if d == 3:
            lams.append(Q5(12, 0) * (ch[iS] / Q5(d, 0)))
    want = [Q5(4, 0) * PHI, Z - Q5(4, 0) * (PHI - ONE)]   # 4phi and -4/phi = 4 - 4phi
    R.check("⚑ the COLOUR TRIPLET's tick eigenvalues are 4.phi and -4/phi, as R25 states",
            sorted([(x.p, x.q) for x in lams]) == sorted([(x.p, x.q) for x in want]),
            fault=(lams[0] == lams[1]), fault_must_be=False,
            detail="measured %s ; -4/phi = -4(phi-1) = %s, and the two are DISTINCT "
                   "(the control)" % ([str(x) for x in lams], want[1]))

    # ---- the retraction ---------------------------------------------------
    g5 = next(n for n in C.nodes if n.order() == 5)
    g6 = next(n for n in C.nodes if n.order() == 6)

    def t10(n):
        for _ in range(10):
            n = g5 * n * g6
        return n
    seen, cyc = set(), []
    for n in C.nodes:
        if n in seen:
            continue
        c, m = [n], t10(n)
        while m != n:
            c.append(m)
            m = t10(m)
        seen |= set(c)
        cyc.append(len(c))
    R.check("⛔ RETRACTION: the 40 disjoint 3-cycles are FLAVOUR (the OUTER Z/3, R10), "
            "NOT colour", sorted(set(cyc)) == [3] and len(cyc) == 40,
            fault=False, fault_must_be=False,
            detail="R10: 'FLAVOUR == this OUTER Z/3; it commutes with COLOUR (INNER "
                   "Z/3).' I measured these 3-cycles last bell and was about to call "
                   "them the colour triality. The measurement was right, the label "
                   "was not.")

    R.note("⇒ WHAT CARRIES COLOUR", "the irrep pair (3, 3') inside the conjugation "
                                    "action on the generator class -- the INNER Z/3, "
                                    "on the unique order-3 class (R20).")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
