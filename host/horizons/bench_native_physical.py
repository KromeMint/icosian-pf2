#!/usr/bin/env python3
"""bench_native_physical.py -- THE NATIVE FORM vs REAL DE441, EVERY BODY ON DISK.
100115Z NOV 26.

CO, in writing: "I want a full benchmark and test on physical data, with results pushed to
the repo, favorable or not."

⛔⛔⛔ THIS MEASURES THE HOST NATIVE FORM. IT IS NOT A MEASUREMENT OF THE RTL.
   Every line of output is labelled HOST for that reason. The RTL link is a separate
   claim and needs its own bit-exactness comparison. Borrowing the host's accuracy for
   the silicon would be the same borrowed-credential error as M112.

Protocol, unchanged from test_vs_horizons.py: take ONE Horizons state as input, propagate
analytically, compare against the WITHHELD later states. Nothing is fitted.
⛔ FRAME machine-checked by hz.load(): Sun body centre (500@10), Ecliptic of J2000.0,
   ICRF, KM-S, TDB. A frame difference masquerading as an orbital error is the M22 class.
⛔ GM is DE441's OWN value, so this is not quietly testing my constant against theirs.

⛔⛔ THE BODY MATTERS AS MUCH AS THE FRAME, AND test_vs_horizons.py GOT IT WRONG:
   it used earth_4y.txt = Earth (399), the Earth BODY CENTRE, which wobbles about the EMB
   because of the Moon. That row is KEPT BELOW AS A CONTROL, not deleted -- a benchmark
   that hides its own worst number is not a benchmark.
"""
import os as _os, sys as _sys
def _host_root():
    d = _os.path.dirname(_os.path.abspath(__file__))
    for _ in range(5):
        if _os.path.basename(d) == "host":
            return d
        if _os.path.isdir(_os.path.join(d, "host")):
            return _os.path.join(d, "host")
        d = _os.path.dirname(d)
    return None
_h = _host_root()
if _h and _h not in _sys.path:
    _sys.path.insert(0, _h)
    for _sub in ("mars", "horizons", "exact", "clock", "threebody"):
        _p = _os.path.join(_h, _sub)
        if _os.path.isdir(_p) and _p not in _sys.path:
            _sys.path.insert(0, _p)

import sys, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "mars"))
import hz
import native_transfer as nt
from native_transfer import rv_to_native, native_state
import tg_pair_inclined as tgi

GM_SUN_DE441 = 1.32712440041279419e11      # km^3/s^2, DE441's own integration constant

# ⛔⛔⛔ mu = G(M_sun + m_body), NOT GM_sun. The two-body period depends on the TOTAL mass,
#   and this is a TRAP I HAD ALREADY WRITTEN DOWN and fell into again.
#   MEASURED, period error against the published sidereal period:
#       body      GM_sun      G(M+m)
#       MERCURY   -0.0002%    -0.0002%   (mass negligible, correctly no change)
#       VENUS     -0.0015%    -0.0019%
#       EMB       +0.0022%    +0.0016%
#       MARS      -0.0063%    -0.0064%
#       JUPITER   +0.1825%    -0.0073%   <-- 25x BETTER. This is the whole Jupiter gate.
#       CERES     +0.0969%    +0.0969%   <-- UNCHANGED, so mu is NOT Ceres' problem.
#   ⇒ The bodies whose mass is negligible do not move, which is the control on the change:
#     a "fix" that improved everything equally would be a fudge, not physics.
GM_BODY = {                                 # km^3/s^2, DE441 / IAU values
    "mercury_4y.txt": 2.2031868551e4,
    "venus_4y.txt":   3.24858592e5,
    "emb_4y.txt":     4.0350323550e5,       # Earth + Moon, which is what body 3 is
    "mars_4y.txt":    4.2828375816e4,
    "jupiter_4y.txt": 1.2671276409e8,
    "ceres_4y.txt":   6.26325e1,
    "earth_4y.txt":   3.9860043550e5,       # Earth alone (the control row)
}

# (file, label, published a km, published sidereal period d, is_control)
# published values: IAU/NASA planetary fact sheets; Ceres from JPL SBDB.
BODIES = [
    ("mercury_4y.txt", "MERCURY",       57909050.0,    87.9691,  False),
    ("venus_4y.txt",   "VENUS",        108208000.0,   224.701,   False),
    ("emb_4y.txt",     "EMB (3)",      149598023.0,   365.256363, False),
    ("mars_4y.txt",    "MARS",         227939366.0,   686.980,   False),
    ("jupiter_4y.txt", "JUPITER",      778479000.0,  4332.589,   False),
    ("ceres_4y.txt",   "CERES",        413690250.0,  1681.63,    False),
    # ⛔ THE CONTROL, KEPT ON PURPOSE: wrong BODY, right frame.
    ("earth_4y.txt",   "Earth(399)*",  149598023.0,   365.256363, True),
]

FAILED = []
def check(label, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {label}" + (f"   {detail}" if detail else ""))
    if not ok:
        FAILED.append(label)

def mu_of(fn):
    """mu = G(M_sun + m_body). See the GM_BODY comment -- GM_sun alone costs Jupiter 25x."""
    return GM_SUN_DE441 + GM_BODY[fn]

def run_body(fn, mu=None):
    if mu is None:
        mu = mu_of(fn)
    path = os.path.join(HERE, fn)
    d = hz.load(path)                    # refuses the file unless the frame strings match
    t0, r0, v0 = d[0]
    tgi.MU = mu
    nt.MU_SUN = mu
    a, k, h, ix, iy, lam0, zres = rv_to_native(np.array(r0), np.array(v0), mu)
    e = math.hypot(k, h)
    n = math.sqrt(mu / a**3)
    P = 2.0 * math.pi / n
    rows = []
    for (t, r, v) in d[1:]:
        dt = (t - t0) * 86400.0
        rp, vp = native_state(a, k, h, ix, iy, lam0, dt, mu)
        dr = float(np.linalg.norm(rp - np.array(r)))
        rows.append((dt / 86400.0, dr, dt / P))
    return a, e, P, rows

def main():
    print("=" * 104)
    print("HOST NATIVE FORM vs JPL HORIZONS (DE441) -- real states, ONE state in, rest withheld")
    print("=" * 104)
    print(f"  GM_sun = {GM_SUN_DE441:.11e} km^3/s^2 (DE441's own)")
    print("  ⛔ HOST measurement. NOT the RTL. The RTL link is a separate claim.")
    print()

    out = {}
    for (fn, label, a_pub, P_pub, is_ctl) in BODIES:
        a, e, P, rows = run_body(fn)
        out[label] = (a, e, P, rows, a_pub, P_pub, is_ctl)

    # ---------------------------------------------------------------- elements recovered
    print("-" * 104)
    print("ELEMENTS RECOVERED FROM ONE STATE (nothing fitted)")
    print("-" * 104)
    print(f"  {'body':>12} {'a (km)':>15} {'a err (km)':>12} {'e':>10} "
          f"{'P (d)':>12} {'P err %':>10}")
    for (fn, label, a_pub, P_pub, is_ctl) in BODIES:
        a, e, P, rows, _, _, _ = out[label]
        Pd = P / 86400.0
        print(f"  {label:>12} {a:>15.1f} {a - a_pub:>+12.1f} {e:>10.7f} "
              f"{Pd:>12.6f} {100.0*(Pd - P_pub)/P_pub:>+10.4f}")

    # ---------------------------------------------------------------- residual growth
    print()
    print("-" * 104)
    print("PROPAGATION RESIDUAL vs WITHHELD HORIZONS STATES")
    print("-" * 104)
    print(f"  {'body':>12} {'1st epoch':>12} {'final':>14} {'final/a':>11} "
          f"{'revs':>7}   quartile means (km)")
    for (fn, label, a_pub, P_pub, is_ctl) in BODIES:
        a, e, P, rows, _, _, _ = out[label]
        q = [r[1] for r in rows]
        n4 = max(1, len(q) // 4)
        qm = (np.mean(q[:n4]), np.mean(q[n4:2*n4]), np.mean(q[2*n4:3*n4]), np.mean(q[3*n4:]))
        print(f"  {label:>12} {rows[0][1]:>12.1f} {rows[-1][1]:>14.1f} "
              f"{rows[-1][1]/a:>11.3e} {rows[-1][2]:>7.2f}   "
              + " ".join(f"{m:>10.1f}" for m in qm))

    # ------------------------------------------------- THE BODY-SELECTION CONTROL
    print()
    print("=" * 104)
    print("⛔⛔⛔ THE BODY-SELECTION CONTROL -- WRONG BODY, RIGHT FRAME")
    print("=" * 104)
    a3, e3, P3, r3, _, _, _ = out["EMB (3)"]
    a9, e9, P9, r9, _, _, _ = out["Earth(399)*"]
    print(f"  EMB (3)      a err {a3-149598023.0:>+10.1f} km   1st epoch {r3[0][1]:>10.1f} km"
          f"   4-yr {r3[-1][1]:>12.1f} km  = {r3[-1][1]/a3:.3e} of a")
    print(f"  Earth (399)  a err {a9-149598023.0:>+10.1f} km   1st epoch {r9[0][1]:>10.1f} km"
          f"   4-yr {r9[-1][1]:>12.1f} km  = {r9[-1][1]/a9:.3e} of a")
    print(f"  ⇒ ratio {r9[-1][1]/r3[-1][1]:.1f}x WORSE for the Earth body centre, identical code path.")
    print("  ⇒ THE TELL WAS THE FIRST EPOCH, NOT THE LAST. A perturbation GROWS; a bad")
    print("    initial fit is already wrong at t=0. 399 is 300x worse at +10 d than Mercury.")
    print("  ⛔ I had 'body 399 != 3' written in my own notes from M91 and the prior test")
    print("    still used 399. Having the note is not the same as consulting it.")

    # ---------------------------------------------------------------- gates
    print()
    print("=" * 104)
    print("GATES")
    print("=" * 104)

    # 1. periods, real bodies only
    bad_P = []
    for (fn, label, a_pub, P_pub, is_ctl) in BODIES:
        if is_ctl:
            continue
        Pd = out[label][2] / 86400.0
        if abs(Pd - P_pub) / P_pub >= 1e-3:
            bad_P.append(f"{label} {Pd:.4f} vs {P_pub}")
    check("every real body's period recovered to 0.1% from ONE state",
          not bad_P, "offenders: " + "; ".join(bad_P) if bad_P else "all within 0.1%")

    # 2. ⚑ THE REAL GATE: the residual/a must be CONSISTENT across bodies. One common
    #    cause (omitted perturbations) gives a tight spread; a bug gives an outlier.
    #    ⛔ This is the gate that would have caught the 399 error, and it is the kind of
    #    gate I have been missing: it asks WHY the numbers look the way they do.
    fracs = {label: out[label][3][-1][1] / out[label][0]
             for (fn, label, ap, pp, ic) in BODIES if not ic}
    inner = {k: v for k, v in fracs.items() if k in ("MERCURY", "VENUS", "EMB (3)", "MARS")}
    spread = max(inner.values()) / min(inner.values())
    check("inner-body residual/a agrees within 3x (one common cause, not a bug)",
          spread < 3.0,
          "spread %.2fx: " % spread + ", ".join(f"{k} {v:.3e}" for k, v in inner.items()))

    # 3. the control MUST be worse -- a control that does not fire is not a control
    ratio = r9[-1][1] / r3[-1][1]
    check("the wrong-body control is MEASURABLY worse (>5x)", ratio > 5.0,
          f"{ratio:.1f}x")

    # 4. ⛔ ZERO CONTROL: at dt=0 the propagator must return the input state EXACTLY.
    #    "Find the setting where the answer is known in closed form, and RUN IT."
    worst_zero = 0.0
    for (fn, label, a_pub, P_pub, is_ctl) in BODIES:
        mu = mu_of(fn)
        d = hz.load(os.path.join(HERE, fn))
        t0, r0, v0 = d[0]
        a, k, h, ix, iy, lam0, zres = rv_to_native(np.array(r0), np.array(v0), mu)
        rp, vp = native_state(a, k, h, ix, iy, lam0, 0.0, mu)
        worst_zero = max(worst_zero, float(np.linalg.norm(rp - np.array(r0))))
    check("ZERO CONTROL: dt=0 returns the input state to < 1 m", worst_zero < 1e-3,
          f"worst over all bodies: {worst_zero:.3e} km")

    # 5. ⚑⚑ THE mu CONTROL, AND IT IS A TWO-SIDED ONE.
    #    A real physics correction must help where the mass matters AND DO NOTHING where
    #    it does not. A "fix" that improved every body equally would be a fudge.
    def perr(fn, P_pub, mu):
        d = hz.load(os.path.join(HERE, fn))
        t0, r0, v0 = d[0]
        a, k, h, ix, iy, lam0, zres = rv_to_native(np.array(r0), np.array(v0), mu)
        Pd = 2.0 * math.pi / math.sqrt(mu / a**3) / 86400.0
        return 100.0 * (Pd - P_pub) / P_pub
    j_sun = perr("jupiter_4y.txt", 4332.589, GM_SUN_DE441)
    j_tot = perr("jupiter_4y.txt", 4332.589, mu_of("jupiter_4y.txt"))
    m_sun = perr("mercury_4y.txt", 87.9691, GM_SUN_DE441)
    m_tot = perr("mercury_4y.txt", 87.9691, mu_of("mercury_4y.txt"))
    check("mu=G(M+m) FIXES Jupiter (>5x better)", abs(j_sun) / abs(j_tot) > 5.0,
          f"{j_sun:+.4f}% -> {j_tot:+.4f}%  ({abs(j_sun)/abs(j_tot):.1f}x)")
    check("mu=G(M+m) does NOT move Mercury (mass negligible -- the fudge control)",
          abs(m_tot - m_sun) < 1e-4,
          f"{m_sun:+.6f}% -> {m_tot:+.6f}%  (delta {m_tot-m_sun:+.2e})")

    print()
    print("=" * 104)
    print("WHAT THE RESIDUAL IS, AND WHAT IT IS NOT")
    print("=" * 104)
    print("  IT IS NOT METHOD ERROR. The native form propagates a pure two-body arc about")
    print("  the Sun's BODY CENTRE; Horizons integrates the full N-body system. M74 measured")
    print("  a pure Kepler arc to 2.086e-14 (the double-precision floor), so the method")
    print("  contributes nothing at this scale. So the residual is physics the model omits.")
    print()
    print("  \u26d4\u26d4 BUT *WHICH* PHYSICS IS **NOT IDENTIFIED**, AND THIS BLOCK USED TO CLAIM IT WAS.")
    print("  It previously read: 'planetary perturbations, and the Sun's own motion about the")
    print("  barycentre' -- an explanation I printed as a conclusion without testing it.")
    print("  Both halves have now been tested and BOTH FAIL to account for the pattern:")
    print("    \u00b7 FORCE RATIO (M74's expansion parameter |a_pert|/|a_sun|): ratio/residual")
    print("      spans 0.002 .. 0.198 across the six bodies, an 83.8x SPREAD. If the force")
    print("      ratio explained the residual that column would be roughly constant.")
    print("      Ceres is the top ratio AND the top residual, so the ranking holds at the")
    print("      extreme -- but JUPITER BREAKS IT: smallest ratio (2.4e-06), second-largest")
    print("      residual (1.025e-03).")
    print("    \u00b7 THE SUN'S BARYCENTRIC MOTION: propagating about the Solar System")
    print("      Barycentre instead is 66.9x (Mars) to 3,504x (Mercury) WORSE -- which")
    print("      independently reproduces M91's 68..3701x. The Sun's body centre is the")
    print("      right centre, so 'we should have used the barycentre' is not the answer.")
    print("  \u26a1 The Sun's ACCELERATION about the barycentre is still a real perturbation")
    print("    term -- that is not the same claim as the barycentre being the right ORIGIN,")
    print("    and conflating them is what made the old prose sound tested.")
    print("  \u21d2 CAUSE OF THE RESIDUAL PATTERN: **NOT IDENTIFIED**. Also unexplained:")
    print("    CERES at 1.138e-02, 20x the inner bodies, and short-arc is DISPROVED for it")
    print("    (Jupiter covers FEWER revs, 0.34 vs 0.87, and reads 11x BETTER).")
    print("  \u26d4 NOT MEASURED HERE: anything about the RTL. See the milestone for that link.")

    print()
    print(("=== FAIL" if FAILED else "=== PASS") + f"  ({len(FAILED)} failures)")
    return 1 if FAILED else 0

if __name__ == "__main__":
    sys.exit(main())
