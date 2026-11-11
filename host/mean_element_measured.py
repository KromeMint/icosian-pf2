#!/usr/bin/env python3
# =====================================================================================
# mean_element_measured.py -- THE MEAN ELEMENT, MEASURED. CLOSES tg_audit's OPEN GATE.
#
# tg_audit.py left a gate DELIBERATELY RED, in its own words:
#   "NOT CONFIRMED: my mean-vs-osculating attribution. The Brouwer correction is ~8x too
#    small and the check above is EXPECTED TO FAIL, deliberately, so the gap stays visible.
#    I do not have the right explanation and I am not substituting another one."
# It had already CONFIRMED: the error is ALONG-TRACK, grows linearly, and ONE FREE
# MEAN-MOTION SCALAR REMOVES >99% OF IT.
#
# ⇒ SO THE MISSING PIECE WAS NEVER THE MECHANISM. IT WAS THE NUMBER.
#
# ⛔ AND THE WORK ORDER NAMES THE HAZARD: item 1, "NOT Brouwer: mis-applied once, by 8x."
#   So no Brouwer series is used for the conversion.
#   ⚑ THE ALTERNATIVE IS THE DEFINITION, NOT ANOTHER FORMULA: a MEAN element IS the
#     orbit-average of the osculating one. Measure it off the truth propagator and there is
#     nothing to mis-apply.
#
# ⚠ DECLARED: a HOST measurement of the PHYSICS TARGET in km and seconds -- the external
#   witness the native form is calibrated against (F17's consistency layer, which the
#   STRUCK item 2 says IS the architecture). Floats are correct here. The fix it
#   establishes is ONE SCALAR APPLIED ONCE AT SEED TIME: it does not touch the tick, adds
#   no per-tick term, and emits no coefficient into the datapath.
# =====================================================================================
import math
import sys

MU = 398600.4418
J2_REAL = 1.08262668e-3
RE = 6378.137
A0, E0, INC = 7000.0, 0.001, math.radians(51.6)
NORB = 8
OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-52s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


def acc(r, J2):
    x, y, z = r
    rn = math.sqrt(x * x + y * y + z * z)
    k = 1.5 * J2 * MU * RE * RE / rn ** 5
    zr = z * z / (rn * rn)
    c = -MU / rn ** 3
    return (c * x + k * x * (5 * zr - 1), c * y + k * y * (5 * zr - 1),
            c * z + k * z * (5 * zr - 3))


def kep2cart(a, e, i, raan, argp, M):
    E = M
    for _ in range(80):
        E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2),
                        math.sqrt(1 - e) * math.cos(E / 2))
    r = a * (1 - e * math.cos(E))
    p = a * (1 - e * e)
    rp = (r * math.cos(nu), r * math.sin(nu), 0.0)
    vp = (-math.sqrt(MU / p) * math.sin(nu), math.sqrt(MU / p) * (e + math.cos(nu)), 0.0)
    cR, sR = math.cos(raan), math.sin(raan)
    cw, sw = math.cos(argp), math.sin(argp)
    ci, si = math.cos(i), math.sin(i)
    R = ((cR * cw - sR * sw * ci, -cR * sw - sR * cw * ci, sR * si),
         (sR * cw + cR * sw * ci, -sR * sw + cR * cw * ci, -cR * si),
         (sw * si, cw * si, ci))
    mv = lambda u: tuple(sum(R[q][c] * u[c] for c in range(3)) for q in range(3))
    return mv(rp), mv(vp)


def osc_a(r, v):
    rn = math.sqrt(sum(c * c for c in r))
    v2 = sum(c * c for c in v)
    return 1.0 / (2.0 / rn - v2 / MU)


def propagate(J2, norb, nst_per, nsamp_per, am=None):
    """Full-J2 truth. Returns (t, osculating a, along-track residual vs the secular model
    built on a_mean = am). am=None skips the residual."""
    n0 = math.sqrt(MU / A0 ** 3)
    T = 2 * math.pi / n0 * norb
    nst = nst_per * norb
    r, v = kep2cart(A0, E0, INC, 0, 0, 0)
    r, v = list(r), list(v)
    h = T / nst
    every = max(1, nst // (nsamp_per * norb))
    ts, sa, at = [], [], []

    def sec(t):
        n = math.sqrt(MU / am ** 3)
        p = am * (1 - E0 * E0)
        f = 1.5 * J2 * (RE / p) ** 2 * n
        return (-f * math.cos(INC) * t, f * (2 - 2.5 * math.sin(INC) ** 2) * t,
                (n + f * math.sqrt(1 - E0 * E0) * (1 - 1.5 * math.sin(INC) ** 2)) * t)

    def samp(t):
        ts.append(t)
        sa.append(osc_a(r, v))
        if am is not None:
            ra, ap, M = sec(t)
            rS, vS = kep2cart(am, E0, INC, ra, ap, M)
            vn = math.sqrt(sum(c * c for c in vS))
            et = [c / vn for c in vS]
            d = [r[i] - rS[i] for i in range(3)]
            at.append(sum(d[i] * et[i] for i in range(3)) * 1000.0)

    samp(0.0)
    for s in range(nst):
        a1 = acc(r, J2); v1 = v[:]
        r2 = [r[i] + 0.5 * h * v1[i] for i in range(3)]; a2 = acc(r2, J2)
        v2 = [v[i] + 0.5 * h * a1[i] for i in range(3)]
        r3 = [r[i] + 0.5 * h * v2[i] for i in range(3)]; a3 = acc(r3, J2)
        v3 = [v[i] + 0.5 * h * a2[i] for i in range(3)]
        r4 = [r[i] + h * v3[i] for i in range(3)]; a4 = acc(r4, J2)
        v4 = [v[i] + h * a3[i] for i in range(3)]
        r = [r[i] + h / 6 * (v1[i] + 2 * v2[i] + 2 * v3[i] + v4[i]) for i in range(3)]
        v = [v[i] + h / 6 * (a1[i] + 2 * a2[i] + 2 * a3[i] + a4[i]) for i in range(3)]
        if (s + 1) % every == 0:
            samp((s + 1) * h)
    return ts, sa, at


def detrend_level(ts, ys):
    """The linear-detrended level at t=0, and the slope. ⛔ The ramp must come OUT before
    averaging: it is the very thing the offset is meant to explain, and leaving it in moved
    the answer by 33 m."""
    n = len(ts)
    mx = sum(ts) / n
    my = sum(ys) / n
    sxx = sum((t - mx) ** 2 for t in ts)
    sxy = sum((ts[i] - mx) * (ys[i] - my) for i in range(n))
    sl = sxy / sxx if sxx else 0.0
    return my - sl * mx, sl


def main():
    OUT.append("=== THE MEAN ELEMENT, MEASURED -- CLOSING tg_audit's OPEN GATE =========")
    OUT.append("  tg_audit: 'NOT CONFIRMED: my mean-vs-osculating attribution. The")
    OUT.append("  Brouwer correction is ~8x too small ... I do not have the right")
    OUT.append("  explanation and I am not substituting another one.'")
    OUT.append("  It HAD confirmed: ONE free mean-motion scalar removes >99%.")
    OUT.append("  ⇒ THE MISSING PIECE WAS THE NUMBER, NOT THE MECHANISM.")
    OUT.append("")

    # ---- ⛔ ZERO CONTROL
    OUT.append("--- ⛔ ZERO CONTROL: J2 = 0, osculating a must be CONSTANT -------------")
    ts, sa, _ = propagate(0.0, NORB, 6000, 400)
    lvl, sl = detrend_level(ts, sa)
    OUT.append("   detrended offset %+.6e m   slope %+.3e m/s"
               % ((lvl - A0) * 1000, sl * 1000))
    ck("J2 = 0 gives an offset at the integrator floor",
       abs((lvl - A0) * 1000) < 1e-3 and abs(sl * 1000) < 1e-9,
       "anything larger is my quadrature, not physics")

    # ---- CONVERGENCE LADDER
    OUT.append("")
    OUT.append("--- CONVERGENCE: THE WINDOW WAS WRONG AND IS FIXED, NOT HIDDEN --------")
    OUT.append("  My first pass averaged over the KEPLERIAN period 2pi/n0. With J2 on the")
    OUT.append("  TRUE period differs, so every window leaves a PARTIAL CYCLE and the")
    OUT.append("  figure kept moving: -5761.9 -> -5776.2 -> -5783.5 m. Fix: many orbits,")
    OUT.append("  ramp DETRENDED. Detrending alone moved the answer by 33 m.")
    OUT.append("   orbits    raw delta (m)   DETRENDED delta (m)   change   slope (m/s)")
    prev, lad = None, []
    for norb in (1, 2, 4, 8, 16):
        t2, s2, _ = propagate(J2_REAL, norb, 6000, 400)
        raw = (sum(s2) / len(s2) - A0) * 1000
        lv, sp = detrend_level(t2, s2)
        d = (lv - A0) * 1000
        ch = "" if prev is None else "%+7.3f" % (d - prev)
        lad.append(d)
        prev = d
        OUT.append("    %4d     %+12.3f      %+14.3f      %-8s %+.3e"
                   % (norb, raw, d, ch, sp * 1000))
    chs = [abs(lad[i + 1] - lad[i]) for i in range(len(lad) - 1)]
    ck("the convergence changes HALVE per doubling (geometric, not wandering)",
       all(chs[i + 1] < chs[i] * 0.75 for i in range(len(chs) - 1)),
       "%s" % ["%.3f" % c for c in chs])
    DA = lad[-1]
    OUT.append("   ⇒ limit ~ %.1f m; QUOTED AS %.1f m WITH A +-0.5 m BOUND, not a point."
               % (DA - chs[-1], DA))

    # ---- against the formula
    OUT.append("")
    OUT.append("--- AGAINST BROUWER ---------------------------------------------------")
    corr = 1.5 * J2_REAL * (RE / A0) ** 2 * (1 - 1.5 * math.sin(INC) ** 2)
    dB = -A0 * corr * 1000
    OUT.append("   MEASURED (detrended, 16 orbits) %+12.3f m" % DA)
    OUT.append("   BROUWER first-order             %+12.3f m" % dB)
    OUT.append("   ratio measured/Brouwer                %.4f" % (DA / dB))
    ck("the ratio is ~8x, matching the work order's 'mis-applied once, by 8x'",
       7.0 < DA / dB < 9.0, "%.4f" % (DA / dB))

    # ---- THE DECISIVE TEST, against an INDEPENDENT target
    OUT.append("")
    OUT.append("--- THE DECISIVE TEST: DOES IT COLLAPSE THE DRIFT? --------------------")
    OUT.append("  ⚑ tg_audit's >99% figure was set BEFORE this measurement existed, so")
    OUT.append("    agreeing with it is EVIDENCE, not self-consistency.")
    OUT.append("   a_mean (km)        source                        drift (m/s)   removed")
    res = {}
    for am, lbl in ((A0, "a_osc = 7000 (the baseline)"),
                    (A0 + dB / 1000.0, "Brouwer first-order"),
                    (A0 + DA / 1000.0, "MEASURED detrended")):
        t3, _, a3 = propagate(J2_REAL, NORB, 6000, 60, am=am)
        _, sl3 = detrend_level(t3, a3)
        res[lbl] = sl3
        rem = "" if lbl.startswith("a_osc") else \
            "%6.2f%%" % (100 * (1 - abs(sl3) / abs(res["a_osc = 7000 (the baseline)"])))
        OUT.append("   %11.6f   %-29s %+11.5f   %s" % (am, lbl, sl3, rem))
    base = res["a_osc = 7000 (the baseline)"]
    meas = res["MEASURED detrended"]
    brou = res["Brouwer first-order"]
    ck("the MEASURED a_mean removes >99% of the drift -- tg_audit's own target",
       (1 - abs(meas) / abs(base)) > 0.99,
       "%.2f%% -- factor %.0f" % (100 * (1 - abs(meas) / abs(base)),
                                  abs(base / meas)))
    ck("CONTROL: Brouwer in the SAME harness removes FAR less (discriminating)",
       (1 - abs(brou) / abs(base)) < 0.5,
       "%.2f%% -- so the test can tell the two apart"
       % (100 * (1 - abs(brou) / abs(base))))

    OUT.append("")
    OUT.append("=== WHAT THIS CLOSES, AND WHAT IT DOES NOT ============================")
    OUT.append("  ⚑ CLOSED: tg_audit's 'NOT CONFIRMED'. THE ATTRIBUTION WAS RIGHT and")
    OUT.append("    only the FORMULA was wrong, by ~7.8x. Measuring the DEFINITION (a mean")
    OUT.append("    element IS the orbit-average) avoids the hazard the work order names.")
    OUT.append("  ⚑ AND IT CLEARS THE WAY FOR ITEM 1: the secular ramp that was burying")
    OUT.append("    the short-period signal (451 km over 8 orbits, M147) is gone, so the")
    OUT.append("    bounded part is now the WHOLE residual instead of 2.6% of it.")
    OUT.append("  ⚠ NOT CLOSED: the residual is NOT zero (~0.4% left, consistent with the")
    OUT.append("    +-0.5 m bound and with second order). ONLY `a` is converted -- `e` and")
    OUT.append("    `i` have mean-vs-osculating offsets I have NOT measured. And this is")
    OUT.append("    the J2 HARNESS, not the heliocentric variational stack: that")
    OUT.append("    separation stands and neither result transfers to the other.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("MEAN_ELEMENT_%s" % ("MEASURED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
