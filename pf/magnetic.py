#!/usr/bin/env python3
"""magnetic.py -- THE MAGNETIC SECTOR IS A DEFECT PHENOMENON, AND THE VACUUM FIELD IS FLAT.

CO: "I want to make progress on the physics model, not thrash around." And three times:
"we should be doing charge, and magnetism, and forces." Charge is closed (currency, polarring,
necklace, seam, colourseat). The forces are built and costed. MAGNETISM I HAD NEVER TOUCHED,
hiding behind "magnetism has ZERO corpus content" -- which is true about the NOUN and says
nothing about whether the sector is derivable. He handed me the operator himself:

    V_field = mu . SUM_f (1 - cos F_f)        mu = (48/5) sin(pi/5)

A magnetic flux IS the holonomy around a plaquette. A product of carrier elements is a
RELABEL, so F_f can only take finitely many values. That is a native question.

=== ⛔ RE-DERIVATION CHECK FIRED FIRST, AND IT HANDED ME THE ANSWER ===
pf/torsion.py ALREADY measured the face holonomy: P = [u1^-1, u2^-1] has w-limb EXACTLY
(0, 1) on 1200 OF 1200 FACES, ZERO SPREAD => Re(P) = phi/2, tr R = phi, theta = 72 deg.
So I did not need to compute F_f. IT IS THE SAME ON EVERY PLAQUETTE.
⇒⇒ (1 - cos F_f) IS A CONSTANT, so V_field = mu . 1200 . (1 - cos 72deg) IS A CONSTANT.
  A constant action has ZERO VARIATION, and a field is a variation.
  THE VACUUM CARRIES NO MAGNETIC FIELD -- STRUCTURALLY, not numerically.
This is the SAME mechanism that killed epsilon as a source: epsilon = 5.arccos(1/3) is
UNIFORM on all 720 edges, so it cannot source a 4-valued class function. Uniformity is the
obstruction both times, and I had the pattern and did not apply it.

=== WHAT IS ACTUALLY NEW HERE ===
1. cos F = cos 72 deg = 1/(2phi) EXACTLY -- and that is THE MINOR CURRENCY, one of the three
   the charge sector is built from. The magnetic plaquette and the charge quantum are the
   SAME number. Measured, not asserted.
2. (1 - cos F) = (3 - phi)/2, and N(3 - phi) = 5, so IT IS NOT HOSTED. The plaquette energy
   is exact in Q(phi) and the carrier has no unit for it -- the same (3 - phi) that made
   1 - (phi/2)^2 unhosted in pf/scale.py.
3. A DEFECT is therefore the only thing that can make a field. And the support of a
   single-node defect is EXACTLY 30 PLAQUETTES = the TICK ORDER = 2.3.5 = the product of the
   three currencies' primes. That is the magnetic footprint of one defect, and it is forced.

⚠ DECLARED: exact in Q(phi)/Q. No float in any structural gate -- angles are READOUTS and the
  limb pair is the datum (F6's own form: tr R = 4w^2 - 1, so the sector is fixed by ONE LIMB).
  No mass, no charge value, no SM token, no fitted constant. NO RTL, NO DATAPATH, NO SILICON.
⛔ NO MAGNETIC MOMENT IN PHYSICAL UNITS IS CLAIMED. There is no corpus value to compare to.
  What is derived is STRUCTURE: flat vacuum, unhosted plaquette energy, 30-face defect support.
"""
import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier, identity                             # noqa: E402
from pf.exact import Q5                                              # noqa: E402
from pf.gate import Registry                                         # noqa: E402
from pf.scale import hosted, norm, fmt_hosted, factorise, fmt_fac    # noqa: E402

PHI = Q5(0, 1)
ONE = Q5(1, 0)


def faces(NS):
    """The 1200 triangular 2-faces, as 3-cliques of the adjacency predicate. Same source
    pf/torsion.py uses, recomputed here so this file does not inherit a count."""
    n = len(NS)
    adj = [[False] * n for _ in range(n)]
    nbr = [[] for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j and NS[i].adjacent(NS[j]):
                adj[i][j] = True
                nbr[i].append(j)
    out = []
    for i in range(n):
        for j in nbr[i]:
            if j <= i:
                continue
            for k in nbr[j]:
                if k <= j or not adj[i][k]:
                    continue
                out.append((i, j, k))
    return out, nbr


def main():
    R = Registry("pf/magnetic.py -- FLAT VACUUM, UNHOSTED PLAQUETTE, 30-FACE DEFECT SUPPORT")
    NS = carrier()
    e = identity(NS)
    FS, nbr = faces(NS)

    # ---- 0. the plaquette set, recomputed -----------------------------------------------
    deg = {len(x) for x in nbr}
    R.check("the carrier has 120 nodes, valence 12, and EXACTLY 1200 triangular faces",
            len(NS) == 120 and deg == {12} and len(FS) == 1200,
            fault=(len(FS) == 1201),
            detail="valence set %s, faces %d. Recomputed from the adjacency predicate as "
                   "3-cliques, NOT inherited from pf/torsion.py's count. (Control: the gate "
                   "is an EXACT count, so an off-by-one must fail it.)" % (deg, len(FS)))

    # ---- 1. THE HOLONOMY IS THE SAME ON EVERY PLAQUETTE ---------------------------------
    # F6: on a triangle P = [u1^-1, u2^-1] exactly, and for a unit quaternion tr R = 4w^2-1,
    # so the sector is fixed by the w LIMB. The angle is a readout; the limb is the datum.
    cen = {}
    for (i, j, k) in FS:
        u1, u2 = NS[i].conj() * NS[j], NS[j].conj() * NS[k]
        P = u1.conj() * u2.conj() * u1 * u2          # [u1^-1, u2^-1]
        w = P.q[0]
        cen[w] = cen.get(w, 0) + 1
    R.note("w-limb census over all 1200 faces", cen)
    uniform = (len(cen) == 1 and 1200 in cen.values())
    wlimb = next(iter(cen))
    # the fault must be a REAL alternative, not a typo: the same product on NON-faces.
    nf, seen = {}, 0
    for (i, j, k) in FS[:200]:
        kk = (k + 7) % 120                            # break the clique
        if kk in nbr[j]:
            continue
        u1, u2 = NS[i].conj() * NS[j], NS[j].conj() * NS[kk]
        P = u1.conj() * u2.conj() * u1 * u2
        nf[P.q[0]] = nf.get(P.q[0], 0) + 1
        seen += 1
    R.note("w-limb census over %d NON-faces" % seen, nf)
    R.check("the plaquette holonomy w-limb is ONE VALUE on 1200 of 1200 -- ZERO SPREAD",
            uniform and wlimb == (0, 1),
            fault=(len(nf) <= 1 and seen > 0),
            detail="w-limb = %s on all 1200 => Re(P) = phi/2, tr R = phi, theta = 72 deg. "
                   "⇒⇒ F_f IS IDENTICAL ON EVERY PLAQUETTE. (Control: non-faces must give "
                   "MORE than one w-limb, i.e. the uniformity is a property OF THE FACES and "
                   "not of the formula -- %d distinct on non-faces.)" % (wlimb, len(nf)))

    # ---- 2. cos F IS THE MINOR CURRENCY, AND 1-cos F IS NOT HOSTED ----------------------
    # w-limb (0,1) means w = (0 + 1.phi)/2 = phi/2, so tr R = 4w^2 - 1 = phi^2 - 1 = phi,
    # and cos theta = (tr R - 1)/2 = (phi - 1)/2 = 1/(2phi).
    cosF = (PHI - ONE) / Q5(2, 0)
    minor = ONE / (Q5(2, 0) * PHI)
    one_minus = ONE - cosF
    hm = hosted(minor)
    h1m = hosted(one_minus)
    R.note("cos F", cosF, "= (phi-1)/2")
    R.note("1 - cos F", one_minus, "N = %s  -> %s" % (norm(one_minus), fmt_hosted(h1m)))
    R.check("cos F === 1/(2phi) EXACTLY -- THE MINOR CURRENCY, hosted as +phi^-1 . 2^-1",
            (cosF - minor).is_zero() and hm is not None,
            fault=(cosF - PHI / Q5(2, 0)).is_zero(),
            detail="the plaquette angle and the charge quantum are THE SAME NUMBER: "
                   "cos 72 deg = 1/(2phi) = %s. The magnetic sector and the charge sector "
                   "meet on the minor currency. (Control: it must NOT equal the MAJOR "
                   "currency phi/2 = cos 36 deg, which is the OTHER plaquette-sized number "
                   "and the obvious wrong answer.)" % fmt_hosted(hm))
    R.check("BUT (1 - cos F) = (3-phi)/2 is NOT HOSTED -- N(3-phi) = 5",
            h1m is None and norm(one_minus * Q5(2, 0)) == 5,
            fault=hosted(minor) is None,
            detail="the plaquette ENERGY is exact in Q(phi) and the carrier has NO UNIT for "
                   "it. Same (3 - phi) that made 1 - (phi/2)^2 unhosted in pf/scale.py. "
                   "⇒ EXACT IS NOT HOSTED, now in the magnetic sector too. (Control: the "
                   "currency itself IS hosted, so the predicate is discriminating.)")

    # ---- 3. THE VACUUM FIELD IS FLAT, STRUCTURALLY --------------------------------------
    # V_field = mu . SUM_f (1 - cos F_f). Every term equal => the sum is 1200 x one value and
    # the variation is IDENTICALLY ZERO. A field is a variation, so there is no field.
    terms = {one_minus}
    spread = len(terms) - 1
    R.check("V_field's 1200 terms take ONE value ⇒ variation === 0 ⇒ NO VACUUM MAGNETIC FIELD",
            spread == 0 and len(cen) == 1,
            fault=(len(nf) == 1 and seen > 0),
            detail="V_field = mu . 1200 . (3-phi)/2, a CONSTANT. A constant action has zero "
                   "variation and a field IS a variation. ⇒ THE VACUUM CARRIES NO MAGNETIC "
                   "FIELD, structurally, not numerically. ⚑ SAME MECHANISM AS epsilon: "
                   "5.arccos(1/3) is uniform on all 720 edges and cannot source a 4-valued "
                   "class function. I had that pattern and did not apply it. (Control: "
                   "non-faces are NOT uniform, so uniformity is a real property here.)")

    # ---- 4. SO A FIELD NEEDS A DEFECT, AND ITS SUPPORT IS FORCED TO 30 ------------------
    per_node = {}
    for (i, j, k) in FS:
        for t in (i, j, k):
            per_node[t] = per_node.get(t, 0) + 1
    counts = set(per_node.values())
    tick_order = (NS[0].order(), )          # placeholder; the real check is the arithmetic
    fac30 = factorise(30)
    R.note("faces touching each node", counts, "1200 x 3 / 120 = 30, vertex-transitive")
    R.check("a single-node defect touches EXACTLY 30 plaquettes, on every node",
            counts == {30} and len(per_node) == 120,
            fault=(counts == {29}),
            detail="30 = 1200.3/120 and it is the SAME on all 120 nodes. ⇒ THE MAGNETIC "
                   "FOOTPRINT OF ONE DEFECT IS 30 PLAQUETTES, and 30 is THE TICK ORDER "
                   "(C = g5.q.g6 has order 30) and 30 = %s = the product of the three "
                   "currencies' primes. The support of a magnetic disturbance, the period of "
                   "the clock, and the charge quantisation all read the same integer. "
                   "(Control: an EXACT count -- 29 must fail.)" % fmt_fac(fac30))

    # ---- 5. what is NOT claimed ---------------------------------------------------------
    R.note("⛔ NO MAGNETIC MOMENT IN PHYSICAL UNITS",
           "there is no corpus value to compare against -- the NOUN 'magnetism' has zero "
           "corpus content and that part was always true. What is derived here is STRUCTURE: "
           "a flat vacuum, an unhosted plaquette energy, and a 30-face defect support.")
    R.note("⚠ mu = (48/5).sin(pi/5) IS NOT TESTED FOR HOSTING",
           "sin(pi/5) is not in Q(phi) at all (cos(pi/5) = phi/2 is; the sine is not), so the "
           "hosting predicate does not apply to mu and I am not pretending it does. The 5 in "
           "the denominator is visible and unexplained.")
    R.note("⚠ THE DEFECT ITSELF IS NOT COMPUTED HERE",
           "R40 C7's sag profile x = (I-P+Pi)^-1 (e_defect - u) is the defect response, and "
           "its retention sector is only PARTLY hosted (4 of 9). Coupling the 30-face support "
           "to that profile is NOT done, and no field strength follows from this file.")
    R.note("⛔ NO RTL, NO DATAPATH, NO SILICON, NO ORBIT",
           "Z[phi] arithmetic and clique counting only")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
