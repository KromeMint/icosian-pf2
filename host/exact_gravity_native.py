#!/usr/bin/env python3
"""exact_gravity_native.py -- THE CORPUS GRAVITY SECTOR IN EXACT Z[phi] STRING MATH.
100604Z NOV 26.

CO: "I want to see the numbers from our native corpus based calculations, using our native
arithmetic and the golden quaternion string math."

⛔⛔ THIS FIXES A REAL WEAKNESS IN M124. There I reported Re(P) = -0.5 and theta = 120.0 deg
   and called the gravity sector "regenerated". The ADJACENCY was exact Z[phi], but the
   quaternion products and the trace were FLOAT64. A float -0.5 is not the native number.
   In the native representation the answer is an EXACT LIMB PAIR.

Carrier limbs are quaternion NUMERATORS OVER 2 (zphi.py), so Re(P) = -1/2 means the
w-component limb pair is EXACTLY (-1, 0). Integer identity, nothing to round.

Products use plate/zphi's own `qmul` -- the SAME exact multiply the tick uses, which maps
V to V and whose `zhalf` ASSERTS divisibility by 2 on every single product. So every
multiply in this file is self-checking.
⛔ `a + b*phi` IS NEVER FORMED. M54: that sum catastrophically cancels in float; my own
   print read 0.000e+00 at rung 46 where the truth was ~1e-10.
⛔ WHAT STAYS FLOAT AND WHY THAT IS CORRECT: theta_dev = arccos((tr R - 1)/2) is a
   TRANSCENDENTAL -- 120 degrees is not in Z[phi]. So the NATIVE result is the exact TRACE
   (an integer pair) and the angle is its float interpretation. Claiming an exact 120 would
   be false; claiming an exact trace is not.
"""
import sys, os, math, traceback
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "plate"))

OUT = open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/exact_grav.txt", "w")
def say(s): OUT.write(s + "\n")

try:
    import plate
    from zphi import (zadd, zsub, zmul, zneg, zsigma, zhalf,
                      ZERO, ONE, PHI, IPHI, TWO, FOUR,
                      qmul, qconj, qneg, qnorm2)

    V = plate.V
    N = plate.N

    def zstr(u):
        return f"({u[0]:+d},{u[1]:+d})"

    # ---- q(v,w) = w * conj(v), EXACT, numerator over 2
    def qedge(v, w):
        return qmul(V[w], qconj(V[v]))

    def neigh(i):
        return [j for j in range(N)
                if j != i and plate.qdot(V[i], V[j]) == plate.TARGET]

    def cyclic_order(link):
        """Order the link so CONSECUTIVE members are adjacent. Index order is NOT cyclic
        order and that was my bug in M124."""
        if not link:
            return None
        rem = set(link); cur = link[0]; rem.discard(cur); out = [cur]
        while rem:
            nxt = [j for j in rem if j in neigh(cur)]
            if not nxt:
                return None
            cur = nxt[0]; rem.discard(cur); out.append(cur)
        return out if out[0] in neigh(out[-1]) else None

    say("=" * 92)
    say("THE CORPUS GRAVITY SECTOR, IN EXACT Z[phi] -- NO FLOAT IN THE PRODUCT CHAIN")
    say("=" * 92)
    say("Carrier limbs are numerators over 2. An element is a pair (a,b) = a + b*phi.")
    say("Products via plate/zphi qmul, whose zhalf ASSERTS divisibility by 2 every time.")
    say("")

    # ---------------------------------------------------- the generators, exactly
    say("THE TWO GENERATORS AS EXACT LIMBS")
    for nm, idx in (("g5", plate.G5), ("g6", plate.G6)):
        q = V[idx]
        say(f"  {nm} = [ " + "  ".join(zstr(c) for c in q) + " ] / 2")
        say(f"     Re limb = {zstr(q[0])}  ->  Re = ({q[0][0]} + {q[0][1]}*phi)/2")
        say(f"     numerator norm |q|^2 = {zstr(qnorm2(q))}   (unit <=> (4,0))")
        # ⛔ I left a dead placeholder here that printed an EMPTY field. M75: "DEAD CODE
        #   MADE A COLUMN A LIE." A blank column reads as a measurement that was taken.
        #   The order is computed exactly, by repeated qmul, or it is not printed.
        from zphi import qorder
        say(f"     quaternion order = {qorder(q)}   (exact, by repeated qmul; None = did not close)")
    say("")

    # ---------------------------------------------------- the edge-link development, EXACT
    edges = [(i, j) for i in range(N) for j in neigh(i) if i < j]
    say(f"EDGE-LINK DEVELOPMENT, EXACT, OVER ALL {len(edges)} EDGES")
    say("  corpus construction: FORWARD index-ordered product P = prod q(L_i, L_{i+1})")
    say("  around the codim-2 edge-link of 5 CYCLICALLY-ORDERED common neighbours.")
    say("")
    wcensus = {}
    trcensus = {}
    bad_cycle = 0
    for (i, j) in edges:
        link = [k for k in neigh(i) if k in neigh(j)]
        co = cyclic_order(link)
        if co is None:
            bad_cycle += 1
            continue
        P = plate.V[plate.CENTER]                      # the exact identity, numerator (2,0)
        for a, b in zip(co, co[1:] + co[:1]):
            P = qmul(P, qedge(a, b))
        w = P[0]
        wcensus[w] = wcensus.get(w, 0) + 1
        # tr R = 4*Re^2 - 1 with Re = w/2  =>  tr R = w*w - 1, EXACTLY, in Z[phi]
        tr = zsub(zmul(w, w), ONE)
        trcensus[tr] = trcensus.get(tr, 0) + 1
    say(f"  links not a single cycle : {bad_cycle}")
    say(f"  EXACT w-limb census      : " +
        ", ".join(f"{zstr(k)} x {v}" for k, v in sorted(wcensus.items())))
    say(f"  EXACT tr R census        : " +
        ", ".join(f"{zstr(k)} x {v}" for k, v in sorted(trcensus.items())))
    say("")
    ok_w = (set(wcensus.keys()) == {(-1, 0)})
    ok_tr = (set(trcensus.keys()) == {(0, 0)})
    say(f"  [{'PASS' if ok_w else 'FAIL'}] w-limb == (-1,0) on every edge"
        f"   =>  Re(P) = -1/2 EXACTLY, as an integer pair")
    say(f"  [{'PASS' if ok_tr else 'FAIL'}] tr R  == ( 0,0) on every edge"
        f"   =>  the trace is EXACTLY ZERO in Z[phi]")
    say("")
    say("  ⚑ THE NATIVE NUMBER IS (-1,0) AND (0,0). Not -0.5 and not 0.0 -- integer pairs.")
    say("    theta_dev = arccos((trR-1)/2) = arccos(-1/2) = 2pi/3 is the TRANSCENDENTAL")
    say("    INTERPRETATION of the exact trace (0,0), and is reported as DERIVED:")
    say(f"      arccos(-1/2) = {math.degrees(math.acos(-0.5)):.6f} deg = {2*math.pi/3:.9f} rad = Lambda")
    say("")

    # ---------------------------------------------------- NEGATIVE CONTROL, exact
    i, j = edges[0]
    link = [k for k in neigh(i) if k in neigh(j)]
    P = plate.V[plate.CENTER]
    for a, b in zip(link, link[1:] + link[:1]):        # INDEX order, NOT cyclic
        P = qmul(P, qedge(a, b))
    say(f"  CONTROL index-order (NOT cyclic) on edge {(i,j)}:")
    say(f"    w-limb = {zstr(P[0])}   tr R = {zstr(zsub(zmul(P[0], P[0]), ONE))}"
        f"   (must DIFFER from (-1,0)/(0,0))")
    say("")

    # ---------------------------------------------------- the nine shells, exactly
    import collections
    cnt = collections.Counter()
    for i in range(N):
        for j in range(N):
            cnt[plate.qdot(V[i], V[j])] += 1
    say("THE NINE SHELLS, EXACT LIMBS (the dot is a class function on 14,400 pairs)")
    for k in sorted(cnt, key=lambda t: (t[0] + t[1] * 1.618033988749895)):
        say(f"  dot = {zstr(k):>12}  count {cnt[k]:>5}   ->  (4-dot)/2 = "
            f"{zstr(zhalf(zsub(FOUR, k)))}")
    say(f"  distinct values = {len(cnt)}  (want 9);  limbs seen = "
        f"{sorted({x for k in cnt for x in k})}")
    say("")
    say("  ⚑ (4-dot)/2 is zsep's geometry factor and EVERY ONE IS AN EXACT SMALL PAIR.")
    say("    zhalf asserts the division by 2, so 'every dot limb is even' is PROVED here,")
    say("    not assumed -- it would raise rather than round.")
    say("")

    # ---------------------------------------------------- phi^m is a Fibonacci pair, exactly
    say("THE PHI LADDER, EXACT: phi^m as a limb pair must be (F(m-1), F(m))")
    F = [0, 1]
    for n in range(2, 40):
        F.append(F[-1] + F[-2])
    acc = ONE
    bad = 0
    for m in range(1, 31):
        acc = zmul(acc, PHI)
        if acc != (F[m - 1], F[m]):
            bad += 1
    say(f"  m = 1..30 compared against Fibonacci: {bad} mismatches"
        f"   {'<- EXACT' if bad == 0 else '<- WRONG'}")
    say(f"  phi^30 = {zstr(acc)}   (F(29), F(30)) = ({F[29]}, {F[30]})")
    say(f"  phi * phi^-1 = {zstr(zmul(PHI, IPHI))}   (must be (1,0))")
    say(f"  phi^2 - phi - 1 = {zstr(zsub(zsub(zmul(PHI, PHI), PHI), ONE))}   (must be (0,0))")
    say("")

    # ---------------------------------------------------- the tick, exactly
    say("THE TICK IN EXACT Z[phi]: C(q) = g5 q g6")
    g5, g6 = V[plate.G5], V[plate.G6]
    worst = 0
    antipode_ok = 0
    for n in range(N):
        q = V[n]
        c = q
        for _ in range(15):
            c = qmul(qmul(g5, c), g6)
        if c == qneg(q):
            antipode_ok += 1
        for _ in range(15):
            c = qmul(qmul(g5, c), g6)
        if c != q:
            worst += 1
        for comp in q:
            worst = worst  # limbs untouched
    say(f"  C^15 == -q  on {antipode_ok} of {N} nodes      (the SPINOR COVER, exact)")
    say(f"  C^30 != q   on {worst} of {N} nodes            (must be 0)")
    say(f"  max |limb| over all 120 vertices = "
        f"{max(max(abs(x) for c in V[n] for x in c) for n in range(N))}")
    say("")
    say("=" * 92)
    say("EVERY NUMBER ABOVE IS AN INTEGER PAIR IN Z[phi]. The only floats are the two")
    say("transcendental ANGLES, each labelled as derived from an exact trace.")
    say("=" * 92)
except Exception:
    say("EXCEPTION:")
    say(traceback.format_exc())
OUT.close()
