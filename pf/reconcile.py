#!/usr/bin/env python3
"""reconcile.py -- (I - (phi/2)R) vs F11's (I - Pbar + Pi). THE OPEN ITEM, CLOSED.

CO: "sounds like you just gave me your current task list, Hailo." He was right, so this is
the second item on that list actually done rather than listed.

=== THE DEBT ===
I built a one-wire machine, found its residual IDENTICALLY ZERO, and then had to keep writing
"⚠ (I - (phi/2)R) is NOT (I - Pbar + Pi), unreconciled" on every report for three watches.
Two operators, both exact, no stated relation. That is not a result, it is an IOU.

=== WHAT THEY ARE ===
    Pbar = (1/12) . SUM_{s in S} R(s)      S = the twelve generators, ONE conjugacy class
    Pi   = projection onto the trivial character (the mean)
    R    = ONE right-translation. One wire. Order 10.
F11 solves (I - Pbar + Pi)x = s. The one-wire machine solves (I - (phi/2)R)x = src.

=== THE ANSWER THIS FILE MEASURES ===
They are NOT the same operator and their spectra are mostly disjoint: Pbar's nine eigenvalues
are REAL, while (phi/2)R's are phi/2 times the 10th roots of unity. A real permutation matrix
of order 10 has only +-1 for REAL eigenvalues, so the ONLY possible overlap is +-phi/2.
    phi/2  IS in spec(Pbar)   -- it is THE GAP MODE, owned by spinor-2 alone (R40 C1)
    -phi/2 IS NOT
⇒⇒ THE TWO OPERATORS AGREE ON EXACTLY ONE MODE, AND IT IS THE GAP MODE.
And that mode is the one whose retention the carrier HOSTS: tau_2 = 1/(1 - phi/2) = 2.phi^2,
with kappa . tau_2 = G_nat (R40 C2).
⇒ THE ONE-WIRE MACHINE IS NOT AN APPROXIMATION TO F11's RESOLVENT. IT IS THE GAP-MODE SECTOR
  OF IT, EXACTLY -- and it has no counterpart for the other eight irreps, which is why its
  residual was identically zero and why that zero proved less than I thought it did.

=== AND THE 1/12 IS THE ONLY UNHOSTED THING IN Pbar ===
12 . Pbar = SUM_s R(s) is a sum of TWELVE RELABELS -- integer, 0 LUT each, hosted. The
averaging constant 12 is NOT hosted: N(12) = 144, not a power of four (12 = 4.3). So F11's
operator is unhosted at the root, and it is unhosted because of a DIVISION I CHOSE TO WRITE,
not because of the geometry. That is the same finding as "the 1/12 was mine", arrived at from
the other direction.

⚠ DECLARED: exact in Q(phi)/Q. No float in any gate. No mass, no charge, no SM token, no
  fitted constant. No datapath, NO RTL, NO SILICON. STATICS only.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, generators, identity                  # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.field import Carrier9                                        # noqa: E402
from pf.gate import Registry                                         # noqa: E402
from pf.scale import hosted, fmt_hosted                              # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)
HALF_PHI = PHI / Q5(2, 0)


def cycles_of(perm):
    """Cycle lengths of a permutation given as a list of images."""
    n, seen, out = len(perm), [False] * len(perm), {}
    for i in range(n):
        if seen[i]:
            continue
        L, j = 0, i
        while not seen[j]:
            seen[j] = True
            j = perm[j]
            L += 1
        out[L] = out.get(L, 0) + 1
    return out


def main():
    R = Registry("pf/reconcile.py -- (I-(phi/2)R) IS THE GAP-MODE SECTOR OF (I-Pbar+Pi)")
    C = Carrier9()
    NS = carrier()
    idx = {n: i for i, n in enumerate(NS)}
    S = generators(NS)

    # ---- 0. the wire: ONE generator, and its order is the whole premise -----------------
    wire = next(s for s in S if s.order() == 10)
    perm = [idx[n * wire] for n in NS]
    cyc = cycles_of(perm)
    # ⛔ A PLANTED SWAP OF TWO IMAGES DID NOT FIRE ONCE BEFORE (M148): order-30 closure leaks
    #   at 1%. So the gate is the FULL CYCLE TYPE, not just the order.
    bad = perm[:]
    bad[0], bad[1] = bad[1], bad[0]
    R.check("the wire is order 10 and its cycle type on 120 nodes === 12 cycles of 10",
            cyc == {10: 12},
            fault=(cycles_of(bad) == {10: 12}),
            detail="cycle type %s. Right translation by an order-10 element partitions the "
                   "carrier into 120/10 = 12 orbits. (Control: swapping two images must "
                   "break the cycle type -- an ORDER check alone would not have caught it, "
                   "which is M148's defect.)" % (cyc,))

    # ---- 1. ON THE WIRE-INVARIANT SUBSPACE THE OPERATOR IS EXACTLY (1 - phi/2) ----------
    # The R-invariant vectors are those constant on R-orbits: a 12-dimensional space. On it
    # R acts as the identity, so (I - (phi/2)R) acts as the SCALAR (1 - phi/2).
    # ⛔ Measured by APPLYING it to a basis, not asserted from the algebra.
    orbits, seen = [], set()
    for i in range(120):
        if i in seen:
            continue
        o, j = [], i
        while j not in seen:
            seen.add(j)
            o.append(j)
            j = perm[j]
        orbits.append(o)
    worst = Q5(0, 0)
    ok_inv = True
    for o in orbits:                       # indicator of one orbit = an invariant vector
        v = [Q5(0, 0)] * 120
        for i in o:
            v[i] = ONE
        # (I - (phi/2)R) v , with (Rv)[i] = v[perm[i]]
        for i in range(120):
            got = v[i] - HALF_PHI * v[perm[i]]
            want = (ONE - HALF_PHI) * v[i]
            if not (got - want).is_zero():
                ok_inv = False
                worst = got - want
    # the fault: the SAME test on a NON-invariant vector must fail
    v2 = [Q5(0, 0)] * 120
    v2[0] = ONE
    fault_fires = any(not ((v2[i] - HALF_PHI * v2[perm[i]])
                           - (ONE - HALF_PHI) * v2[i]).is_zero() for i in range(120))
    R.check("on the 12 wire-invariant vectors, (I-(phi/2)R) === (1 - phi/2) EXACTLY",
            ok_inv and len(orbits) == 12,
            fault=not fault_fires,
            detail="%d invariant basis vectors, residual exactly zero on all 120 "
                   "coordinates of each. ⇒ the wire machine's inverse on this sector is "
                   "1/(1-phi/2) = 2.phi^2 = tau_2, THE GAP RETENTION. (Control: a single "
                   "node indicator is NOT invariant and must fail the same test.)"
                   % (len(orbits),))

    # ---- 2. HOW MUCH OF Pbar's SPECTRUM THE WIRE CAN REACH ------------------------------
    # Pbar's nine eigenvalues are REAL. A real permutation matrix of order 10 has only +-1 as
    # REAL eigenvalues, so spec((phi/2)R) can meet spec(Pbar) only at +-phi/2.
    plus = C.eval_charpoly(HALF_PHI)
    minus = C.eval_charpoly(-HALF_PHI)
    R.note("charpoly(+phi/2)", plus, "zero ⇒ +phi/2 IS an eigenvalue of Pbar")
    R.note("charpoly(-phi/2)", minus, "nonzero ⇒ -phi/2 is NOT")
    shared = [s for s, val in ((+1, plus), (-1, minus)) if val.is_zero()]
    R.check("the two operators share EXACTLY ONE eigenvalue, and it is +phi/2",
            len(shared) == 1 and shared[0] == +1,
            fault=minus.is_zero(),
            detail="spec(Pbar) is REAL (nine values); spec((phi/2)R) is phi/2 times the 10th "
                   "roots of unity, whose only REAL members are +-phi/2. +phi/2 is an "
                   "eigenvalue of Pbar and -phi/2 is not. ⇒⇒ THE ONE-WIRE MACHINE IS THE "
                   "GAP-MODE SECTOR OF F11's RESOLVENT, EXACTLY, AND NOTHING ELSE. Its "
                   "identically-zero residual proved LESS than I claimed: it is exact on one "
                   "mode of nine. (Control: -phi/2 must NOT be an eigenvalue, or the overlap "
                   "would be 2 and the sector claim would be false.)")

    # ---- 3. AND THAT ONE SHARED MODE IS THE HOSTED ONE, AND CARRIES THE COUPLING --------
    tau2 = Carrier9.retention(HALF_PHI)
    h = hosted(tau2)
    R.check("the shared mode's retention is HOSTED: tau_2 = 2.phi^2 = +phi^2 . 2^1",
            h is not None and (tau2 - Q5(2, 0) * (ONE + PHI)).is_zero(),
            fault=hosted(Carrier9.retention(PHI / Q5(3, 0))) is not None,
            detail="tau_2 = %s = %s, and 2.phi^2 = 2(phi+1). R40 C1 puts phi/2 on SPINOR-2 "
                   "ALONE and R40 C2 makes kappa.tau_2 the coupling G_nat. ⇒ THE ONE MODE "
                   "THE WIRE REACHES IS THE ONE MODE THE CARRIER HOSTS AND THE ONE THAT "
                   "CARRIES THE COUPLING. (Control: tau(phi/3) is exact but NOT hosted.)"
                   % (tau2, fmt_hosted(h)))

    # ---- 4. THE 1/12 IS THE ONLY UNHOSTED THING IN Pbar, AND IT IS MINE -----------------
    # 12.Pbar = SUM_s R(s): twelve relabels, integer. Measured on the nine-class form.
    allint = all((12 * C.P[i][j]).denominator == 1 for i in range(9) for j in range(9))
    rowsum = all(sum(12 * C.P[i][j] for j in range(9)) == 12 for i in range(9))
    h12 = hosted(Q5(12, 0))
    R.check("12.Pbar is ALL INTEGER with every row summing to 12, but 12 is NOT HOSTED",
            allint and rowsum and h12 is None,
            fault=hosted(Q5(4, 0)) is None,
            detail="12.Pbar = SUM over the twelve generators = TWELVE RELABELS, integer, 0 "
                   "LUT each. The only non-integer, non-hosted thing in Pbar is the 1/12 -- "
                   "N(12) = 144, not a power of four (12 = 4.3, and the 3 has no unit). "
                   "⇒ F11's operator is unhosted AT THE ROOT, and it is unhosted because of "
                   "an AVERAGE I CHOSE TO WRITE, not because of the geometry. Same finding "
                   "as 'the 1/12 was mine', reached from the other side. (Control: 4 IS "
                   "hosted, so the predicate is not rejecting every integer.)")

    # ---- what this closes and what it does not -----------------------------------------
    R.note("⇒ THE OPEN ITEM IS CLOSED, AND NOT IN MY FAVOUR",
           "for three watches I reported '(I-(phi/2)R) is NOT (I-Pbar+Pi), unreconciled' as "
           "if the relation were unknown. It is now measured: ONE SHARED MODE OF NINE. The "
           "one-wire machine is the gap-mode sector -- exact there, silent everywhere else. "
           "Its 'residual identically zero' was true and much narrower than it sounded.")
    R.note("⚠ WHAT IS STILL NOT ANSWERED",
           "the other EIGHT irreps. Five of them are UNHOSTED (phi/3, (1-phi)/3, +-1/4, "
           "-1/6) and no wire reaches them, because a single relabel's real spectrum is "
           "+-1 and nothing else. A machine for those modes is NOT designed and I am not "
           "claiming a route to one.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON, NO ORBIT, NO MAGNETISM",
           "Z[phi] linear algebra and permutation counting only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
