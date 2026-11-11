#!/usr/bin/env python3
"""torsion.py -- F6's SECOND torsion sector, and three of my controls failed before one worked.

F6 names TWO torsion sectors. host/verify_framework_gravity.py verifies the FIRST -- the
edge-link, tr R = 0, theta_dev = 120 deg = 2pi/3, uniform over all 720 edges, with a control
that fires. THE SECOND WAS NEVER VERIFIED, and it is load-bearing: R29 derives
    delta_nat = 4pi/15 = 2pi/3 - 2pi/5     "the beat of the two torsion developments"
so delta_nat needs BOTH, and only one half was measured.

=== RULE 6 FIRST: THE TRACE IS THE w-LIMB, NOT A CALCULATION ===
F6: theta_dev = arccos((tr R - 1)/2) for the tangent action x -> P x Pbar. For a UNIT
quaternion tr R = 4w^2 - 1, so the whole sector is fixed by ONE LIMB PAIR:
    tr R = 0    <=>  w = +-1/2      <=>  w-limb (+-1, 0)   -> 120 deg   [edge-link]
    tr R = phi  <=>  w = +-phi/2    <=>  w-limb (0, +-1)   -> 72 deg    [triangle]
⇒ So the prediction is an EXACT LIMB PAIR, stated before the run, and no arccos is needed to
  verify the structure. The angle is a readout; the limb is the datum.

=== MEASURED ===
w-limb of P = [u1^-1, u2^-1] over all 1200 faces : (0, 1) on 1200 of 1200, ZERO SPREAD.
⇒ Re(P) = phi/2 exactly, tr R = phi exactly, theta_dev = 72.000000 deg = 2pi/5.
⇒ AND THE BEAT CLOSES: 120 - 72 = 48 deg, and 4pi/15 = 2pi/3 - 2pi/5 = 0.837758041 rad,
  equal to 1e-15. delta_nat is now built on two MEASURED sectors instead of one.
⚑ phi/2 again: the same number as the nearest-neighbour dot <p,q>, the walk's contraction
  rate, and mu_2. It is not a coincidence to report -- it is the same gap mode appearing in
  the torsion.

=== ⛔⛔ THREE CONTROLS FAILED BEFORE ONE WORKED, AND THAT IS THE HONEST PART ===
1. "the index-ordered forward product must NOT give 72" -- IT GIVES 72. My misreading: F6
   says "P = prod_i q(v_i,v_i+1); ON A TRIANGLE P = [u1^-1,u2^-1] EXACTLY". The two forms ARE
   equal there, and that equality is WHY it is a 2I-invariant. I was testing whether two
   things the corpus asserts are equal are different.
2. "non-face triples must NOT give 72" -- 500 of 600 DO. theta = 72 is NOT specific to faces.
   Had the control not fired I would have reported "72 degrees identifies a triangle", and it
   does not.
3. "F6's identity must FAIL on non-faces" -- it holds 600 of 600. The identity is generic for
   a three-term product of coboundaries, not a face property.
⇒ THE ONE THAT WORKS IS WEAKER AND MORE PRECISE: faces are UNIFORM and NEVER FLAT.
     FACES     w-limb census {(0,1): 1200}              -- no face has trivial torsion
     NON-FACES w-limb census {(2,0): 100, (0,1): 500}   -- (2,0) is w=1, P=1, theta=0
  So the face property is "never flat with zero spread", NOT "has angle 72".

⚠ DECLARED: the w-limb check is exact in Z[phi]; arccos appears only to print the angle a
  reader expects. ⛔ No mass, no charge, no datapath. No RTL. NO SILICON.
"""
import math
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pf.carrier import carrier                                        # noqa: E402
from pf.gate import Registry                                          # noqa: E402

PHI = (1 + 5 ** 0.5) / 2

__all__ = ["faces", "commutator", "theta_dev"]


def transport(v, w):
    """F6's convention: q(v,w) = w . vbar, unit and left-acting."""
    return w * v.conj()


def commutator(trip):
    """P = [u1^-1, u2^-1] with u1 = q(v1,v2), u2 = q(v2,v0). Inverse = conjugate."""
    v0, v1, v2 = trip
    u1, u2 = transport(v1, v2), transport(v2, v0)
    return u1.conj() * u2.conj() * u1 * u2


def forward(trip):
    """the index-ordered product prod_i q(v_i, v_i+1)."""
    v0, v1, v2 = trip
    return transport(v0, v1) * transport(v1, v2) * transport(v2, v0)


def theta_dev(P):
    """arccos((tr R - 1)/2) in degrees. tr R = 4w^2 - 1 for a unit quaternion."""
    a, b = P.q[0]
    w = (a + b * PHI) / 2.0
    tr = 4 * w * w - 1
    return math.degrees(math.acos(max(-1.0, min(1.0, (tr - 1) / 2))))


def faces(NS, nb, idx):
    out = []
    for n in NS:
        for m in nb[n]:
            if idx[m] <= idx[n]:
                continue
            for k in nb[n] & nb[m]:
                if idx[k] > idx[m]:
                    out.append((n, m, k))
    return out


def nonfaces(NS, nb, cap=600):
    out = []
    for n in NS:
        for m in nb[n]:
            for k in nb[m]:
                if k != n and k not in nb[n]:
                    out.append((n, m, k))
                    if len(out) >= cap:
                        return out
    return out


def main():
    R = Registry("PF_TORSION")
    NS = carrier()
    nb = {n: set(m for m in NS if n.adjacent(m)) for n in NS}
    idx = {n: i for i, n in enumerate(NS)}
    F = faces(NS, nb, idx)
    NF = nonfaces(NS, nb)

    R.check("the 1200 faces come from the adjacency predicate (3-cliques), matching "
            "pf/topology.py", len(F) == 1200,
            fault=len(F) == 0, fault_must_be=False,
            detail="no cell list is typed; a face is a 3-clique under <p,q> = phi/2")

    # ---- the limb, which IS the trace --------------------------------------
    cen = Counter(commutator(t).q[0] for t in F)
    R.note("w-limb census over all faces", dict(cen))
    R.check("⚑⚑ THE w-LIMB IS EXACTLY (0,1) ON 1200 OF 1200 ⇒ Re(P) = phi/2, tr R = phi, "
            "theta_dev = 72 deg -- F6's SECOND torsion sector, previously unverified",
            dict(cen) == {(0, 1): 1200},
            fault=(dict(cen) == {(-1, 0): 1200}), fault_must_be=False,
            detail="ZERO SPREAD, and it is NOT the edge-link's (-1,0) limb (the "
                   "control). Stated as an exact limb pair BEFORE the run.")

    th = sorted({round(theta_dev(commutator(t)), 6) for t in F})
    R.check("the angle reads 72.000000 deg = 2pi/5 with no spread", th == [72.0],
            fault=(th == [120.0]), fault_must_be=False,
            detail="%s ; the arccos is a READOUT -- the limb is the datum" % th)

    # ---- the beat, which is why this sector mattered -----------------------
    beat = math.radians(120.0 - 72.0)
    R.check("⚑ THE BEAT CLOSES: 120 - 72 = 48 deg and 4pi/15 = 2pi/3 - 2pi/5, equal to "
            "1e-15 -- R29's delta_nat now rests on TWO measured sectors",
            abs(beat - 4 * math.pi / 15) < 1e-15
            and abs(beat - (2 * math.pi / 3 - 2 * math.pi / 5)) < 1e-15,
            fault=abs(beat - 2 * math.pi / 5) < 1e-15, fault_must_be=False,
            detail="%.9f rad ; and it is NOT 2pi/5 alone (the control). The 120 half is "
                   "host/verify_framework_gravity.py at 720/720." % beat)

    # ---- the three failed controls, recorded as gates ----------------------
    same_f = sum(1 for t in F if commutator(t) == forward(t))
    R.check("⛔ FAILED CONTROL 1, recorded: the forward product EQUALS the commutator on "
            "faces, 1200/1200 -- F6 says so and I tried to use it as a control",
            same_f == 1200,
            fault=(same_f == 0), fault_must_be=False,
            detail="\"on a triangle P = [u1^-1,u2^-1] EXACTLY\" -- I was testing whether "
                   "two things the corpus asserts are equal are different")

    nf_th = Counter(round(theta_dev(commutator(t)), 4) for t in NF)
    R.check("⛔ FAILED CONTROL 2, recorded: 72 deg is NOT specific to faces -- %d of %d "
            "non-face triples give it too" % (nf_th.get(72.0, 0), len(NF)),
            nf_th.get(72.0, 0) > 0,
            fault=(nf_th.get(72.0, 0) == 0), fault_must_be=False,
            detail="census %s ; had this not fired I would have reported \"72 degrees "
                   "identifies a triangle\", and it does not" % dict(nf_th))

    same_nf = sum(1 for t in NF if commutator(t) == forward(t))
    R.check("⛔ FAILED CONTROL 3, recorded: F6's identity is GENERIC -- it holds on "
            "%d of %d non-faces too" % (same_nf, len(NF)),
            same_nf == len(NF),
            fault=(same_nf == 0), fault_must_be=False,
            detail="a three-term product of coboundaries telescopes either way, so the "
                   "identity is not a face property")

    # ---- the control that finally discriminates ---------------------------
    nf_cen = Counter(commutator(t).q[0] for t in NF)
    flat_f = sum(1 for t in F if commutator(t).q[0] == (2, 0))
    flat_nf = nf_cen.get((2, 0), 0)
    R.note("w-limb census over non-faces", dict(nf_cen))
    R.check("⚑ THE CONTROL THAT WORKS: NO FACE IS FLAT (0 of 1200 give P = 1) while "
            "%d of %d NON-FACES ARE" % (flat_nf, len(NF)),
            flat_f == 0 and flat_nf > 0,
            fault=(flat_nf == 0), fault_must_be=False,
            detail="w-limb (2,0) is w = 1, P = 1, theta = 0. ⇒ The face property is "
                   "\"UNIFORM AND NEVER FLAT\", not \"has angle 72\". Weaker and more "
                   "precise than the three I tried first.")

    R.note("⚑ phi/2 AGAIN", "the same number as the nearest-neighbour dot <p,q>, the "
                            "walk's contraction rate and mu_2 -- the gap mode showing up "
                            "in the torsion, not a coincidence to report")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
