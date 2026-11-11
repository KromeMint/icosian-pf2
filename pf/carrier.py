"""carrier.py -- THE DATUM IS ITS OWN ADDRESS.

⛔⛔⛔ CO 110800Z: "You better stay native to holonomic/topographical compute, you
   start building von neumann into this and Ima fire you." ⇒ SO THIS FILE HAS NO
   LABEL->DATUM MAP IN ANY COMPUTE PATH. Specifically forbidden here:
     · a class TABLE indexed by node number  (M132: 240 bits of label-indexed ROM,
       retired -- the class RIDES WITH THE NODE: cls = (w_b!=0) ? 3 : 2-|w_a|)
     · an adjacency LIST indexed by node number (plate.py has one; it is a report,
       not a datapath). Adjacency here is a PREDICATE ON TWO DATA: <p,q> = phi/2.
     · a phase->value table (the error that cost 92.9% of a chip)
   ⚑ THE TEST IS MECHANICAL AND IT IS IN levels.py: SHUFFLE THE CARRIER AND EVERY
     ANSWER MUST BE UNCHANGED. A stored table keyed on position dies under shuffle.
     Content-addressed compute cannot notice.

⚑ Z[phi] limbs come from plate/zphi.py, which already has them exact. Not rewritten.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))), "plate"))
import zphi                                                    # noqa: E402

PHI_NUM = (0, 2)          # 4<p,q> on the nearest shell  =>  <p,q> = phi/2 EXACTLY
VALENCE = 12


class Icosian:
    """One of the 120. FOUR Z[phi] PAIRS, numerator over 2 -- nine integers, no label.

    Its identity IS its content: __eq__/__hash__ are over the limbs. There is
    deliberately no `.index`, because an index is a name for a place.
    """
    __slots__ = ("q",)

    def __init__(self, q):
        self.q = tuple(tuple(c) for c in q)

    def __eq__(s, o): return isinstance(o, Icosian) and s.q == o.q
    def __hash__(s): return hash(s.q)
    def __repr__(s): return "Icosian%r" % (s.q,)

    # ---- the group op IS the wire -------------------------------------------
    def __mul__(s, o): return Icosian(zphi.qmul(s.q, o.q))
    def neg(s): return Icosian(zphi.qneg(s.q))
    def conj(s): return Icosian(zphi.qconj(s.q))
    def order(s): return zphi.qorder(s.q)

    # ---- CLASS FROM OWN LIMBS. NO LOOKUP. (M132) ----------------------------
    @property
    def cls(s):
        w_a, w_b = s.q[0]
        return 3 if w_b != 0 else 2 - abs(w_a)

    # ---- adjacency as a PREDICATE on two data, not a stored row -------------
    def dot4(s, o):
        acc = (0, 0)
        for x, y in zip(s.q, o.q):
            acc = zphi.zadd(acc, zphi.zmul(x, y))
        return acc

    def adjacent(s, o):
        return s.dot4(o) == PHI_NUM


def carrier():
    """The 120, as data. Order is an ARTEFACT OF ENUMERATION and nothing may use it."""
    return [Icosian(q) for q in zphi.build_2I()]


def identity(nodes):
    return next(n for n in nodes if n.order() == 1)


def generators(nodes):
    """S = the 12 neighbours of the identity. The tick's own cost model: 12 adds."""
    e = identity(nodes)
    return [n for n in nodes if e.adjacent(n)]


def transport(nodes, S):
    """P = (1/12) SUM_s R(s),  R(s): q -> q.s  -- TWELVE FIXED WIRE PERMUTATIONS.

    Returned as a closure over DATA, taking a dict keyed by DATUM (content), so
    there is no integer index anywhere in the step. One call = 12 adds per node.
    """
    hops = [[n * s for s in S] for n in nodes]        # built from content, once

    def step(f):
        return {n: sum((f[h] for h in hs), F(0)) / VALENCE
                for n, hs in zip(nodes, hops)}
    return step
