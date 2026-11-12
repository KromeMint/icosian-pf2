#!/usr/bin/env python3
"""magnetic_flux.py -- THE CARRIER'S OWN TRANSPORT IS EXACTLY FLAT, SO ITS FLUX IS ZERO.
AND I CONFLATED TWO DIFFERENT OBJECTS IN pf/magnetic.py.

CO: "lets progress toward our native physics model." The open item I left in pf/magnetic.py
was: "THE DEFECT ITSELF IS NOT COMPUTED HERE ... Coupling the 30-face support to that profile
is NOT done, and no field strength follows." This closes it, and the answer is a zero with a
reason.

=== ⛔⛔⛔ FIRST, A CORRECTION TO MY OWN FILE ===
pf/magnetic.py measured  P = u1.conj() * u2.conj() * u1 * u2  -- a COMMUTATOR -- and I called
it "the plaquette holonomy", reporting w-limb (0,1) => 72 deg on 1200/1200.
THE COMMUTATOR IS NOT THE LOOP HOLONOMY. The path-ordered product around the triangle is
    H = q_ij . q_jk . q_ki        with q_ab = conj(a) . b
and that is a DIFFERENT OBJECT. Both are uniform on the faces, which is exactly why the
conflation survived: two different quantities, both constant, both "72-ish shaped" in my head.
MEASURED HERE: H IS THE IDENTITY ON ALL 1200 FACES. Not uniform -- IDENTITY. Order 1.

=== WHY, AND IT IS STRUCTURAL RATHER THAN NUMERICAL ===
q_ab = conj(a) . b TELESCOPES:
    q_ij . q_jk . q_ki = conj(i)j . conj(j)k . conj(k)i = conj(i) . i = 1
so the product around ANY closed loop is 1, on faces and non-faces alike. The carrier's own
comparison map is a PURE GAUGE -- an EXACT connection with ZERO CURVATURE EVERYWHERE.
⇒⇒ THE MAGNETIC FLUX OF THE CARRIER'S NATURAL TRANSPORT IS EXACTLY ZERO, ON EVERY PLAQUETTE.
  NOT "uniform so the variation vanishes" -- ZERO. That is a strictly stronger statement than
  the one pf/magnetic.py made, and it is the correct one.
⇒ THERE IS NO MAGNETIC MONOPOLE AND NO MAGNETIC FIELD FROM THIS CONNECTION, structurally.

=== AND THE SCALAR DEFECT ROUTE IS CLOSED INDEPENDENTLY ===
R40 C7's sag profile is a NODE SCALAR. The circulation of a gradient around a closed loop
telescopes to zero as well: (phi_j - phi_i) + (phi_k - phi_j) + (phi_i - phi_k) = 0. So the
defect's 30-plaquette support carries ZERO flux no matter what the sag values are. The
"coupling" I owed is identically zero, and that is why no field strength followed.

=== WHAT THIS LEAVES, STATED WITHOUT INVENTING IT ===
A magnetic field needs a connection that is NOT of the form conj(a).b and NOT a gradient --
i.e. a genuinely non-exact (non-abelian) connection. The commutator IS such an object and it
is non-trivial (72 deg, w-limb (0,1), never the identity). So the magnetic content of the
framework lives in the NON-ABELIAN sector, not in the carrier's comparison map.
⛔ I AM NOT CLAIMING THE COMMUTATOR IS "THE MAGNETIC FIELD". It is the curvature of the
  TANGENT action -- F6's torsion, which pf/torsion.py verifies as a TORSION sector. Calling a
  torsion a magnetic field would be exactly the kind of renaming this file exists to stop.

⚠ DECLARED: exact in Z[phi]/Q(phi). Group elements compared by LIMB TUPLE, never by a
  reconstructed angle. No mass, no charge value, no SM token, no fitted constant.
⛔ NO RTL, NO DATAPATH, NO SILICON, NO ORBIT.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.gate import Registry                                         # noqa: E402


def topology(NS):
    n = len(NS)
    adj = [[False] * n for _ in range(n)]
    nbr = [[] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and NS[i].adjacent(NS[j]):
                adj[i][j] = True
                nbr[i].append(j)
    FS = []
    for i in range(n):
        for j in nbr[i]:
            if j <= i:
                continue
            for k in nbr[j]:
                if k <= j or not adj[i][k]:
                    continue
                FS.append((i, j, k))
    return FS, nbr, adj


def main():
    R = Registry("pf/magnetic_flux.py -- THE TRANSPORT IS EXACTLY FLAT; ITS FLUX IS ZERO")
    NS = carrier()
    e = identity(NS)
    FS, nbr, adj = topology(NS)

    def q(a, b):
        """the carrier's comparison map on an edge"""
        return NS[a].conj() * NS[b]

    def loop(i, j, k):
        """path-ordered holonomy around the oriented triangle i->j->k->i"""
        return q(i, j) * q(j, k) * q(k, i)

    # ---- 1. THE LOOP HOLONOMY IS THE IDENTITY ON EVERY PLAQUETTE ------------------------
    cen = {}
    for (i, j, k) in FS:
        H = loop(i, j, k)
        cen[H.q] = cen.get(H.q, 0) + 1
    orders = {}
    for qq, c in cen.items():
        g = next(x for x in NS if x.q == qq)
        orders[g.order()] = orders.get(g.order(), 0) + c
    # ⛔ THE CONTROL MUST BE A BROKEN LOOP, not a broken formula: three nodes that do NOT
    #   close a triangle still telescope, so the fault has to be a NON-CLOSING product.
    openp = 0
    tried = 0
    for (i, j, k) in FS[:300]:
        kk = (k + 7) % 120
        if kk == i:
            continue
        tried += 1
        if (q(i, j) * q(j, k) * q(kk, i)).q != e.q:     # k != kk => does not close
            openp += 1
    R.note("distinct loop-holonomy elements over 1200 faces", len(cen))
    R.note("loop-holonomy ORDER census", orders)
    R.check("the loop holonomy is the IDENTITY on 1200 of 1200 faces -- order census {1:1200}",
            len(cen) == 1 and next(iter(cen)) == e.q and orders == {1: 1200},
            fault=(openp == 0 and tried > 0),
            detail="H = q_ij.q_jk.q_ki = %s, the identity, on every face. NOT 'uniform' -- "
                   "IDENTITY. ⇒ THE CARRIER'S TRANSPORT HAS ZERO CURVATURE ON EVERY "
                   "PLAQUETTE, so its magnetic flux is EXACTLY ZERO and there is no "
                   "monopole. (Control: a NON-CLOSING product must differ from 1 -- %d of %d "
                   "did, so the gate is detecting closure and not just the algebra.)"
                   % (next(iter(cen)), openp, tried))

    # ---- 2. AND IT IS A PURE GAUGE, SO THE FLATNESS IS NOT A PROPERTY OF THE FACES -------
    # ⚑ THIS IS THE CONTROL THAT MATTERS. If the identity held only on faces it would be a
    #   geometric fact about the 600-cell. It holds on ARBITRARY closed triples, which proves
    #   the connection is EXACT (pure gauge) and the result is structural.
    import random
    random.seed(7)
    arb = 0
    for _ in range(600):
        a, b, c = random.randrange(120), random.randrange(120), random.randrange(120)
        if loop(a, b, c).q == e.q:
            arb += 1
    R.check("the identity holds on 600 ARBITRARY triples too ⇒ the connection is a PURE GAUGE",
            arb == 600,
            fault=(openp == 0 and tried > 0),
            detail="conj(a)b . conj(b)c . conj(c)a = conj(a).a = 1 TELESCOPES, so the product "
                   "around ANY closed loop is 1 -- faces and non-faces alike (%d/600). "
                   "⇒ the flatness is STRUCTURAL, not a geometric accident of the 600-cell, "
                   "and no choice of edge weights derived from conj(a).b can ever carry flux. "
                   "(Control: the non-closing product must still differ from 1.)" % arb)

    # ---- 3. A NODE SCALAR HAS ZERO CIRCULATION, SO THE SAG DEFECT CARRIES NO FLUX --------
    # R40 C7's sag is a class function of distance from the defect. Its actual VALUES are
    # irrelevant here: any node scalar telescopes. Measured with the real shell structure and
    # with a deliberately NON-gradient field as the control.
    dist = [-1] * 120
    dist[0] = 0
    front = [0]
    while front:
        nxt = []
        for i in front:
            for j in nbr[i]:
                if dist[j] < 0:
                    dist[j] = dist[i] + 1
                    nxt.append(j)
        front = nxt
    sag = [F(7, 6) if d == 0 else F(-19, 200) if d == 5 else F(-1, 30) * (d + 1)
           for d in dist]                      # shape only; the claim is value-independent
    bad = 0
    for (i, j, k) in FS:
        if (sag[j] - sag[i]) + (sag[k] - sag[j]) + (sag[i] - sag[k]) != 0:
            bad += 1
    # the fault: a NON-gradient edge field must have nonzero circulation somewhere
    def wnon(a, b):
        return F(1) if a < b else F(0)          # not antisymmetric, not a gradient
    nz = sum(1 for (i, j, k) in FS
             if wnon(i, j) + wnon(j, k) + wnon(k, i) != 0)
    R.check("a NODE SCALAR has ZERO circulation on all 1200 faces ⇒ the sag defect carries "
            "no flux",
            bad == 0,
            fault=(nz == 0),
            detail="(phi_j-phi_i)+(phi_k-phi_j)+(phi_i-phi_k) = 0 identically, on every face, "
                   "for ANY node scalar -- so R40 C7's sag profile produces ZERO flux over "
                   "its 30-plaquette support regardless of its values. THE COUPLING I OWED "
                   "IS IDENTICALLY ZERO, and that is why no field strength followed. "
                   "(Control: a non-gradient edge field has nonzero circulation on %d of "
                   "1200 faces.)" % nz)

    # ---- 4. THE COMMUTATOR IS A DIFFERENT OBJECT, AND IT IS NOT THE IDENTITY ------------
    # ⛔ THE CORRECTION. pf/magnetic.py called this "the plaquette holonomy". It is not.
    ccen = {}
    for (i, j, k) in FS:
        u1, u2 = q(i, j), q(j, k)
        P = u1.conj() * u2.conj() * u1 * u2
        ccen[P.q[0]] = ccen.get(P.q[0], 0) + 1
    one = sum(1 for (i, j, k) in FS[:300]
              if (q(i, j).conj() * q(j, k).conj() * q(i, j) * q(j, k)).q == e.q)
    R.note("commutator w-limb census over 1200 faces", ccen)
    R.check("the COMMUTATOR is NOT the identity (w-limb (0,1), i.e. 72 deg) ⇒ a DIFFERENT "
            "object from the loop holonomy",
            ccen == {(0, 1): 1200} and one == 0,
            fault=(one == 300),
            detail="w-limb (0,1) on all 1200 => Re = phi/2 => 72 deg, and it is the identity "
                   "on 0 of 300 sampled faces. ⇒⇒ pf/magnetic.py CALLED THIS 'the plaquette "
                   "holonomy' AND IT IS NOT: the path-ordered loop product is 1, this is not. "
                   "Both are uniform on the faces, which is exactly why I conflated them. "
                   "(Control: it must NOT read as the identity, or there would be no "
                   "distinction to make.)")

    # ---- 5. what is left, and what is NOT claimed ---------------------------------------
    R.note("⇒ WHAT A MAGNETIC FIELD WOULD REQUIRE",
           "a connection that is NEITHER of the form conj(a).b NOR a gradient -- i.e. "
           "genuinely non-exact. Everything derivable from the carrier's comparison map is "
           "pure gauge and carries zero flux, PROVEN here rather than assumed.")
    R.note("⛔ AND I AM NOT CLAIMING THE COMMUTATOR IS THE MAGNETIC FIELD",
           "it is the curvature of the TANGENT action -- F6's TORSION sector, which "
           "pf/torsion.py verifies as a torsion. Renaming a torsion to a magnetic field is "
           "exactly the move this file exists to stop. What is established is a NEGATIVE: "
           "the abelian/exact sector carries no flux at all.")
    R.note("⚠ THE EARLIER WORDING IS SUPERSEDED, NOT DELETED",
           "pf/magnetic.py's 'the vacuum carries no magnetic field' conclusion STANDS and is "
           "now stronger -- flux is zero, not merely constant. But its phrase 'the plaquette "
           "holonomy' means the COMMUTATOR there and must be read that way. RULE 7: retained "
           "and marked.")
    R.note("⛔ NO MAGNETIC MOMENT, NO FIELD STRENGTH, NO RTL, NO SILICON, NO ORBIT",
           "group elements compared by LIMB TUPLE, never by a reconstructed angle")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
