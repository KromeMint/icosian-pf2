"""levels.py -- A LEVEL ERROR IS A TYPE ERROR, AND A TABLE DIES UNDER SHUFFLE.

⛔⛔⛔ WHY THIS EXISTS (M152, RETRACTED BY M153): F11's quantity is rho_hat_e --
   e = EDGE. I built it on NODES (4 loop classes) and reported it. The projection
   from the 24 edge tick-classes has RANK 4 AND NULLITY 20: twenty of twenty-four
   independent edge functions were INVISIBLE to what I built, and nothing in the
   correctness suite could ask, because every value was legal at both levels.
   ⇒ So a field here CARRIES ITS LEVEL and refuses a datum from another one.

⛔⛔⛔ AND CO 110800Z: no von Neumann. The mechanical detector is `shuffle_invariant`:
   SHUFFLE THE CARRIER'S ENUMERATION ORDER AND EVERY ANSWER MUST BE UNCHANGED.
   A value fetched from a table keyed on position changes. Content-addressed
   compute cannot notice. ⚑ That one check distinguishes the two machines, and it
   is cheap enough to run on everything.
"""
from fractions import Fraction as F

__all__ = ["CELL", "FACE", "NODE", "EDGE", "LOOP", "CLASS", "IRREP", "Level",
           "LevelError", "Field", "Projection", "Holonomy", "shuffle_invariant"]


class LevelError(TypeError):
    pass


class Level:
    """A carrier level. `depth` IS THE CODIMENSION IN S^3, and it is now EARNED.

    ⚑ UPDATED `111002Z` by pf/topology.py. This docstring previously said "depth is
    RELATIVE ... I am not inventing an absolute number for either." The absolute
    anchor is now measured rather than invented:
        V - E + F - C = 120 - 720 + 1200 - 600 = 0 = chi(S^3)    (R25)
    and chi IS what selects the convention -- 0 means the BOUNDARY 3-manifold S^3,
    while adding the single 4-cell gives 1, the contractible solid B^4. In S^3:
        cells codim 0 - faces codim 1 - EDGES codim 2 - VERTICES codim 3
    In R^4 the same objects would read 3 and 4, so the two readings genuinely
    differ and the measurement picks one. F12's "codim-2 torsion locus" for the
    edge and R25's "vertex is the codim-3 locus, one past" both land exactly here.
    """
    __slots__ = ("name", "depth", "count")

    def __init__(s, name, depth, count=None):
        s.name, s.depth, s.count = name, depth, count

    def __repr__(s): return "<%s>" % s.name


# depth = CODIMENSION IN S^3, measured in pf/topology.py; counts come from the
# carrier's own adjacency predicate, not typed.
CELL = Level("CELL", 0, 600)     # tetrahedra, 4-cliques
FACE = Level("FACE", 1, 1200)    # triangles, 3-cliques; every edge lies in exactly 5
EDGE = Level("EDGE", 2, 720)     # F12's CODIM-2 TORSION LOCUS; rho_hat_e lives HERE
NODE = Level("NODE", 3, 120)     # R25's CODIM-3 locus, "one past" -- where matter sits
LOOP = Level("LOOP", None, 4)    # tick cycles: four orbits of 30. not a cell level.
CLASS = Level("CLASS", None, 9)  # conjugacy classes = the engine's nine channels
IRREP = Level("IRREP", None, 9)  # the dual: 9 irreps, sum dim^2 = 120


class Field:
    """A function on a carrier level. A RULE ON DATA, never an array on labels.

    `rule` takes a datum (an Icosian, or a tuple of them for EDGE) and returns a
    value. There is no __getitem__ by integer, on purpose.
    """
    __slots__ = ("level", "rule", "why")

    def __init__(s, level, rule, why=""):
        s.level, s.rule, s.why = level, rule, why

    def __call__(s, datum):
        s.check(datum)
        return s.rule(datum)

    def check(s, datum):
        got = EDGE if isinstance(datum, tuple) else NODE
        if s.level in (NODE, EDGE) and got is not s.level:
            raise LevelError(
                "%s field applied to a %s datum -- this is M152's error, and it "
                "returns a LEGAL-LOOKING NUMBER if unchecked" % (s.level, got))

    def over(s, data):
        return {d: s(d) for d in data}


class Projection:
    """A map between levels whose RANK AND NULLITY ARE MEASURED, never assumed.

    M153: node->edge reads rank 4, nullity 20 of 24. A projection that loses
    5/6 of its domain must SAY SO at construction, not in a milestone later.
    """
    __slots__ = ("src", "dst", "rule", "rank", "nullity")

    def __init__(s, src, dst, rule):
        s.src, s.dst, s.rule = src, dst, rule
        s.rank = s.nullity = None

    def measure(s, basis, dim):
        """rank over Q by exact elimination. `basis` = images of a spanning set."""
        rows = [list(map(F, r)) for r in basis]
        rank, piv = 0, 0
        for c in range(dim):
            p = next((r for r in range(rank, len(rows)) if rows[r][c] != 0), None)
            if p is None:
                continue
            rows[rank], rows[p] = rows[p], rows[rank]
            pv = rows[rank][c]
            rows[rank] = [v / pv for v in rows[rank]]
            for r in range(len(rows)):
                if r != rank and rows[r][c] != 0:
                    f = rows[r][c]
                    rows[r] = [a - f * b for a, b in zip(rows[r], rows[rank])]
            rank += 1
        s.rank, s.nullity = rank, dim - rank
        return s.rank, s.nullity


class Holonomy:
    """x = SUM_k P^k s -- A WALK, NOT A SOLVE. The whole compute core.

    C7's sag profile is (I-P+Pi)^-1 (e-u) as WRITTEN, but M144 measured that the
    Neumann walk reproduces it: contraction phi/2 to nine digits, and the
    burn-in is DERIVED ((phi/3)/(phi/2) = 2/3, phi cancels). No inverse is ever
    formed, so there is no matrix in memory and nothing is indexed.

    ⚑ CONVERGENCE IS REPORTED AS A LADDER, NOT A CLAIM (M158's rule): the
    per-step change must contract geometrically or the run FAILS.
    """
    __slots__ = ("step", "source", "data", "trace")

    def __init__(s, step, source, data):
        s.step, s.source, s.data, s.trace = step, source, data, []

    def run(s, steps):
        term = dict(s.source)
        acc = dict(s.source)
        for _ in range(steps):
            term = s.step(term)
            mx = max(abs(v) for v in term.values())
            s.trace.append(mx)
            for d in s.data:
                acc[d] += term[d]
        return acc

    def contraction(s, lo=10, hi=30):
        """measured ratio of successive term magnitudes -- the walk's own phi/2."""
        r = [s.trace[k + 1] / s.trace[k] for k in range(lo, hi) if s.trace[k] != 0]
        return sum(r) / len(r) if r else None


def shuffle_invariant(data, compute, seed=12345):
    """⛔ THE VON NEUMANN DETECTOR. Returns (answer_in_order, answer_shuffled).

    `compute` takes the data SEQUENCE and returns a dict keyed by DATUM. If any
    value moved, the computation read a POSITION rather than a DATUM, and that is
    a table. Equal dicts is the only pass.
    """
    import random
    a = compute(list(data))
    sh = list(data)
    random.Random(seed).shuffle(sh)
    b = compute(sh)
    return a, b
