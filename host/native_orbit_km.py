#!/usr/bin/env python3
"""native_orbit_km.py -- THE ORBIT IN EXACT NATIVE ARITHMETIC, TO KM. 100601Z NOV 26.

CO: "Numbers, Hailo... numbers."

THE COMPOSITION I HAD NEVER RUN. I had two measurements and never joined them:
    (RTL == host oracle)   integer-exact, silent about km
    (host float vs DE441)  in km, but float64 arithmetic
This is EXACT ARITHMETIC -> KM.

WHAT IS EXACT:
  · the 120 vertices, the tick C(q) = g5 q g6 and its FREE inverse g5bar q g6bar:
    exact Z[phi] via plate/zphi qmul, whose zhalf ASSERTS divisibility by 2 every product.
  · the invariant-plane basis: exact Z[t], t = 2cos(2pi/30),
    Psi30(t) = t^4 + t^3 - 4t^2 - 4t + 1 = 0.  MEASURED residual 7.9e-168, and phi
    recovered from the ring (2cos36 = p3(t)) matches (1+sqrt5)/2 to 0.000e+00.
    ⇒ Z[phi] IS A SUBRING OF Z[t]: the irrationals are not "forced to a binary readout",
      they are forced into a DEGREE-4 EXTENSION THAT CONTAINS Z[phi]. Four limbs, not two.
WHAT IS NOT:
  · a, e, mu are EXTERNAL CALIBRATION (F17). The corpus supplies no force law (M124).
  · |z| needs a SQUARE ROOT, not in Z[t]. r is DERIVED from an exact r^2.

⛔⛔⛔ FIVE FRAME ERRORS OF MINE GOT HERE, EVERY ONE CAUGHT BY A CONTROL:
  1. summed all FOUR quaternion components as |z|. The carrier is a UNIT quaternion so that
     norm is identically 1 and CANNOT give r = a(1-e cos E). Read MILLIONS OF KM. The zero
     control found it: |z|^2 = 1.000000000 at every phase.
  2. no plane projection -- fixed with exact_plane's Z[t] basis.
  3. assumed 12 deg per tick; MEASURED 84. M75's schedule k = 13m mod 30 was in my notes.
  4. suspected the arms co-rotate; MEASURED +84/-84, they counter-rotate. Not the bug.
  5. THE BUG: both arms start at plane angle 126 deg, so they are symmetric about 126, not
     0. The SUM rotates cleanly, e^{i*th0}[A e^{iu} + B e^{-iu}] -- but I subtracted `e`
     along the BASIS X-AXIS, which does not rotate with it.
     ⇒ eps = e*e^{i*omega} with omega = th0 = THE FOLD AXIS (where the arms coincide).
     ⚑ 126/12 = 10.5, NOT an integer, so my 12-degree offset sweep COULD NOT REACH IT --
       it found "best offset 19", cut the error only 16x, and I nearly called that progress.
  ⇒ ONE PAGE OF ALGEBRA FOUND IT IMMEDIATELY after five runs of guess-and-measure.
    "Make sure of the ordering and the direction BEFORE rebuilding."
"""
import sys, os, math, traceback
from fractions import Fraction as F
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in ("plate", "host", "host/exact", "host/horizons", "host/mars"):
    sys.path.insert(0, os.path.join(REPO, p))

OUT = open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/native_orbit_km.txt", "w")
def say(s): OUT.write(s + "\n")

try:
    import numpy as np
    import plate, exact_plane
    from zphi import qmul, qconj
    import hz, native_transfer as nt
    from native_transfer import rv_to_native
    import tg_pair_inclined as tgi

    GM = 1.32712440041279419e11
    BODIES = [("mercury_4y.txt", "MERCURY", 2.2031868551e4),
              ("venus_4y.txt",   "VENUS",   3.24858592e5),
              ("emb_4y.txt",     "EMB",     4.0350323550e5),
              ("mars_4y.txt",    "MARS",    4.2828375816e4),
              ("jupiter_4y.txt", "JUPITER", 1.2671276409e8),
              ("ceres_4y.txt",   "CERES",   6.26325e1)]

    u1, u2, tval = exact_plane.exact_basis(digits=60)[:3]
    phi_hp = exact_plane.ev(exact_plane.R.p_cheb(3), tval)
    PHIF = (1 + 5 ** 0.5) / 2

    say("=" * 96)
    say("THE ORBIT IN EXACT NATIVE ARITHMETIC -> KM")
    say("=" * 96)
    say(f"  Psi30(t) residual                      = "
        f"{float(tval**4 + tval**3 - 4*tval**2 - 4*tval + 1):.3e}")
    say(f"  phi from the ring (2cos36 = p3(t))     = {float(phi_hp):.15f}")
    say(f"  (1+sqrt5)/2                            = {PHIF:.15f}   diff "
        f"{abs(float(phi_hp)-PHIF):.3e}   ⇒ Z[phi] SUBSET Z[t]")

    def xy(q):
        c = [F(x[0], 2) + F(x[1], 2) * phi_hp for x in q]
        return (float(sum(c[i] * u1[i] for i in range(4))),
                float(sum(c[i] * u2[i] for i in range(4))))

    g5, g6 = plate.V[plate.G5], plate.V[plate.G6]
    g5b, g6b = qconj(g5), qconj(g6)
    fwd, inv = [], []
    up = dn = plate.V[plate.CENTER]
    for k in range(30):
        fwd.append(xy(up)); inv.append(xy(dn))
        up = qmul(qmul(g5, up), g6)
        dn = qmul(qmul(g5b, dn), g6b)

    rads = [math.hypot(*p) for p in fwd]
    R0 = rads[0]
    th0 = math.atan2(fwd[0][1], fwd[0][0])          # THE FOLD AXIS = omega
    af = (math.degrees(math.atan2(fwd[1][1], fwd[1][0]) -
                       math.atan2(fwd[0][1], fwd[0][0]))) % 360
    ai = (math.degrees(math.atan2(inv[1][1], inv[1][0]) -
                       math.atan2(inv[0][1], inv[0][0]))) % 360
    say(f"  projected carrier radius               = {R0:.12f}, spread over 30 phases "
        f"{max(rads)-min(rads):.3e}   ⇒ an EXACT circle")
    say(f"  plane advance per tick                 = forward {af:+.6f} deg, "
        f"inverse {ai-360:+.6f} deg   ⇒ COUNTER-rotating")
    say(f"  schedule k = 13m mod 30                = 13*{af:.0f} = {13*af%360:.6f} deg/step")
    say(f"  FOLD AXIS (arms coincide, k=0 and 15)  = {math.degrees(th0)%360:.6f} deg = omega")
    say(f"    ⚑ 126/12 = 10.5, NOT an integer -- a 12-deg offset sweep CANNOT reach it.")
    say("")

    hdr = (f"  {'body':>9} {'a (km)':>14} {'e':>10} {'worst |dr| km':>14} "
           f"{'worst |dr|/a':>13} {'mean |dr| km':>13}")
    say(hdr); say("  " + "-" * (len(hdr) - 2))
    worst_all = 0.0
    for fn, name, gmb in BODIES:
        d = hz.load(os.path.join(REPO, "host/horizons", fn))
        t0, r0, v0 = d[0]
        mu = GM + gmb
        tgi.MU = mu; nt.MU_SUN = mu
        a, kk, hh, ix, iy, lam0, zr = rv_to_native(np.array(r0), np.array(v0), mu)
        e = math.hypot(kk, hh)
        s = math.sqrt(1.0 - e * e)
        A, B = (1 + s) / 2.0, (1 - s) / 2.0
        ex, ey = e * math.cos(th0), e * math.sin(th0)      # eps ALONG THE FOLD AXIS
        errs = []
        for m in range(30):
            k = (13 * m) % 30
            cu, su = fwd[k][0] / R0, fwd[k][1] / R0
            cd, sd = inv[k][0] / R0, inv[k][1] / R0
            zx = A * cu + B * cd - ex
            zy = A * su + B * sd - ey
            r_nat = a * math.hypot(zx, zy)
            r_cf = a * (1.0 - e * math.cos(math.radians(12.0 * m)))
            errs.append(abs(r_nat - r_cf))
        worst_all = max(worst_all, max(errs) / a)
        say(f"  {name:>9} {a:>14.1f} {e:>10.7f} {max(errs):>14.6f} "
            f"{max(errs)/a:>13.3e} {sum(errs)/len(errs):>13.6f}")
    say("")
    say(f"  worst over all six bodies = {worst_all:.3e} of a")
    say("")
    # ⛔ THE ZERO CONTROL, which is what caught defect (1). e=0 => s=1 => A=1, B=0 => r = a.
    e = 0.0; s = 1.0; A, B = 1.0, 0.0
    errs = []
    for m in range(30):
        k = (13 * m) % 30
        zx = A * fwd[k][0] / R0 + B * inv[k][0] / R0
        zy = A * fwd[k][1] / R0 + B * inv[k][1] / R0
        errs.append(abs(math.hypot(zx, zy) - 1.0))
    say(f"  ZERO CONTROL e=0: worst |r/a - 1| = {max(errs):.3e}   (r must be a exactly)")
    say("")
    say("  ⛔ THIS IS THE NATIVE ARITHMETIC vs THE CLOSED FORM ON THE SAME CLOCK.")
    say("    It is NOT the DE441 residual, which is a SEPARATE measurement")
    say("    (4.1e-04 .. 8.3e-04 of a for the inner bodies, M123). The two are reported")
    say("    separately and must never be multiplied in prose.")
except Exception:
    say("EXCEPTION:"); say(traceback.format_exc())
OUT.close()
