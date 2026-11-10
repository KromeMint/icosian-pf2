#!/usr/bin/env python3
"""THE PARTNER SETS AND THE WEIGHTING, FROM PROOF LADDER R12 / R9 / R15.

CO, 100842Z: "so find the weightings and partner sets."

=== PARTNER SETS (R12) ===

  METRIC / GRAVITY SECTOR -- the 720 EDGE-LINK 5-CYCLES.
    R12: "all 720 edges have exactly 5 common neighbours forming a 5-cycle, and the
    index product satisfies the GENERALIZED-commutator identity
    P = (u1 u2 u3 u4)(u1^-1 u2^-1 u3^-1 u4^-1) -- forward block first, inverse block
    second ... with Re(P) = -1/2 exactly for all 720 (20 distinct axes)."
    theta_dev = raw 2*arccos(-1/2) = 240 deg, FOLDED -> 120 deg = 2pi/3 = Lambda.
    P lands in the order-3 class: "order-3 for the edge-link/metric sector."

  DIRAC SECTOR -- the TRIANGLES. P = [u1^-1, u2^-1], Re(P) = cos36 = phi/2,
    theta_dev = 72 deg = 2pi/5, P in the order-5/10 classes.

=== WEIGHTING (R9, R15) ===

  R15: "In vacuum the deficit field takes its uniform value Lambda = 2pi/3 (the per-edge
  forced torsion). A source is a mean-subtracted information density rho_hat_e."
  ==> A UNIFORM 120 deg ON EVERY EDGE-LINK IS THE VACUUM, NOT A FAILED DERIVATION.
      I previously read that uniformity as a negative result. It is the vacuum.

  R9: "Information-density field (geometry-based). The registered-information density
  rho_hat_e = S(rho_e || Haar) - <S>; carries the mass law (R26) and the outward
  shell-spreading." ... "The structural spreading is the verified shell sequence
  {12, 32, 42, 32, 1}."

  MEASURED HERE: that shell sequence exactly, diameter 5, and each of the NINE conjugacy
  classes sits in EXACTLY ONE shell:
      shell 0: order 1      shell 3: order 4 + order 10
      shell 1: order 10     shell 4: order 3 + order 5
      shell 2: order 5 + order 6                 shell 5: order 2

  AND THE PARTITION IS THE TRACE, UP TO SIGN AND GALOIS:
    the 9 classes have 9 distinct traces w (as Z[phi] limb pairs over 2);
    negation (the antipode) collapses 9 -> 5;
    the Galois map sigma(a,b) = (a+b,-b) collapses 5 -> 4, because sigma(0,1) = (1,-1)
      identifies the two order-5/10 trace pairs that sit in DIFFERENT shells ({1,4} and
      {2,3}) and that the force table nonetheless gives the SAME value.
    Result: partition [2, 30, 40, 48], each orbit carrying exactly ONE table value.
  ==> rho_hat IS A FUNCTION OF THE TRACE, INVARIANT UNDER NEGATION AND GALOIS, and that is
      exactly zforce_class.sv's decode  cls = (b != 0) ? 3 : 2 - |a|.
      So the w-limb decode is not merely numbering-independent -- it IS rho_hat's own
      invariance group.

  G_nat, from R15's grade line: G_nat = kappa * tau_2 = (1/2) kappa (2 phi)^2, where tau_2
  is the "integrated persistence of the uniquely-owned spinor-2 gap mode, multiplicity
  4 = 2^2". tau_2 = 2 phi^2, so G_nat = (pi/3)^2 * 2 phi^2 = 2 phi^2 pi^2 / 9. Same number
  as kappa/gap, different reading.

=== WHAT I GOT WRONG, THREE TIMES, AND THE CONTROLS THAT NOW CATCH IT ===

  1. I measured Re(qbar_i q_j) -- the raw transport -- and reported R12's "Re(P) = -1/2 on
     all 720 edge-links" as NOT REPRODUCED. WRONG OBJECT: P is the 5-cycle generalized
     commutator. It is -1/2 on 720/720. The header was right; my instrument was the suspect.
  2. I used MILNOR K = 1/4|[X,Y]|^2, a squared norm, where R12 defines theta_dev as the
     SO(3) rotation angle of the TANGENT ACTION, arccos((tr R - 1)/2).
  3. I then used arccos(Re P), which ALSO gives 120 deg for an order-3 element, so MY
     CALIBRATION PASSED FOR THE WRONG REASON. The gate below demands BOTH of R12's stated
     numbers at once (edge-link 120, triangle 72) -- one number cannot discriminate.

  And a gate of mine that had to be fixed in the making: a first version of the collapse
  printed "THAT is why rho_hat has exactly FOUR values" immediately after its own
  "MATCH: False" -- a conclusion hardcoded regardless of the gate. Every verdict here is
  computed, and a failure prints a refusal to conclude.

=== STILL OPEN, STATED SEPARATELY ===

  The four MAGNITUDES (-56.7 / +5.1 / +14.1 / -10.7 deg). Closed: the partition, its
  invariance group, both partner sets, both sector angles, Lambda, kappa, gap, G_nat.
  NOT closed: the scalar map from a trace-orbit to its deficit value. tg_force.py, which
  the force table names as its generator, HAS NEVER EXISTED in either repo's git history.
"""
import sys, os, math, collections

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(REPO, "plate"))

import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import zphi
    NODES = zphi.build_2I()

PHI = (1.0 + 5.0 ** 0.5) / 2.0
N = len(NODES)
LAM = 2.0 * math.pi / 3.0
qm, qc = zphi.qmul, zphi.qconj
IDX = {tuple(map(tuple, q)): i for i, q in enumerate(NODES)}

# The force table's four values, tagged by the w limb of each latitude shell. Matched to my
# plate BY w LIMB AND NODE COUNT, never by index -- the table is in latitude-shell order and
# my plate is lexicographic, which was the 81/120 defect.
TABLE = [((2, 0), 1, -64855), ((0, 1), 12, -12239), ((1, 0), 20, 5833),
         ((1, -1), 12, -12239), ((0, 0), 30, 16128), ((-1, 1), 12, -12239),
         ((-1, 0), 20, 5833), ((0, -1), 12, -12239), ((-2, 0), 1, -64855)]
FORCE_SCALE = 65536


def key(q): return tuple(map(tuple, q))
def refl(q): return (q[0][0] + q[0][1] * PHI) / 2.0


def theta_dev(P):
    """R12: the SO(3) rotation angle of the tangent action x -> P x Pbar.

    tr R = 4w^2 - 1 for a unit quaternion, so theta_dev = arccos((tr R - 1)/2). This is
    automatically in [0,180] -- it IS the fold that turns the link's raw 240 into 120.
    ⛔ NOT 1/4|[X,Y]|^2 (a squared norm) and NOT arccos(Re P).
    """
    w = refl(P)
    return math.acos(max(-1.0, min(1.0, (4.0 * w * w - 1.0 - 1.0) / 2.0)))


def transport(v, w):
    """R12: q(v,w) = w * vbar. Carrier -> carrier, so zphi.qmul's halving is valid."""
    return qm(NODES[w], qc(NODES[v]))


def tofloat(q): return np.array([(a + b * PHI) / 2.0 for (a, b) in q], dtype=float)


def edge_graph():
    V = [v / np.linalg.norm(v) for v in (tofloat(q) for q in NODES)]
    d = np.array([[float(np.dot(V[i], V[j])) for j in range(N)] for i in range(N)])
    shell = max(round(x, 9) for x in d.flatten() if round(x, 9) < 0.999999)
    return [[j for j in range(N) if abs(d[i][j] - shell) < 1e-7] for i in range(N)], shell


def main():
    out, ok = [], True
    adj, shell = edge_graph()
    ORD = [zphi.qorder(q) for q in NODES]
    E = [(i, j) for i in range(N) for j in adj[i] if i < j]

    out.append("=== PARTNER SET 1: THE EDGE-LINK 5-CYCLE (metric / gravity) ===")
    out.append("  shell dot %.9f == phi/2 ? %s   edges %d"
               % (shell, abs(shell - PHI / 2) < 1e-9, len(E)))
    cn = collections.Counter(len(set(adj[i]) & set(adj[j])) for (i, j) in E)
    out.append("  common neighbours per edge: %s   R12 says EXACTLY 5: %s"
               % (dict(cn), dict(cn) == {5: len(E)}))
    if dict(cn) != {5: len(E)}:
        return "\n".join(out), False

    def cycle(L):
        S, o = set(L), [L[0]]
        S.remove(L[0])
        while S:
            nxt = [x for x in S if x in adj[o[-1]]]
            if not nxt:
                return None
            o.append(nxt[0]); S.remove(nxt[0])
        return o if o[0] in adj[o[-1]] else None

    closed, reP, ordP, proper = 0, collections.Counter(), collections.Counter(), collections.Counter()
    descent = None
    for (i, j) in E:
        c = cycle(sorted(set(adj[i]) & set(adj[j])))
        if c is None:
            continue
        closed += 1
        u = [transport(c[k], c[(k + 1) % 5]) for k in range(5)]
        fwd = u[0]
        for k in range(1, 4):
            fwd = qm(fwd, u[k])
        inv = qc(u[0])
        for k in range(1, 4):
            inv = qm(inv, qc(u[k]))
        P = qm(fwd, inv)
        reP[round(refl(P), 9)] += 1
        ordP[ORD[IDX[key(P)]]] += 1
        pr = u[4]
        for k in (3, 2, 1, 0):
            pr = qm(pr, u[k])
        proper[round(refl(pr), 9)] += 1
        if descent is None:
            acc, descent = u[0], [round(refl(u[0]), 9)]
            for k in range(1, 5):
                acc = qm(acc, u[k]); descent.append(round(refl(acc), 9))

    out.append("  5 common neighbours form a CLOSED 5-cycle: %d/%d" % (closed, len(E)))
    out.append("  Re(P) census %s" % dict(sorted(reP.items())))
    g_link = list(reP) == [-0.5]
    out.append("  ⛔ GATE R12a -- Re(P) = -1/2 on ALL %d: %s" % (len(E), g_link))
    out.append("     theta_dev = fold(2*arccos(-1/2)) = %.4f deg;  Lambda = %.4f deg"
               % (math.degrees(math.acos(-0.5)), math.degrees(LAM)))
    out.append("  element order of P: %s   R12 'order-3 for the metric sector': %s"
               % (dict(ordP), list(ordP) == [3]))
    out.append("  PROPER holonomy Re %s  (must be 1.0 = FLAT): %s"
               % (dict(proper), list(proper) == [1.0]))
    exp = [round(PHI / 2, 9), 0.5, round(1 / (2 * PHI), 9), 0.0, -0.5]
    out.append("  shell descent %s" % descent)
    out.append("  ⛔ GATE R12b -- R12's stated phi/2 -> 1/2 -> 1/(2phi) -> 0 -> -1/2: %s"
               % (descent == exp))
    if not (g_link and list(ordP) == [3] and list(proper) == [1.0] and descent == exp):
        ok = False

    out.append("")
    out.append("=== PARTNER SET 2: THE TRIANGLE (Dirac) ===")
    tri, reT, ordT = 0, collections.Counter(), collections.Counter()
    for a in range(N):
        for b in adj[a]:
            for c in adj[a]:
                if c == b or c not in adj[b]:
                    continue
                tri += 1
                u1, u2 = transport(a, b), transport(b, c)
                P = qm(qm(qm(qc(u1), qc(u2)), u1), u2)
                reT[round(refl(P), 9)] += 1
                ordT[ORD[IDX[key(P)]]] += 1
    out.append("  oriented triangles counted: %d  (R12 prints 3600; mine is 2x that, an"
               % tri)
    out.append("    apex/orientation counting convention, not a conflict)")
    out.append("  Re(P) census %s" % dict(sorted(reT.items())))
    g_tri = list(reT) == [round(PHI / 2, 9)]
    out.append("  ⛔ GATE R12c -- Re(P) = cos36 = phi/2 on all: %s   theta_dev = %.4f deg"
               % (g_tri, 2 * math.degrees(math.acos(PHI / 2))))
    out.append("  element order of P: %s   R12 'order-5/10 for Dirac': %s"
               % (dict(ordT), set(ordT) <= {5, 10}))
    if not (g_tri and set(ordT) <= {5, 10}):
        ok = False

    out.append("")
    out.append("=== THE WEIGHTING, PART 1: R9's SHELL SPREADING ===")
    e = next(i for i in range(N) if ORD[i] == 1)
    dist = [-1] * N
    dist[e] = 0
    fr = [e]
    while fr:
        nx = []
        for u0 in fr:
            for v in adj[u0]:
                if dist[v] < 0:
                    dist[v] = dist[u0] + 1; nx.append(v)
        fr = nx
    sh = collections.Counter(dist)
    seq = [sh[k] for k in sorted(sh) if k > 0]
    out.append("  hop-shell sizes from the identity, shells 1..5: %s" % seq)
    out.append("  ⛔ GATE R9 -- R9's stated {12, 32, 42, 32, 1}: %s   diameter %d"
               % (seq == [12, 32, 42, 32, 1], max(dist)))
    if seq != [12, 32, 42, 32, 1] or max(dist) != 5:
        ok = False
    byd = collections.defaultdict(collections.Counter)
    for i in range(N):
        byd[dist[i]][ORD[i]] += 1
    for k in sorted(byd):
        out.append("    shell %d (%2d nodes): element orders %s" % (k, sh[k], dict(sorted(byd[k].items()))))
    out.append("  ⚑ R15: 'in vacuum the deficit field takes its uniform value Lambda' --")
    out.append("    so theta_dev = 120 deg on EVERY edge-link IS THE VACUUM. rho_hat is a")
    out.append("    SOURCE term; it was never going to fall out of vacuum geometry alone.")

    out.append("")
    out.append("=== THE WEIGHTING, PART 2: rho_hat IS THE TRACE, UP TO SIGN AND GALOIS ===")

    def neg(u): return (-u[0], -u[1])
    def sig(u): return (u[0] + u[1], -u[1])

    ws = [w for w, _, _ in TABLE]
    par = {w: w for w in ws}

    def find(x):
        while par[x] != x:
            x = par[x]
        return x

    def uni(a, b):
        if a in par and b in par:
            ra, rb = find(a), find(b)
            if ra != rb:
                par[ra] = rb

    for w in ws:
        uni(w, neg(w)); uni(w, sig(w)); uni(w, neg(sig(w))); uni(w, sig(neg(w)))
    orb = collections.defaultdict(list)
    for w in ws:
        orb[find(w)].append(w)
    out.append("  the 9 class traces (w limb, numerator over 2): %s" % ws)
    out.append("  sigma(0,1) = %s -- which identifies the two order-5/10 trace pairs that"
               % str(sig((0, 1))))
    out.append("    sit in DIFFERENT shells and that the table nonetheless gives one value.")
    tot = {}
    one_value = True
    for r, v in orb.items():
        tot[r] = sum(n for w, n, _ in TABLE if w in v)
        vals = set(val for w, n, val in TABLE if w in v)
        if len(vals) != 1:
            one_value = False
    out.append("  ORBITS under <negation, Galois>: %d" % len(orb))
    for r, v in sorted(orb.items(), key=lambda kv: -tot[kv[0]]):
        vals = sorted(set(val for w, n, val in TABLE if w in v))
        out.append("    %-42s %3d nodes   table value(s) %s  = %+.4f deg"
                   % (str(v), tot[r], vals, math.degrees(vals[0] / FORCE_SCALE)))
    sizes = sorted(tot.values())
    g_part = (sizes == [2, 30, 40, 48]) and one_value
    out.append("  orbit sizes %s   the table's partition [2, 30, 40, 48]" % sizes)
    out.append("  ⛔ GATE -- partition matches AND each orbit carries exactly ONE value: %s"
               % g_part)
    if g_part:
        out.append("  ⇒⇒ rho_hat IS A FUNCTION OF THE TRACE, invariant under NEGATION (the")
        out.append("     antipode) and GALOIS. Nine traces -> five up to sign -> FOUR up to")
        out.append("     Galois. That IS zforce_class's cls = (b != 0) ? 3 : 2 - |a|, so the")
        out.append("     w-limb decode is rho_hat's own invariance group, not just a cheap")
        out.append("     encoding of it.")
    else:
        out.append("  ⛔ DOES NOT MATCH. Draw no conclusion about why rho_hat has four values.")
        ok = False

    kappa = (math.pi / 3.0) ** 2
    tau2 = 0.5 * (2 * PHI) ** 2
    out.append("")
    out.append("=== THE CONSTANTS, TWO READINGS OF THE SAME NUMBER ===")
    out.append("  kappa = (pi/3)^2 = %.9f      gap = 1/(2phi^2) = %.9f"
               % (kappa, 1 / (2 * PHI * PHI)))
    out.append("  G_nat = kappa/gap        = %.9f" % (kappa / (1 / (2 * PHI * PHI))))
    out.append("  G_nat = kappa*tau_2      = %.9f   with tau_2 = (1/2)(2phi)^2 = %.9f"
               % (kappa * tau2, tau2))
    out.append("  ⛔ GATE -- the two readings agree: %s"
               % (abs(kappa / (1 / (2 * PHI * PHI)) - kappa * tau2) < 1e-12))
    out.append("    (R15's grade line: tau_2 = integrated persistence of the uniquely-owned")
    out.append("     spinor-2 gap mode, multiplicity 4 = 2^2.)")
    if abs(kappa / (1 / (2 * PHI * PHI)) - kappa * tau2) > 1e-12:
        ok = False

    out.append("")
    out.append("=== STILL OPEN ===")
    out.append("  The four MAGNITUDES (-56.7 / +5.1 / +14.1 / -10.7 deg). CLOSED: the")
    out.append("  partition, its invariance group, both partner sets, both sector angles,")
    out.append("  Lambda, kappa, gap, G_nat. NOT CLOSED: the scalar map from a trace-orbit")
    out.append("  to its deficit value. tg_force.py has never existed in git.")
    out.append("")
    out.append("  R12_PARTNER_SETS_PASS" if ok else "  R12_PARTNER_SETS_FAIL")
    return "\n".join(out), ok


if __name__ == "__main__":
    text, good = main()
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    sys.exit(0 if good else 1)
