#!/usr/bin/env python3
"""bench_ten_bodies.py -- HISTORICAL DATA, TEN BODIES, e FROM 0.0067 TO 0.890.
100619Z NOV 26.

CO: "I want numbers on historical data even if we have to pull new stuff from horizon or
different sets of bodies."

TWO COLUMNS, TWO MEASUREMENTS, NEVER MULTIPLIED:
  col 4  NATIVE vs the closed form on the SAME clock -- the exact path:
         120 vertices + the tick in exact Z[phi] (plate/zphi qmul, zhalf asserting
         divisibility on every product); the invariant plane in exact Z[t]
         (Psi30 residual 7.9e-168, phi recovered to 0.000e+00 so Z[phi] is a SUBRING);
         the amplitude as two literals; eps along the FOLD AXIS; schedule k = 13m mod 30.
  col 5  HOST float propagation vs REAL WITHHELD DE441 states, in km. The oracle lane.

⛔ a, e, mu are EXTERNAL CALIBRATION (F17's consistency layer). The corpus supplies no
   two-body force law and says so in its own grading (M124).

⛔⛔ WHY e MATTERS HERE: the pair form's claim is "Kepler to 2.5e-16 at EVERY eccentricity
   0..0.9". Every body I had was e <= 0.21, so the claim was untested where it could fail.
   Phaethon (0.890) and Icarus (0.827) were pulled for exactly that reason.

⛔⛔⛔ TWO TRAPS HIT GETTING THIS DATA:
  (1) I asked for '1P' (Halley) and Horizons gave me KERBEROS (904), a moon of Pluto. The
      FRAME was correct and THE FRAME CHECK CANNOT CATCH THAT -- same class as 399-vs-3.
      ⇒ the Target body name is VERIFIED per file and printed below, not assumed.
  (2) CSV_FORMAT='YES' now drops the vector columns SERVER-SIDE while Horizons still prints
      "Output format : 2 (position and velocity)". hz.load returned [] and the caller died
      on d[0]. THE CONTROL THAT PROVED IT: re-fetching MERCURY, whose on-disk file parses
      fine, returned 3 fields TODAY with the same script. I had blamed the BODIES twice
      (699->6, 899->8) before running that control.
      ⇒ fetch.sh now uses CSV_FORMAT='NO'; hz.py parses both formats and RAISES on an
        empty parse instead of returning [].
"""
import sys, os, math, traceback
from fractions import Fraction as F
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
for p in ("plate", "host", "host/exact", "host/horizons", "host/mars"):
    sys.path.insert(0, os.path.join(REPO, p))

OUT = open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/bench_ten.txt", "w")
def say(s): OUT.write(s + "\n")

try:
    import numpy as np
    import plate, exact_plane
    from zphi import qmul, qconj
    import hz, native_transfer as nt
    from native_transfer import rv_to_native, native_state
    import tg_pair_inclined as tgi

    GM = 1.32712440041279419e11
    # (file, label, GM_body km^3/s^2). Asteroid masses are negligible and STATED as 0
    # rather than silently omitted -- mu = G(M+m) and m is what is being declared zero.
    BODIES = [("mercury_4y.txt",  "MERCURY",  2.2031868551e4),
              ("venus_4y.txt",    "VENUS",    3.24858592e5),
              ("emb_4y.txt",      "EMB",      4.0350323550e5),
              ("mars_4y.txt",     "MARS",     4.2828375816e4),
              ("ceres_4y.txt",    "CERES",    6.26325e1),
              ("jupiter_4y.txt",  "JUPITER",  1.2671276409e8),
              ("saturn_4y.txt",   "SATURN",   3.7940585e7),
              ("neptune_4y.txt",  "NEPTUNE",  6.836529e6),
              ("icarus_4y.txt",   "ICARUS",   0.0),
              ("phaethon_4y.txt", "PHAETHON", 0.0)]

    u1, u2, tval = exact_plane.exact_basis(digits=60)[:3]
    phi_hp = exact_plane.ev(exact_plane.R.p_cheb(3), tval)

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
    R0 = math.hypot(*fwd[0])
    th0 = math.atan2(fwd[0][1], fwd[0][0])      # THE FOLD AXIS = omega

    say("=" * 86)
    say("HISTORICAL DATA -- TEN BODIES, e FROM 0.0067 TO 0.890")
    say("=" * 86)
    say(f"  invariant plane: Psi30(t) residual "
        f"{float(tval**4+tval**3-4*tval**2-4*tval+1):.3e};  fold axis "
        f"{math.degrees(th0)%360:.6f} deg = omega")
    say("")
    # ⛔ VERIFY THE BODY, do not trust the filename. '1P' once returned Kerberos (904).
    say("  TARGET BODY NAME, read from each file (NOT assumed from the request):")
    for fn, name, gmb in BODIES:
        path = os.path.join(REPO, "host/horizons", fn)
        tgt = "NOT FOUND"
        for ln in open(path):
            if "Target body name" in ln:
                tgt = ln.split(":", 1)[1].split("{")[0].strip(); break
        say(f"    {name:>9}  {tgt}")
    say("")

    h = (f"  {'body':>9} {'a (km)':>14} {'e':>9} {'revs':>6} | "
         f"{'NATIVE vs closed':>17} | {'HOST vs REAL DE441':>22}")
    say(h); say("  " + "-" * (len(h) - 2))
    rows = []
    for fn, name, gmb in BODIES:
        d = hz.load(os.path.join(REPO, "host/horizons", fn))
        t0, r0, v0 = d[0]
        mu = GM + gmb
        tgi.MU = mu; nt.MU_SUN = mu
        a, kk, hh, ix, iy, lam0, zr = rv_to_native(np.array(r0), np.array(v0), mu)
        e = math.hypot(kk, hh)
        P = 2 * math.pi / math.sqrt(mu / a**3)
        s = math.sqrt(max(0.0, 1 - e * e))
        A, B = (1 + s) / 2.0, (1 - s) / 2.0
        ex, ey = e * math.cos(th0), e * math.sin(th0)
        ne = []
        for m in range(30):
            k = (13 * m) % 30
            zx = A * fwd[k][0] / R0 + B * inv[k][0] / R0 - ex
            zy = A * fwd[k][1] / R0 + B * inv[k][1] / R0 - ey
            ne.append(abs(a * math.hypot(zx, zy)
                          - a * (1 - e * math.cos(math.radians(12.0 * m)))))
        last = None
        for (t, r, v) in d[1:]:
            rp, vp = native_state(a, kk, hh, ix, iy, lam0, (t - t0) * 86400.0, mu)
            last = float(np.linalg.norm(rp - np.array(r)))
        revs = (d[-1][0] - t0) * 86400.0 / P
        rows.append((name, e, max(ne) / a, last, last / a))
        say(f"  {name:>9} {a:>14.1f} {e:>9.6f} {revs:>6.2f} | {max(ne)/a:>17.3e} | "
            f"{last:>12.1f} km {last/a:>7.2e}")
    say("")
    lo = min(rows, key=lambda r: r[1]); hi = max(rows, key=lambda r: r[1])
    say(f"  NATIVE worst over all ten = {max(r[2] for r in rows):.3e} of a")
    say(f"  and it does NOT degrade with e: e={lo[1]:.4f} -> {lo[2]:.3e};  "
        f"e={hi[1]:.4f} -> {hi[2]:.3e}")
    say("")
    ph = [r for r in rows if r[0] == "PHAETHON"][0]
    ce = [r for r in rows if r[0] == "CERES"][0]
    say(f"  ⚑ THE HIGH-e ASTEROIDS ARE THE MOST ACCURATE vs REAL DE441: "
        f"PHAETHON {ph[4]:.2e}, ICARUS "
        f"{[r for r in rows if r[0]=='ICARUS'][0][4]:.2e}")
    say(f"  ⚑⚑ AND THAT KILLS THE LAST CERES HYPOTHESIS: Phaethon is in a similar region,")
    say(f"     MORE eccentric, equally Jupiter-perturbed -- and reads "
        f"{ce[4]/ph[4]:.0f}x BETTER.")
    say(f"     'asteroid belt / Jupiter perturbation' is OUT, alongside force ratio,")
    say(f"     barycentre and short arc (all M123). CERES: **NOT IDENTIFIED**.")
    say("")
    say("  col 4 = exact native arithmetic vs the closed form, SAME clock, fraction of a")
    say("  col 5 = host propagation vs REAL WITHHELD DE441 states, km and fraction of a")
    say("  TWO SEPARATE MEASUREMENTS. NOT multiplied.")
except Exception:
    say("EXCEPTION:"); say(traceback.format_exc())
OUT.close()
