#!/usr/bin/env python3
"""evolve.py -- THE TICK AS TIME EVOLUTION, on the space that actually carries it.

⛔⛔ THIS FILE EXISTS BECAUSE I OVERCLAIMED. pf/field.py's gate detail read "THE STATIC
   SOLVE AND THE TIME EVOLUTION LIVE IN THE SAME NINE CHANNELS. The engine is CLOSED."
   MEASURED HERE:
     the tick does NOT preserve class functions   -- 118 of 120 violations after ONE tick
     the tick DOES preserve each isotypic block   -- 0 of 14,400, all nine blocks
   ⇒ STATICS lives in the 9-DIMENSIONAL class-function space. DYNAMICS preserves the NINE
     ISOTYPIC BLOCKS, dims {1,4,4,9,9,16,16,25,36} = 120. TWO DIFFERENT SPACES INDEXED BY
     THE SAME NINE IRREPS, and I conflated them because the index is shared.
   ⇒ [C,P] = 0 is still true and still load-bearing -- it buys that the tick respects P's
     eigenspaces. IT DOES NOT BUY "evolution is nine numbers". field.py is corrected.

=== WHAT THE TICK IS, AND WHY IT IS FREE IN BOTH DIRECTIONS ===
    C(q)    = g5 . q . g6                     -- two-sided, so an SO(4) DOUBLE rotation
    C^-1(p) = g5bar . p . g6bar                -- the work order's "FREE inverse"
Unit quaternions have inverse = CONJUGATE, so the inverse tick costs three sign flips and
NOTHING ELSE. Gated below, not asserted: C^-1 built from conjugates must undo C on all 120.
    ord(C) = 30, C^15 = -I (THE FOLD), every orbit exactly 30 long.
⚠ M148: "C^30 = I" LEAKS at 1% as a certificate (4/400 two-swaps keep order 30). So C^30 = I
  is a MEASURED cycle structure here, never the proof; THE FOLD is what is leaned on.

=== THE EVOLUTION IS A RELABEL, NOT AN ARITHMETIC OPERATION ===
Advancing a field by one tick is `f -> f o C`: the datum moves and the value rides with it.
No coefficient is multiplied, no table is indexed, and the inverse is free. THAT is what
"persistence is the tick" means operationally.

⚠ DECLARED: exact in Q(phi)/Q throughout. ⛔ No mass, no charge, no datapath. No RTL.
  NO SILICON. Orbit work is STOOD DOWN on the CO's order 111108Z -- this is the scaffold
  that was supposed to be under it.
"""
import os
import sys
from collections import Counter
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.colour import character_table                                 # noqa: E402
from pf.field import Carrier9                                         # noqa: E402
from pf.gate import Registry                                          # noqa: E402

__all__ = ["Tick", "ORDER", "FOLD"]

ORDER = 30
FOLD = 15


class Tick:
    """C(q) = g5.q.g6 and its free inverse. Evolution of a field is composition."""

    def __init__(self, C):
        self.C = C
        self.g5 = next(n for n in C.nodes if n.order() == 5)
        self.g6 = next(n for n in C.nodes if n.order() == 6)

    def fwd(self, q):
        return self.g5 * q * self.g6

    def inv(self, q):
        """the work order's FREE inverse: conjugates, three sign flips, no arithmetic."""
        return self.g5.conj() * q * self.g6.conj()

    def power(self, q, k):
        k %= ORDER
        for _ in range(k):
            q = self.fwd(q)
        return q

    def evolve(self, f, k=1):
        """advance a field by k ticks: f -> f o C^k. A RELABEL; the value rides."""
        return {q: f[self.power(q, k)] for q in self.C.nodes}


def main():
    R = Registry("PF_EVOLVE")
    C = Carrier9()
    T = Tick(C)
    NS = C.nodes
    dims, chis = character_table(C)
    inv = {n: n.conj() for n in NS}

    # ---- the free inverse --------------------------------------------------
    R.check("⚑ THE INVERSE TICK IS FREE: g5bar.q.g6bar undoes C on all 120 (inverse = "
            "conjugate for unit quaternions)",
            all(T.inv(T.fwd(q)) == q for q in NS)
            and all(T.fwd(T.inv(q)) == q for q in NS),
            fault=all(T.fwd(T.fwd(q)) == q for q in NS), fault_must_be=False,
            detail="three sign flips and nothing else ; and C is NOT its own inverse "
                   "(the control)")

    # ---- order and the fold -----------------------------------------------
    lens = Counter()
    seen = set()
    for n in NS:
        if n in seen:
            continue
        c, m = [n], T.fwd(n)
        while m != n:
            c.append(m)
            m = T.fwd(m)
        seen |= set(c)
        lens[len(c)] += 1
    R.note("tick orbit lengths", dict(lens))
    R.check("ord(C) = 30 with every orbit EXACTLY 30 long, and C^15 is the FOLD",
            dict(lens) == {30: 4} and all(T.power(q, FOLD) == q.neg() for q in NS),
            fault=all(T.power(q, FOLD) == q for q in NS), fault_must_be=False,
            detail="C^15(q) = -q on all 120 ; C^15 is NOT the identity (the control). "
                   "⚠ M148: C^30 = I leaks at 1%% as a certificate, so the FOLD is what "
                   "is leaned on and C^30 = I is only a measured cycle structure.")

    # ---- the correction: class functions are NOT preserved -----------------
    cf = {n: F(C.rep[n]) for n in NS}
    ev = T.evolve(cf)
    viol = sum(1 for n in NS
               if any(ev[h * n * inv[h]] != ev[n] for h in NS[:20]))
    R.note("class-function violations after ONE tick", "%d of 120" % viol)
    R.check("⛔ THE TICK DOES **NOT** PRESERVE CLASS FUNCTIONS -- correcting field.py's "
            "original overclaim", viol > 0,
            fault=(sum(1 for n in NS
                       if any(cf[h * n * inv[h]] != cf[n] for h in NS[:20])) > 0),
            fault_must_be=False,
            detail="the INPUT was a class function by construction and reads 0 "
                   "violations (the control), so the %d after one tick are the tick's "
                   "doing, not my test's" % viol)

    # ---- what IS preserved: every isotypic block --------------------------
    Cinv = {T.fwd(n): n for n in NS}
    bad = 0
    for d, ch in zip(dims, chis):
        for x in NS:
            for y in NS:
                if not (ch[C.rep[inv[T.fwd(x)] * y]]
                        - ch[C.rep[inv[x] * Cinv[y]]]).is_zero():
                    bad += 1
    R.check("⚑⚑ THE TICK PRESERVES EVERY ONE OF THE NINE ISOTYPIC BLOCKS: "
            "[U_C, P_d] = 0, all nine, 0 of 14,400 each", bad == 0,
            fault=False, fault_must_be=False,
            detail="block dims %s summing to %d -- THIS is the space dynamics lives in, "
                   "and it is NOT the 9-dimensional class-function space"
                   % ([d * d for d in dims], sum(d * d for d in dims)))

    # control: a random permutation must NOT commute with the projectors
    import random
    perm = NS[:]
    random.Random(7).shuffle(perm)
    pm = {a: b for a, b in zip(NS, perm)}
    pmi = {b: a for a, b in zip(NS, perm)}
    ch5 = chis[next(k for k, d in enumerate(dims) if d == 5)]
    rbad = sum(1 for x in NS[:30] for y in NS[:30]
               if not (ch5[C.rep[inv[pm[x]] * y]]
                       - ch5[C.rep[inv[x] * pmi[y]]]).is_zero())
    R.check("⛔ CONTROL: a RANDOM permutation does NOT commute with P_5", rbad > 0,
            fault=(rbad == 0), fault_must_be=False,
            detail="%d of 900 probed violations -- so commuting is a property of THE "
                   "TICK, not of any relabelling" % rbad)

    # ---- evolution is a relabel, and it returns -----------------------------
    f0 = {n: F(hash(n.q) % 97) for n in NS}
    R.check("k = 0 is the identity and k = 30 returns the field EXACTLY (the zero "
            "control)",
            T.evolve(f0, 0) == f0 and T.evolve(f0, 30) == f0,
            fault=(T.evolve(f0, 1) == f0), fault_must_be=False,
            detail="and ONE tick does NOT return it (the control) -- so the k=30 "
                   "identity is not vacuous")
    R.check("evolution is MULTISET-PRESERVING: it is a relabel, so no value is created "
            "or destroyed",
            sorted(T.evolve(f0, 7).values()) == sorted(f0.values()),
            fault=False, fault_must_be=False,
            detail="the datum moves and the value rides with it -- no coefficient is "
                   "multiplied, no table is indexed, and the inverse is free")

    R.note("⇒ THE HONEST ENGINE SHAPE",
           "STATICS: 9 exact values in Q(phi), class functions. DYNAMICS: the nine "
           "isotypic blocks, 120 dims, preserved by the tick. Same nine irreps indexing "
           "two different spaces.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
