#!/usr/bin/env python3
"""The EDGE-LINK development, with the construction the NotationReference actually gives.

Verbatim (3 - C-PrimeFramework_NotationReference):
  "the native curvature object = group commutator of consecutive edge-transports, computed
   as the index-ordered product P=product q(L_i,L_{i+1}), q(v,w)=w.vbar (unit) -- NOT the
   parallel-transport holonomy (which is flat). Around the codim-2 edge-link (5
   cyclically-ordered common neighbours), Re(P) = -1/2; ... tr R = 0 => theta_dev = 120deg
   = 2pi/3 (order 3) ... Uniform over all 720 edges."

⛔ TWO DIFFERENT PRODUCTS AND I CONFLATED THEM:
   · the PROPER HOLONOMY telescopes to I and needs RIGHT-TO-LEFT  (flatness control)
   · the DEVELOPMENT is the FORWARD index-ordered product
   My first attempt had the direction right and the link UNORDERED; then I "fixed" the
   direction and broke it. The target Re(P) = -1/2 is the gate -- it is a stated number,
   so this cannot pass for the wrong reason.
⛔ AND THE LINK MUST BE CYCLICALLY ORDERED: consecutive members adjacent to each other.
   Index order is not cyclic order, and that was the actual defect.
"""
import sys, math, itertools, traceback
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "plate"))
OUT = open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/pf_link.txt", "w")
def say(s): OUT.write(s + "\n")

try:
    import plate
    PHI = (1 + 5 ** 0.5) / 2

    def mul(p, q):
        a1,b1,c1,d1 = p; a2,b2,c2,d2 = q
        return (a1*a2-b1*b2-c1*c2-d1*d2, a1*b2+b1*a2+c1*d2-d1*c2,
                a1*c2-b1*d2+c1*a2+d1*b2, a1*d2+b1*c2-c1*b2+d1*a2)
    def conj(p): return (p[0], -p[1], -p[2], -p[3])
    def trR(p):  return 4.0*p[0]*p[0] - 1.0
    def theta(p):
        t = (trR(p) - 1.0)/2.0
        return math.degrees(math.acos(max(-1.0, min(1.0, t))))

    F = [plate.tofloat(v) for v in plate.V]
    def qedge(v, w): return mul(F[w], conj(F[v]))
    def neigh(i):
        return [j for j in range(plate.N)
                if j != i and plate.qdot(plate.V[i], plate.V[j]) == plate.TARGET]

    def cyclic_order(link):
        """Order the link so CONSECUTIVE members are adjacent -- the actual cycle."""
        if not link: return []
        rem = set(link); cur = link[0]; rem.discard(cur); out = [cur]
        while rem:
            nxt = [j for j in rem if j in neigh(cur)]
            if not nxt: return None          # not a single cycle
            cur = nxt[0]; rem.discard(cur); out.append(cur)
        return out if out[0] in neigh(out[-1]) else None

    # ⚑ "Uniform over all 720 edges" is a strong claim. Test EVERY edge, not one.
    say("EDGE-LINK DEVELOPMENT over EVERY edge of the 600-cell")
    say("doc: 5 cyclically-ordered common neighbours, Re(P) = -1/2, tr R = 0, theta = 120 deg")
    say("")
    edges = []
    for i in range(plate.N):
        for j in neigh(i):
            if i < j: edges.append((i, j))
    say(f"  edges found = {len(edges)}   (doc says 720)")

    sizes = {}; res = {}; thetas = {}; unordered = 0
    for (i, j) in edges:
        link = [k for k in neigh(i) if k in neigh(j)]
        sizes[len(link)] = sizes.get(len(link), 0) + 1
        co = cyclic_order(link)
        if co is None:
            unordered += 1
            continue
        P = (1.0, 0.0, 0.0, 0.0)
        for a, b in zip(co, co[1:] + co[:1]):      # FORWARD index-ordered
            P = mul(P, qedge(a, b))
        r = round(P[0], 6); res[r] = res.get(r, 0) + 1
        t = round(theta(P), 4); thetas[t] = thetas.get(t, 0) + 1
    say(f"  link SIZE census      = {sizes}   (doc says 5)")
    say(f"  links not a single cycle = {unordered}")
    say(f"  Re(P) census          = {res}      (doc says -0.5)")
    say(f"  theta_dev census      = {thetas}   (doc says 120.0)")
    say("")
    ok_re = (set(res.keys()) == {-0.5})
    ok_th = all(abs(t - 120.0) < 1e-3 for t in thetas)
    say(f"  [{'PASS' if ok_re else 'FAIL'}] Re(P) = -1/2 on every edge")
    say(f"  [{'PASS' if ok_th else 'FAIL'}] theta_dev = 120 deg = 2pi/3 on every edge")
    say("")
    # ⛔ CONTROL: the UNORDERED (index-order) product must NOT give 120. If it did, the
    #   cyclic ordering would be doing nothing and my 'fix' would be unfalsifiable.
    i, j = edges[0]
    link = [k for k in neigh(i) if k in neigh(j)]
    P = (1.0, 0.0, 0.0, 0.0)
    for a, b in zip(link, link[1:] + link[:1]):
        P = mul(P, qedge(a, b))
    say(f"  CONTROL index-order (NOT cyclic) on edge {(i,j)}: Re = {P[0]:+.6f}  "
        f"theta = {theta(P):.4f} deg   (must NOT be 120)")
    say("")
    if ok_re and ok_th:
        kappa = 0.25 * (2*math.pi/3)**2
        say(f"  => Lambda = 2pi/3 REGENERATED FROM MY OWN 120 VERTICES.")
        say(f"     kappa = 1/4*(2pi/3)^2 = {kappa:.9f}   (doc: 1.096623)")
        say(f"     (pi/3)^2              = {(math.pi/3)**2:.9f}")
        gap = 1.0/(2*PHI*PHI)
        say(f"     gap = 1/(2 phi^2) = {gap:.9f}")
        say(f"     G_nat = kappa/gap = {kappa/gap:.9f}   (doc: 5.741991 = 2 phi^2 pi^2/9)")
        say(f"     2 phi^2 pi^2 / 9  = {2*PHI*PHI*math.pi*math.pi/9:.9f}")
except Exception:
    say("EXCEPTION:"); say(traceback.format_exc())
OUT.close()
