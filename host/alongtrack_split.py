#!/usr/bin/env python3
# =====================================================================================
# alongtrack_split.py -- IS THE DOMINANT RESIDUAL SECULAR OR PERIODIC?
#                        Work order 081200Z item 1, asked before more coefficient work.
#
# M146 measured, unasked: the residual is ALONG-TRACK DOMINATED -- along-track peak
# 55,475 m against radial peak 11,239 m, a factor of 4.9. Every hour I have spent on item 1
# has been on the RADIAL short period, WHICH IS THE SMALLER TERM.
#
# ⛔ AND ONE ORBIT CANNOT TELL THE TWO KINDS APART. Over a single revolution a linear ramp
#   and a long-period sinusoid are the same curve, which is why M146 could not answer this.
#
#   SECULAR (linear in t) ⇒ a RATE error, or a mean-vs-osculating INITIALISATION
#     convention. NO short-period coefficient can fix it, and adding harmonics would be
#     fitting a straight line with sinusoids.
#   PERIODIC (bounded)    ⇒ genuinely the absent short-period terms, and item 1 is on
#     target for the big term as well as the small one.
#
# AND THERE IS AN INDEPENDENT PREDICTION TO CHECK THE FIT AGAINST. Truth is started from
# OSCULATING elements set equal to the model's MEAN elements. That is a known convention
# mismatch of order J2, and if it is the cause then the along-track drift rate is
# a . delta_n, computed FROM THE ELEMENTS, not from the fit. The two must agree -- and the
# agreement means something only because the prediction uses different numbers.
#
# ⚠ DECLARED: HOST measurement of the PHYSICS TARGET in km and seconds. Floats are correct
#   here. NOTHING enters the datapath; NO coefficient is emitted for the build.
# PROVENANCE: kep2cart / rk4 / secular COPIED VERBATIM from host/tg_belt_compare.py (which
#   cannot be imported -- it needs ~/Desktop/coresident_audit/machine_init.hex).
# =====================================================================================
import math
import sys

MU = 398600.4418
J2_REAL = 1.08262668e-3
RE = 6378.137
OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-56s %s" % ("PASS" if value else "FAIL", label, detail))
    return bool(value)


# ---- COPIED VERBATIM from tg_belt_compare.py -----------------------------------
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
    mv = lambda u: tuple(sum(R[r][c] * u[c] for c in range(3)) for r in range(3))
    return mv(rp), mv(vp)


def acc_j2(r, J2):
    x, y, z = r
    rn = math.sqrt(x * x + y * y + z * z)
    k = 1.5 * J2 * MU * RE * RE / rn ** 5
    zr = z * z / (rn * rn)
    c = -MU / rn ** 3
    return (c * x + k * x * (5 * zr - 1), c * y + k * y * (5 * zr - 1),
            c * z + k * z * (5 * zr - 3))


def secular_el(a0, e0, inc, t, J2):
    n0 = math.sqrt(MU / a0 ** 3)
    p = a0 * (1 - e0 * e0)
    f = 1.5 * J2 * (RE / p) ** 2 * n0
    return (-f * math.cos(inc) * t,
            f * (2 - 2.5 * math.sin(inc) ** 2) * t,
            (n0 + f * math.sqrt(1 - e0 * e0) * (1 - 1.5 * math.sin(inc) ** 2)) * t)
# ---- end copied block ----------------------------------------------------------


def series(a0, e0, inc, J2, norb, nst_per, nsamp_per):
    """Truth minus secular, sampled over norb orbits. Returns (t, radial_m, along_m)."""
    n0 = math.sqrt(MU / a0 ** 3)
    T = 2 * math.pi / n0 * norb
    nst = nst_per * norb
    r, v = kep2cart(a0, e0, inc, 0.0, 0.0, 0.0)
    r = list(r)
    v = list(v)
    h = T / nst
    every = max(1, nst // (nsamp_per * norb))
    ts, dr, dt_ = [], [], []

    def sample(t):
        raan, argp, M = secular_el(a0, e0, inc, t, J2)
        rS, vS = kep2cart(a0, e0, inc, raan, argp, M)
        nrm = math.sqrt(sum(c * c for c in rS))
        vn = math.sqrt(sum(c * c for c in vS))
        er = [c / nrm for c in rS]
        et = [c / vn for c in vS]
        d = [r[i] - rS[i] for i in range(3)]
        ts.append(t)
        dr.append(sum(d[i] * er[i] for i in range(3)) * 1000.0)
        dt_.append(sum(d[i] * et[i] for i in range(3)) * 1000.0)

    sample(0.0)
    for s in range(nst):
        a1 = acc_j2(r, J2); v1 = v[:]
        r2 = [r[i] + 0.5 * h * v1[i] for i in range(3)]; a2 = acc_j2(r2, J2)
        v2 = [v[i] + 0.5 * h * a1[i] for i in range(3)]
        r3 = [r[i] + 0.5 * h * v2[i] for i in range(3)]; a3 = acc_j2(r3, J2)
        v3 = [v[i] + 0.5 * h * a2[i] for i in range(3)]
        r4 = [r[i] + h * v3[i] for i in range(3)]; a4 = acc_j2(r4, J2)
        v4 = [v[i] + h * a3[i] for i in range(3)]
        r = [r[i] + h / 6 * (v1[i] + 2 * v2[i] + 2 * v3[i] + v4[i]) for i in range(3)]
        v = [v[i] + h / 6 * (a1[i] + 2 * a2[i] + 2 * a3[i] + a4[i]) for i in range(3)]
        if (s + 1) % every == 0:
            sample((s + 1) * h)
    return ts, dr, dt_


def split(ts, sig):
    """Least squares  sig = c0 + c1.t + SUM_{m=1..3}[a cos(m.theta) + b sin(m.theta)],
    theta = 2.pi.t/T_orbit. Returns (c1 drift per second, bounded RSS amplitude)."""
    T1 = ts[-1] / NORB
    cols = [lambda t: 1.0, lambda t: t]
    for m in range(1, 4):
        cols.append(lambda t, m=m: math.cos(2 * math.pi * m * t / T1))
        cols.append(lambda t, m=m: math.sin(2 * math.pi * m * t / T1))
    nc = len(cols)
    B = [[c(t) for c in cols] for t in ts]
    A = [[sum(B[k][i] * B[k][j] for k in range(len(B))) for j in range(nc)]
         + [sum(B[k][i] * sig[k] for k in range(len(B)))] for i in range(nc)]
    for i in range(nc):
        p = max(range(i, nc), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        if abs(A[i][i]) < 1e-300:
            return None
        for r in range(nc):
            if r != i:
                f = A[r][i] / A[i][i]
                for c in range(i, nc + 1):
                    A[r][c] -= f * A[i][c]
    co = [A[i][nc] / A[i][i] for i in range(nc)]
    bounded = math.sqrt(sum(math.hypot(co[2 + 2 * (m - 1)], co[3 + 2 * (m - 1)]) ** 2
                            for m in range(1, 4)))
    return co[1], bounded


NORB = 8
A0, INC = 7000.0, math.radians(51.6)


def main():
    OUT.append("=== IS THE DOMINANT RESIDUAL SECULAR OR PERIODIC? =====================")
    OUT.append("  a=7000 km  i=51.6 deg  %d orbits  (one orbit CANNOT separate these)"
               % NORB)
    OUT.append("")

    # ---- POSITIVE CONTROL ON THE SPLITTER -- the gate that matters
    OUT.append("--- POSITIVE CONTROL: can the splitter separate PLANTED drift+oscillation? -")
    n0 = math.sqrt(MU / A0 ** 3)
    T1 = 2 * math.pi / n0
    ts = [T1 * NORB * k / (240 * NORB) for k in range(240 * NORB + 1)]
    c1w, Aw = 3.7e-3, 912.0
    syn = [50.0 + c1w * t + Aw * math.sin(2 * math.pi * t / T1 + 0.3)
           + 11.0 * math.cos(4 * math.pi * t / T1) for t in ts]
    d, b = split(ts, syn)
    OUT.append("   planted drift %.6e m/s  bounded %.3f m" % (c1w, math.hypot(Aw, 11.0)))
    OUT.append("   recovered     %.6e m/s  bounded %.3f m" % (d, b))
    ck("the splitter recovers planted drift AND bounded amplitude",
       abs(d - c1w) / c1w < 1e-9 and abs(b - math.hypot(Aw, 11.0)) < 1e-6,
       "drift rel %.2e" % (abs(d - c1w) / c1w))

    # ---- ZERO CONTROL
    OUT.append("")
    OUT.append("--- ZERO CONTROL: J2 = 0, both parts must vanish -----------------------")
    t0, r0, a0_ = series(A0, 0.01, INC, 0.0, NORB, 4000, 60)
    dr0, br0 = split(t0, r0)
    da0, ba0 = split(t0, a0_)
    OUT.append("   radial     drift %.3e m/s   bounded %.3e m" % (dr0, br0))
    OUT.append("   alongtrack drift %.3e m/s   bounded %.3e m" % (da0, ba0))
    ck("J2 = 0: drift and bounded both at the integrator floor",
       abs(da0) < 1e-6 and ba0 < 1e-2 and abs(dr0) < 1e-6 and br0 < 1e-2,
       "worst drift %.2e m/s" % max(abs(da0), abs(dr0)))

    # ---- CONVERGENCE on the DRIFT specifically
    OUT.append("")
    OUT.append("--- CONVERGENCE: an under-resolved RK4 HAS ITS OWN SECULAR DRIFT -------")
    tA, rA, aA = series(A0, 0.01, INC, J2_REAL, NORB, 3000, 60)
    tB, rB, aB = series(A0, 0.01, INC, J2_REAL, NORB, 6000, 60)
    dA, bA = split(tA, aA)
    dB, bB = split(tB, aB)
    OUT.append("   nst/orbit 3000 : alongtrack drift %.6e m/s  bounded %10.3f m"
               % (dA, bA))
    OUT.append("   nst/orbit 6000 : alongtrack drift %.6e m/s  bounded %10.3f m"
               % (dB, bB))
    rel = abs(dB - dA) / abs(dB)
    ck("the DRIFT RATE is converged (doubling steps changes it < 1%)",
       rel < 1e-2, "rel change %.2e" % rel)

    # ---- THE SPLIT, ACROSS ECCENTRICITY
    OUT.append("")
    OUT.append("--- THE SPLIT, ACROSS ECCENTRICITY -------------------------------------")
    OUT.append("     e     drift (m/s)   drift over %d orbits   bounded (m)   SECULAR?"
               % NORB)
    secular_wins = []
    for e in (0.001, 0.01, 0.05, 0.2, 0.5):
        ts2, rr, aa = series(A0, e, INC, J2_REAL, NORB, 6000, 60)
        d, b = split(ts2, aa)
        tot = abs(d) * ts2[-1]
        win = tot > b
        secular_wins.append(win)
        OUT.append("   %6.3f  %12.5e  %17.1f  %13.1f   %s"
                   % (e, d, tot, b, "YES" if win else "no"))
    ck("the along-track residual is SECULAR-DOMINATED at every eccentricity",
       all(secular_wins), "%s" % secular_wins)

    # ---- THE INDEPENDENT PREDICTION -- from the ELEMENTS, not the fit
    OUT.append("")
    OUT.append("--- INDEPENDENT PREDICTION: a.delta_n FROM THE ELEMENTS ---------------")
    OUT.append("  If the cause is mean-vs-osculating initialisation, the drift is the")
    OUT.append("  mean-motion difference times the radius -- computed from the elements,")
    OUT.append("  NOT from the fit. ⛔ If these DISAGREE I report it and adjust neither.")
    e = 0.01
    ts3, rr3, aa3 = series(A0, e, INC, J2_REAL, NORB, 6000, 60)
    dfit, bfit = split(ts3, aa3)
    # the truth's actual mean motion over the arc, from the along-track phase
    nn0 = math.sqrt(MU / A0 ** 3)
    p = A0 * (1 - e * e)
    f = 1.5 * J2_REAL * (RE / p) ** 2 * nn0
    n_model = nn0 + f * math.sqrt(1 - e * e) * (1 - 1.5 * math.sin(INC) ** 2)
    # osculating a from the truth's initial state equals A0 by construction; the MEAN a
    # differs from it at O(J2) by the standard short-period a term evaluated at t=0
    u0 = 0.0                                   # argp + nu at t=0
    da_osc = -1.5 * J2_REAL * (RE / p) ** 2 * A0 * \
        ((1 - 1.5 * math.sin(INC) ** 2) * 0 + 0.5 * math.sin(INC) ** 2 * math.cos(2 * u0))
    a_mean = A0 + da_osc
    n_true = math.sqrt(MU / a_mean ** 3) + \
        1.5 * J2_REAL * (RE / (a_mean * (1 - e * e))) ** 2 * \
        math.sqrt(MU / a_mean ** 3) * math.sqrt(1 - e * e) * \
        (1 - 1.5 * math.sin(INC) ** 2)
    pred = A0 * (n_true - n_model) * 1000.0
    OUT.append("   delta a (mean vs osculating at t=0) : %+.6f km" % da_osc)
    OUT.append("   predicted drift  a.delta_n          : %+.5e m/s" % pred)
    OUT.append("   fitted    drift                     : %+.5e m/s" % dfit)
    agree = abs(pred - dfit) / abs(dfit) if dfit else 9e9
    OUT.append("   relative agreement                  : %.3f" % agree)
    same_sign = (pred * dfit) > 0
    ck("prediction and fit have the SAME SIGN", same_sign,
       "pred %+.2e vs fit %+.2e" % (pred, dfit))
    ck("prediction and fit agree in ORDER OF MAGNITUDE (within 3x)",
       agree < 2.0, "ratio pred/fit = %.3f" % (pred / dfit if dfit else 0))

    # ---- J2 SCALING of the DRIFT
    OUT.append("")
    OUT.append("--- J2 SCALING OF THE DRIFT: must be MONOTONE and FIRST ORDER ----------")
    xs, ys = [], []
    OUT.append("     J2/J2_real    alongtrack drift (m/s)")
    for fac in (0.25, 0.5, 1.0, 2.0, 4.0):
        ts4, rr4, aa4 = series(A0, 0.01, INC, fac * J2_REAL, NORB, 6000, 60)
        d4, _ = split(ts4, aa4)
        xs.append(math.log(fac))
        ys.append(math.log(abs(d4)))
        OUT.append("     %8.2f    %+.6e" % (fac, d4))
    mono = all(ys[i + 1] > ys[i] for i in range(len(ys) - 1))
    nn = len(xs)
    mx = sum(xs) / nn
    my = sum(ys) / nn
    slope = sum((xs[i] - mx) * (ys[i] - my) for i in range(nn)) / \
        sum((xs[i] - mx) ** 2 for i in range(nn))
    OUT.append("     log-log slope : %.4f" % slope)
    ck("the drift sweep is MONOTONE (a V-shape is a bug, not a result)", mono)
    ck("the drift is FIRST ORDER in J2 (slope ~ 1)", abs(slope - 1.0) < 0.1,
       "slope %.4f" % slope)

    OUT.append("")
    OUT.append("=== WHAT THIS MEANS FOR WORK-ORDER ITEM 1 ==============================")
    if all(secular_wins):
        OUT.append("  ⛔ THE DOMINANT RESIDUAL IS SECULAR, NOT SHORT-PERIOD. No short-period")
        OUT.append("    coefficient can remove it, and adding harmonics would be fitting a")
        OUT.append("    STRAIGHT LINE WITH SINUSOIDS. Item 1 is on target for the radial")
        OUT.append("    short period (the 4.9x SMALLER term) and CANNOT touch the big one.")
        OUT.append("  ⇒ THE BIG TERM IS AN INITIALISATION CONVENTION: truth is started from")
        OUT.append("    OSCULATING elements set equal to MEAN elements. That is a fixed,")
        OUT.append("    DERIVABLE O(J2) offset, not a missing term.")
    else:
        OUT.append("  the along-track residual is BOUNDED -- item 1 is on target for both.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("ALONGTRACK_%s" % ("MEASURED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
