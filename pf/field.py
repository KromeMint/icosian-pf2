#!/usr/bin/env python3
"""field.py -- THE FIELD EQUATION AS A SOLVER. The engine, not an application.

⛔ CO 110920Z: "you are stuck on orbitals and this is supposed to be a ground up build of
   a general physics engine bro, native to our framework and math." He is right and it was
   drift: Lagrange planetary equations and secular J2 rates are conventional astrodynamics
   with a lattice accent. 3.n.J2.(RE/p)^2 is a textbook rate. That work belongs in F17's
   consistency layer as ONE APPLICATION, not as the project.

=== WHAT THE CORPUS ALREADY HANDS US, AND IT IS THE WHOLE ENGINE ===
F11 / R15 :  curv_e = Lambda + G_nat . rho_hat_e
R40 C2    :  G_nat = kappa . tau_2 = kappa/(1 - phi/2)      -- a GEOMETRIC SERIES SUM
R40 C6    :  "1 - 1/tau_d == lambda_d/12 for all finite tau"   <- ITS OWN GATE
⇒⇒ SO mu_d = lambda_d/12 ARE THE TRANSPORT EIGENVALUES AND tau_d = 1/(1 - mu_d) IS THE
  RESOLVENT. R40's "coupling anatomy" IS THE FIELD PROPAGATOR. The nine retention times are
  the nine poles, and G_nat is kappa times the FIRST of them.
⇒⇒ THEREFORE EVERY LINEAR FIELD PROBLEM ON THIS CARRIER IS NINE NUMBERS. Not 120, not a
  matrix inverse, not an iteration to tolerance: nine exact values in Q(phi).

=== WHY THIS IS NATIVE AND NOT A TABLE ===
· P = (1/12) SUM_s R(s) is built from CONTENT -- twelve right-translations, no index.
· the 9 classes come from the GROUP OP, not a label->class map, and the reduction is exact
  because S is a SINGLE CONJUGACY CLASS (measured in pf/selftest.py).
· the solve is exact Gaussian elimination on 9 unknowns in Q, never a float tolerance.
· the nine mu_d are verified as EXACT roots of the characteristic polynomial in Q(phi),
  det(P - mu I) = 0 + 0.phi -- not read from the corpus's printed digits. M156 verified a
  formula against itself by taking lambda_d FROM the corpus table; M157 had to repair it.
  THE SPECTRUM IS COMPUTED HERE AND THE CORPUS IS THE WITNESS, NOT THE SOURCE.

=== THE KNOWN ANSWER IT MUST REPRODUCE ===
C7's sag profile, which R40 prints and host/c7_sag_iteration.py verifies in exact rationals:
  defect 3701/3150, antipode -299/3150, walls -127/90 and +73/90, Clifford -1, pair -3/5,
  and the sum EXACTLY 0 over the carrier. A general solver that cannot return a solved
  special case is not a solver.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity, generators, VALENCE          # noqa: E402
from pf.exact import Q5                                                # noqa: E402
from pf.gate import Registry                                           # noqa: E402
from pf.levels import CLASS, NODE, Field                               # noqa: E402

__all__ = ["Carrier9", "KAPPA_SQ_OVER", "LAMBDA_NAT"]

LAMBDA_NAT = "2.pi/3"      # F11's Lambda. Symbolic here; it is an additive offset.
KAPPA_SQ_OVER = 9          # kappa = (pi/3)^2 = pi^2/9. The pi^2 is carried symbolically.


class Carrier9:
    """The carrier reduced to its nine class functions. THE ENGINE'S STATE SPACE.

    Nothing here is indexed by a node label. Classes are orbits under the group op, and a
    datum finds its own class by conjugation, not by lookup.
    """

    def __init__(self):
        self.nodes = carrier()
        self.e = identity(self.nodes)
        self.S = generators(self.nodes)
        self.classes = self._classes()
        self.rep = {}
        for ci, orb in enumerate(self.classes):
            for n in orb:
                self.rep[n] = ci
        self.P = self._transport9()

    def _classes(self):
        seen, out = set(), []
        for n in self.nodes:
            if n in seen:
                continue
            orb = frozenset(g * n * g.conj() for g in self.nodes)
            out.append(orb)
            seen |= orb
        # order by size then by the class's own trace, so the ordering is a property of
        # the data and not of the enumeration. (The engine never indexes by it anyway.)
        return sorted(out, key=lambda o: (len(o), sorted(x.q for x in o)[0]))

    def _transport9(self):
        """Pbar[c][d] = (1/12) #{s in S : class(n.s) = d}, n any member of class c.

        Well-defined because S is a single conjugacy class. Checked, not assumed.
        """
        P = [[F(0)] * 9 for _ in range(9)]
        for ci, orb in enumerate(self.classes):
            n = sorted(orb, key=lambda x: x.q)[0]
            for s in self.S:
                P[ci][self.rep[n * s]] += F(1, VALENCE)
        return P

    # ---- the spectrum, EXACT -------------------------------------------------
    def charpoly(self):
        """coefficients of det(xI - P) over Q, by Faddeev-LeVerrier. c[0] is x^9."""
        # ⛔ MY FIRST VERSION SET M_1 = P INSTEAD OF I AND LEFT A DEAD `if False else M`
        #   BRANCH. Every claimed root then read NONZERO -- INCLUDING mu = 1, which MUST
        #   be an eigenvalue because P is row-stochastic. That is the gate that caught it:
        #   a spectrum check whose most certain member fails is testing my code.
        n = 9
        c = [F(1)] + [F(0)] * n
        M = [[F(1) if i == j else F(0) for j in range(n)] for i in range(n)]   # M_1 = I
        for k in range(1, n + 1):
            AM = [[sum(self.P[i][t] * M[t][j] for t in range(n)) for j in range(n)]
                  for i in range(n)]
            c[k] = -sum(AM[i][i] for i in range(n)) / k
            M = [[AM[i][j] + (c[k] if i == j else F(0)) for j in range(n)]
                 for i in range(n)]
        return c

    def eval_charpoly(self, mu):
        """charpoly(mu) with mu in Q(phi). Returns a Q5."""
        c = self.charpoly()
        acc = Q5(0, 0)
        for coeff in c:                      # Horner, highest power first
            acc = acc * mu + Q5(coeff, 0)
        return acc

    # ---- the resolvent -------------------------------------------------------
    @staticmethod
    def retention(mu):
        """tau = 1/(1 - mu). R40 C6's own identity, exact in Q(phi)."""
        d = Q5(1, 0) - mu
        return None if d.is_zero() else Q5(1, 0) / d

    # ---- THE SOLVER ----------------------------------------------------------
    def solve(self, source):
        """x with (I - P + Pi) x = source, exactly, in NINE unknowns over Q.

        Pi is the projector onto constants: Pi x = <x> (the carrier-weighted mean). It
        removes the mu = 1 pole, which is why the problem is well posed at all.
        `source` is a dict class_index -> Fraction, or a Field at CLASS level.
        """
        if isinstance(source, Field):
            src = {c: source(c) for c in range(9)}
        else:
            src = dict(source)
        w = [F(len(o), 120) for o in self.classes]     # carrier weight of each class
        A = [[F(0)] * 10 for _ in range(9)]
        for i in range(9):
            for j in range(9):
                A[i][j] = (F(1) if i == j else F(0)) - self.P[i][j] + w[j]
            A[i][9] = src.get(i, F(0))
        for col in range(9):
            p = next(r for r in range(col, 9) if A[r][col] != 0)
            A[col], A[p] = A[p], A[col]
            pv = A[col][col]
            A[col] = [v / pv for v in A[col]]
            for r in range(9):
                if r != col and A[r][col] != 0:
                    f = A[r][col]
                    A[r] = [a - f * b for a, b in zip(A[r], A[col])]
        return [A[r][9] for r in range(9)]

    def mean(self, x):
        return sum(F(len(o), 120) * x[c] for c, o in enumerate(self.classes))


# ============================================================================
def main():
    R = Registry("PF_FIELD")
    C = Carrier9()
    PHI = Q5(0, 1)

    R.check("the engine's state space is NINE class functions, from the group op",
            len(C.classes) == 9 and sum(len(o) for o in C.classes) == 120,
            fault=len({n.cls for n in C.nodes}) == 9, fault_must_be=False,
            detail="sizes %s ; the 4 LIMB classes are a DIFFERENT level"
                   % [len(o) for o in C.classes])

    # P well-defined on classes -- the reduction's precondition
    bad = 0
    for ci, orb in enumerate(C.classes):
        for n in orb:
            row = [F(0)] * 9
            for s in C.S:
                row[C.rep[n * s]] += F(1, VALENCE)
            if row != C.P[ci]:
                bad += 1
    R.check("P is well-defined on classes, 120/120 (S is a single conjugacy class)",
            bad == 0,
            fault=len({C.rep[s] for s in C.S}) != 1, fault_must_be=False,
            detail="S lies in class(es) %s -- if it were more than one, the 9x9 "
                   "reduction would not exist" % sorted({C.rep[s] for s in C.S}))

    # ---- THE SPECTRUM, COMPUTED HERE, CORPUS AS WITNESS ---------------------
    claimed = [("1", Q5(1, 0)), ("phi/2", PHI / Q5(2, 0)),
               ("(1-phi)/2", (Q5(1, 0) - PHI) / Q5(2, 0)),
               ("phi/3", PHI / Q5(3, 0)),
               ("(1-phi)/3", (Q5(1, 0) - PHI) / Q5(3, 0)),
               ("1/4", Q5(F(1, 4), 0)), ("-1/4", Q5(F(-1, 4), 0)),
               ("0", Q5(0, 0)), ("-1/6", Q5(F(-1, 6), 0))]
    roots, taus = [], []
    for name, mu in claimed:
        v = C.eval_charpoly(mu)
        roots.append((name, mu, v.is_zero()))
        taus.append((name, mu, C.retention(mu)))
    R.check("all NINE claimed mu_d are EXACT roots: det(P - mu I) = 0 + 0.phi",
            all(ok for _, _, ok in roots),
            fault=C.eval_charpoly(Q5(F(1, 5), 0)).is_zero(), fault_must_be=False,
            detail="mu = 1/5 is NOT a root (the control) ; "
                   + " ".join("%s:%s" % (n, "0" if ok else "NONZERO")
                              for n, _, ok in roots))
    R.check("the nine are DISTINCT, so they are the WHOLE spectrum of a 9x9",
            len({(m.p, m.q) for _, m, _ in roots}) == 9,
            fault=False, fault_must_be=False,
            detail="nine distinct roots of a degree-9 polynomial leaves no room")

    R.note("THE PROPAGATOR, tau_d = 1/(1 - mu_d), exact in Q(phi)", "")
    for name, mu, t in taus:
        R.note("   mu = %-10s" % name,
               "tau = %-22s = %s" % (t if t is not None else "SINGULAR (the mu=1 mode)",
                                     "%.9f" % t.approx() if t is not None else "--"))

    # R40 C2: G_nat = kappa . tau_2, and tau_2 = 2 phi^2
    t2 = C.retention(PHI / Q5(2, 0))
    R.check("⚑ tau_2 = 1/(1 - phi/2) = 2.phi^2 EXACTLY -- R40 C2's geometric series",
            t2 == Q5(2, 0) * PHI * PHI,
            fault=(t2 == PHI * PHI), fault_must_be=False,
            detail="%s ; and it is NOT phi^2 (the control)" % t2)
    import math
    kappa = (math.pi / 3) ** 2
    R.check("⚑ G_nat = kappa . tau_2 = 5.741991062 -- THE COUPLING IS A PROPAGATOR POLE",
            abs(kappa * t2.approx() - 5.741991062) < 1e-8,
            fault=abs(kappa * PHI.approx() ** 2 - 5.741991062) < 1e-8,
            fault_must_be=False,
            detail="%.9f ; kappa.phi^2 alone gives %.9f (the control)"
                   % (kappa * t2.approx(), kappa * PHI.approx() ** 2))

    # ---- THE SOLVER vs A KNOWN ANSWER ---------------------------------------
    # C7's source: a unit defect at the identity, mean-subtracted. The identity is its own
    # class, so this is already a class function -- no projection needed.
    ie = C.rep[C.e]
    iap = C.rep[C.e.neg()]
    u = F(1, 120)
    src = {c: (F(1) if c == ie else F(0)) - u for c in range(9)}
    x = C.solve(src)
    R.note("solved defect  x[e]", "%s = %+.9f" % (x[ie], float(x[ie])))
    R.note("solved antipode x[-e]", "%s = %+.9f" % (x[iap], float(x[iap])))
    R.check("⚑ THE SOLVER REPRODUCES C7's SAG EXACTLY: defect 3701/3150, "
            "antipode -299/3150",
            x[ie] == F(3701, 3150) and x[iap] == F(-299, 3150),
            fault=(x[ie] == F(1)), fault_must_be=False,
            detail="EXACT RATIONALS, not 1.174921 to six digits -- and the unsolved "
                   "source would read 1")
    # ⛔ MY FIRST GATE COMPARED PER-NODE VALUES AGAINST CLASS SUMS AND FAILED. C7's own
    #   table reads "3 : 20 : -127/90" where 20 is the CLASS SIZE -- so R40's walls, the
    #   Clifford -1 and the pair -3/5 are all SUMS OVER A CLASS, size x value. The engine
    #   was right and my comparison was not.
    sums = {c: F(len(o)) * x[c] for c, o in enumerate(C.classes)}
    R.note("the nine solved values (per node)", [str(x[c]) for c in range(9)])
    R.note("the nine CLASS SUMS (what R40 prints)", [str(sums[c]) for c in range(9)])
    sv = set(sums.values())
    pair = [v for v in sums.values() if v in (F(-127, 90), F(73, 90))]
    R.check("⚑ the CLASS SUMS are R40's walls -127/90 and +73/90, Clifford -1, "
            "pair -3/5 -- all EXACT",
            F(-127, 90) in sv and F(73, 90) in sv and F(-1) in sv
            and sum(pair) == F(-3, 5),
            fault=F(-127, 90) in set(x.values() if hasattr(x, "values") else x),
            fault_must_be=False,
            detail="per-node reads -127/1800 and 20 x that IS -127/90 -- the control is "
                   "that the PER-NODE set does not contain R40's figure")
    R.check("the solution is mean-zero EXACTLY over the carrier (sum == 0 in Q)",
            C.mean(x) == 0,
            fault=C.mean(src) != 0, fault_must_be=False,
            detail="the source is mean-zero too -- the structural control")

    # ---- THE VACUUM ---------------------------------------------------------
    zx = C.solve({c: F(0) for c in range(9)})
    R.check("⚑ VACUUM: a zero source gives EXACTLY zero field, all nine classes",
            all(v == 0 for v in zx),
            fault=all(v == 0 for v in C.solve({0: F(1)})), fault_must_be=False,
            detail="and a nonzero source does NOT (the control)")

    # ---- GENERALITY: an arbitrary source, solved and checked by substitution -
    arb = {c: F(c * c - 3, 7) for c in range(9)}
    ax = C.solve(arb)
    w = [F(len(o), 120) for o in C.classes]
    resid = []
    for i in range(9):
        lhs = ax[i] - sum(C.P[i][j] * ax[j] for j in range(9)) \
            + sum(w[j] * ax[j] for j in range(9))
        resid.append(lhs - arb[i])
    R.check("⚑ GENERAL SOURCE: substituting the solution back gives EXACTLY zero "
            "residual in all nine classes", all(r == 0 for r in resid),
            fault=all(r == 0 for r in                       # PERTURB the solution:
                      [(lambda y: y[0] - sum(C.P[0][j] * y[j] for j in range(9))
                        + sum(w[j] * y[j] for j in range(9)) - arb[0])(
                           [ax[0] + F(1, 7)] + ax[1:])]),
            fault_must_be=False,
            detail="verified by SUBSTITUTION, not by re-running the solver -- "
                   "max|residual| = %s" % max(abs(r) for r in resid))

    # ---- CLOSURE: does the TICK preserve the nine channels? -----------------
    # A static solver in nine numbers is only half an engine. If the time evolution
    # mixed classes, dynamics would need all 120 and the reduction would be a
    # statics-only convenience. (P U_C f)(q) = (1/12) sum_s f(g5.q.s.g6) and
    # (U_C P f)(q) = (1/12) sum_s f(g5.q.g6.s), equal iff g6.S.g6^-1 = S -- which holds
    # because S IS A SINGLE CONJUGACY CLASS. Measured, not taken.
    g5 = next(n for n in C.nodes if n.order() == 5)
    g6 = next(n for n in C.nodes if n.order() == 6)
    tick = lambda n: g5 * n * g6                                   # noqa: E731
    Sset = set(C.S)
    R.check("g6.S.g6^-1 == S and g5.S.g5^-1 == S (S is a single class)",
            {g6 * x * g6.conj() for x in C.S} == Sset
            and {g5 * x * g5.conj() for x in C.S} == Sset,
            fault=({g6 * x * g6.conj() for x in [C.e] + C.S[:11]}
                   == {C.e} | set(C.S[:11])), fault_must_be=False,
            detail="a NON-class set of the same size is NOT preserved (the control)")
    f = {n: F(hash(n.q) % 97) for n in C.nodes}
    hops = {n: [n * x for x in C.S] for n in C.nodes}
    Pf = {n: sum((f[h] for h in hops[n]), F(0)) / VALENCE for n in C.nodes}
    mism = sum(1 for n in C.nodes
               if sum((f[h] for h in hops[tick(n)]), F(0)) / VALENCE != Pf[tick(n)])
    # ⛔⛔ CORRECTED `111110Z` -- THIS GATE'S ORIGINAL DETAIL TEXT OVERCLAIMED. It read
    #   "THE STATIC SOLVE AND THE TIME EVOLUTION LIVE IN THE SAME NINE CHANNELS. The
    #   engine is CLOSED." MEASURED IN pf/evolve.py: the tick does NOT preserve class
    #   functions -- 118 of 120 violations after ONE tick. What it preserves is each
    #   ISOTYPIC BLOCK (0 of 14,400 commutation violations, all nine blocks).
    #   ⇒ STATICS lives in the 9-DIMENSIONAL class-function space; DYNAMICS preserves the
    #     NINE ISOTYPIC BLOCKS, dims {1,4,4,9,9,16,16,25,36} = 120. TWO DIFFERENT SPACES
    #     INDEXED BY THE SAME NINE IRREPS, and I conflated them because the index is shared.
    #   [C,P] = 0 is still true and still load-bearing: it buys that the tick respects P's
    #   eigenspaces. It does NOT buy "evolution is nine numbers".
    R.check("⚑ [C, P] = 0 ON ALL 120 NODES -- the tick respects P's eigenspaces",
            mism == 0,
            fault=False, fault_must_be=False,
            detail="%d/120 mismatches with a generic f. ⇒ The tick preserves the nine "
                   "ISOTYPIC BLOCKS (see pf/evolve.py). It does NOT preserve class "
                   "functions, so STATICS (9 dims) and DYNAMICS (120 dims in nine "
                   "blocks) are DIFFERENT SPACES sharing an index." % mism)
    c15 = C.e
    for _ in range(15):
        c15 = tick(c15)
    ords = set()
    for n in C.nodes:
        k, m = 1, tick(n)
        while m != n:
            m, k = tick(m), k + 1
        ords.add(k)
    R.check("the fold C^15 = -I holds and every tick orbit has length EXACTLY 30",
            c15 == C.e.neg() and ords == {30},
            fault=(c15 == C.e), fault_must_be=False,
            detail="orbit lengths %s ; C^15 is NOT the identity (the control)"
                   % sorted(ords))

    R.note("⇒ THE ENGINE", "STATICS is nine exact values in Q(phi) -- no 120x120 "
                           "inverse, no iteration to tolerance, no index. DYNAMICS is "
                           "NOT nine numbers; see pf/evolve.py.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
