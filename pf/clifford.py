#!/usr/bin/env python3
"""clifford.py -- F5's SEPARATION, BOTH HALVES: Clifford lives on the Im map, transport on
the full quaternion. 1440/1440 versus 0/1440.

F5: gamma_vw = L(unit Im(w.vbar)), gamma^2 = -I ;   q(v,w) = w.vbar/|w.vbar|  (transport)
    "Re(w.vbar) = phi/2 != 0 so the full quaternion is not pure-imaginary; the Clifford
     relation holds ONLY for the Im-part map gamma. The full q is the transport used for the
     torsion developments (F6)."
    "Separates the Dirac algebra (gamma, spectral triple, tangent rank 3) from parallel
     transport (q). EARLIER CONFLATION IS CORRECTED."

⚑ WHY THIS MATTERED TO ME: pf/torsion.py used the FULL q throughout, and I never checked
  that the Im-part map is where Clifford lives. F5 says the full q IS correct for transport,
  so that choice was right -- but it was right by luck until now, and F5 explicitly flags an
  "earlier conflation" of exactly these two objects.

=== MEASURED, EXACT IN Z[phi], ALL 1440 ORDERED ADJACENT PAIRS ===
    |w.vbar|^2 = 1               ⇒ F5's normalisation q/|q| is a NO-OP on the carrier
    Re(w.vbar) = phi/2 EXACTLY   ⇒ != 0, so the full quaternion is NOT pure imaginary
    |Im|^2 = (3-phi)/4, |Im| = sin 36 deg EXACTLY
⚑ cos(theta/2) = phi/2 = cos 36 and |Im| = sin 36  ⇒ THE EDGE TRANSPORT IS ITSELF A 72 deg
  ROTATION -- the same angle as the triangle torsion sector, and with the same real part
  phi/2 that pf/torsion.py measured for the triangle commutator. Stated as an observation;
  I am NOT claiming one causes the other.

=== THE DISCRIMINATING PAIR, WHICH IS THE WHOLE POINT ===
For a PURE IMAGINARY p, p^2 = -|p|^2 . 1. Checked without normalising, so no irrational
enters:
    Im(q)^2 == -|Im(q)|^2 . 1    holds on 1440 of 1440   ⇒ CLIFFORD HOLDS on the Im map
    FULL q^2 == -|q|^2 . 1       holds on    0 of 1440   ⇒ CLIFFORD FAILS on the transport
One universal pass and one universal fail. That is F5's separation, both directions.

=== ⛔ TWO FAULTS OF MINE, BOTH WORTH KEEPING ===
1. zphi.qmul's OWN DIVISIBILITY ASSERT FIRED: "not divisible by 2: (-3, 1)". It was RIGHT.
   qmul halves on the assumption of 2I closure, and Im(q) IS NOT A LATTICE ELEMENT, so
   halving is invalid there. zphi's header calls that assert "a free correctness check on
   every single multiplication the plate ever does" -- and it caught me using a lattice
   operation off-lattice. This file uses a RAW multiply with no halving and tracks the scale.
2. I PRINTED THREE WRONG DECIMALS FROM A SCALE ERROR. qmul returns a numerator over 2, not
   over 4, and I divided by 4 and 16 in the wrong places -- reporting Re = 0.404508 instead
   of 0.809017 and |Im| = 0.293893 instead of 0.587785. THE LIMBS WERE RIGHT BOTH TIMES; my
   divisions were not. Scales are now tracked explicitly in one place.

⚠ DECLARED: exact in Z[phi] throughout; the only floats are printed readouts of sin 36 and
  the like. ⛔ No mass, no charge, no datapath. No RTL. NO SILICON.
"""
import contextlib
import io
import math
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "plate"))
with contextlib.redirect_stdout(io.StringIO()):
    import zphi                                                      # noqa: E402

from pf.carrier import carrier                                       # noqa: E402
from pf.gate import Registry                                         # noqa: E402

PHI = (1 + 5 ** 0.5) / 2
za, zs, zm, zn = zphi.zadd, zphi.zsub, zphi.zmul, zphi.zneg

__all__ = ["raw_mul", "norm2", "transport_raw"]


def raw_mul(p, q):
    """quaternion product with NO halving -- valid OFF-LATTICE. Scales multiply.

    ⛔ zphi.qmul halves, which assumes 2I closure. Im(q) is not a lattice element and
    qmul's own assert refuses it, correctly.
    """
    a0, a1, a2, a3 = p
    b0, b1, b2, b3 = q
    return (zs(zs(zs(zm(a0, b0), zm(a1, b1)), zm(a2, b2)), zm(a3, b3)),
            za(za(za(zm(a0, b1), zm(a1, b0)), zm(a2, b3)), zn(zm(a3, b2))),
            za(za(za(zm(a0, b2), zn(zm(a1, b3))), zm(a2, b0)), zm(a3, b1)),
            za(za(za(zm(a0, b3), zm(a1, b2)), zn(zm(a2, b1))), zm(a3, b0)))


def norm2(p):
    return za(za(za(zm(p[0], p[0]), zm(p[1], p[1])), zm(p[2], p[2])), zm(p[3], p[3]))


def transport_raw(v, w):
    """w . vbar as a numerator OVER 4 (both inputs are numerators over 2)."""
    return raw_mul(w.q, zphi.qconj(v.q))


def val(lp, s):
    return (lp[0] + lp[1] * PHI) / s


def main():
    R = Registry("PF_CLIFFORD")
    NS = carrier()
    pairs = [(v, w) for v in NS for w in NS if v.adjacent(w)]

    R.check("1440 ORDERED adjacent pairs (720 undirected x 2)", len(pairs) == 1440,
            fault=len(pairs) == 720, fault_must_be=False,
            detail="the Clifford check is per ORDERED pair, so both directions count")

    nrm, re, im2 = Counter(), Counter(), Counter()
    cl = clq = 0
    for v, w in pairs:
        Q = transport_raw(v, w)                 # numerator over 4
        nrm[norm2(Q)] += 1
        re[Q[0]] += 1
        IM = ((0, 0),) + tuple(Q[1:])
        im2[norm2(IM)] += 1
        if raw_mul(IM, IM) == (zn(norm2(IM)), (0, 0), (0, 0), (0, 0)):
            cl += 1
        if raw_mul(Q, Q) == (zn(norm2(Q)), (0, 0), (0, 0), (0, 0)):
            clq += 1

    R.check("|w.vbar|^2 = 1 EXACTLY on every pair ⇒ F5's normalisation q/|q| is a NO-OP "
            "on the carrier",
            dict(nrm) == {(16, 0): 1440},
            fault=(dict(nrm) == {(4, 0): 1440}), fault_must_be=False,
            detail="numerator/16 census %s -> %.9f ; the (4,0) reading would be a SCALE "
                   "ERROR of the kind I made first (the control)"
                   % (dict(nrm), val(list(nrm)[0], 16)))

    R.check("⚑ Re(w.vbar) = phi/2 EXACTLY, so the full quaternion is NOT pure imaginary",
            dict(re) == {(0, 2): 1440}
            and abs(val((0, 2), 4) - PHI / 2) < 1e-15,
            fault=(dict(re) == {(0, 0): 1440}), fault_must_be=False,
            detail="numerator/4 census %s -> %.9f = phi/2 ; and it is NOT zero (the "
                   "control), which is exactly F5's premise" % (dict(re), val((0, 2), 4)))

    i2 = val(list(im2)[0], 16)
    R.check("|Im|^2 = (3-phi)/4 and |Im| = sin 36 deg EXACTLY ⇒ THE EDGE TRANSPORT IS A "
            "72 deg ROTATION",
            dict(im2) == {(12, -4): 1440}
            and abs(math.sqrt(i2) - math.sin(math.radians(36))) < 1e-15,
            fault=abs(math.sqrt(i2) - math.sin(math.radians(72))) < 1e-15,
            fault_must_be=False,
            detail="|Im| = %.9f = sin36 ; cos(th/2) = phi/2 = cos36 so th = 72. It is "
                   "NOT sin72 (the control). ⚑ Same angle as the triangle torsion "
                   "sector, and the same real part phi/2 that torsion.py measured for "
                   "the triangle commutator -- stated as an observation, NOT a causal "
                   "claim." % math.sqrt(i2))

    # ---- the discriminating pair -------------------------------------------
    R.note("Im(q)^2 == -|Im(q)|^2 holds on", "%d of %d" % (cl, len(pairs)))
    R.note("FULL q^2 == -|q|^2 holds on", "%d of %d" % (clq, len(pairs)))
    R.check("⚑⚑ F5's SEPARATION, BOTH DIRECTIONS: Clifford holds on the Im map "
            "1440/1440 and FAILS on the transport 0/1440",
            cl == len(pairs) and clq == 0,
            fault=(clq == len(pairs)), fault_must_be=False,
            detail="ONE UNIVERSAL PASS AND ONE UNIVERSAL FAIL. Checked WITHOUT "
                   "normalising, so no irrational enters. ⇒ pf/torsion.py used the FULL "
                   "q, which F5 says is the correct transport object -- that choice was "
                   "right, and it was right BY LUCK until now.")

    R.note("⛔ FAULT 1, kept", "zphi.qmul's OWN divisibility assert fired -- 'not "
                              "divisible by 2: (-3, 1)' -- and it was RIGHT. qmul halves "
                              "on 2I closure, and Im(q) is NOT a lattice element. Its "
                              "header calls that assert 'a free correctness check on "
                              "every single multiplication'; it caught me using a lattice "
                              "op off-lattice. This file uses a RAW multiply.")
    R.note("⛔ FAULT 2, kept", "I printed THREE WRONG DECIMALS from a scale error -- "
                              "Re = 0.404508 for 0.809017, |Im| = 0.293893 for 0.587785. "
                              "qmul returns a numerator over 2, not 4. THE LIMBS WERE "
                              "RIGHT BOTH TIMES; my divisions were not.")
    return R.report()


if __name__ == "__main__":
    sys.exit(main())
