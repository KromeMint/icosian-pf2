#!/usr/bin/env python3
# =====================================================================================
# sp_harmonics_measured.py -- MEASURE the short-period residual and its harmonics.
#                             Work order 081200Z item 1.
#
# WHY: two live gates disagree and neither is the physics.
#   * tg_shortperiod_derived.py PRINTS "MEASURED irreducible short-period residual
#     (M32/M33 LEO) = 1,057 m" and gates 0.5 < pred/1057 < 2.0. THE 1,057 IS A HARDCODED
#     CONSTANT RECALLED FROM A MILESTONE, NOT A MEASUREMENT TAKEN THERE -- and my own
#     ladder records M33's figure as 1,086 m. The failing ratio 8.929 is suspect on BOTH
#     sides, and the work order warns "NOT from Brouwer: I have mis-applied that once
#     already, by 8x" -- the same magnitude.
#   * tg_pair_coeffs_derived.py fails its own ordering gate and says, verbatim:
#     "THE HARMONIC ORDERING DISAGREES WITH M31's FIT (m=3 exceeds m=1,2 here). I DO NOT
#     KNOW WHICH IS RIGHT."
# ⇒ So: measure it. Not adjust a derivation until it matches a remembered number.
#
# ⚑ THE CLOCK IS E, NOT M. Work order: "CLOCK E, NOT M -- Kepler's equation is a
#   consequence of choosing the wrong clock." The pair form's phase is lambda = omega + E,
#   so a decomposition in M would describe a clock the engine does not run -- and would
#   redistribute harmonic weight, which is a candidate cause of the very disagreement
#   above. Both are computed here so the difference is visible, not argued.
#
# ⚠ DECLARED: this is a HOST measurement of the PHYSICS TARGET in km and radians. It is the
#   external witness the native form is fitted AGAINST, so floats are correct here. NOTHING
#   from this file enters the datapath and no A_m/B_m is emitted for the build.
#
# PROVENANCE: kep2cart / rk4 (full-J2) / secular are COPIED VERBATIM from
#   host/tg_belt_compare.py (which cannot be imported -- it requires
#   ~/Desktop/coresident_audit/machine_init.hex and exits 2 without it). Copied rather
#   than reimplemented so the truth propagator is not a new object whose bugs I would own.
# =====================================================================================
import math
import sys

MU = 398600.4418
J2_REAL = 1.08262668e-3
RE = 6378.137
OUT, GATES = [], []


def ck(label, value, detail=""):
    GATES.append((label, bool(value)))
    OUT.append("  [%s] %-58s %s" % ("PASS" if value else "FAIL", label, detail))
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


def rk4_series(a0, e0, inc, raan0, argp0, M0, T, nst, J2, nsamp):
    """Full-J2 truth. Returns nsamp samples (t, r, v) over [0,T]. The integrator body is
    tg_belt_compare's rk4 verbatim; only the sampling is added."""
    r, v = kep2cart(a0, e0, inc, raan0, argp0, M0)
    r = list(r)
    v = list(v)
    h = T / nst
    every = max(1, nst // nsamp)
    out = [(0.0, tuple(r), tuple(v))]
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
            out.append(((s + 1) * h, tuple(r), tuple(v)))
    return out


def secular_elements(a0, e0, inc, raan0, argp0, M0, t, J2):
    """tg_belt_compare's `secular` verbatim, as a function of the orbit."""
    n0 = math.sqrt(MU / a0 ** 3)
    p = a0 * (1 - e0 * e0)
    f = 1.5 * J2 * (RE / p) ** 2 * n0
    return (raan0 - f * math.cos(inc) * t,
            argp0 + f * (2 - 2.5 * math.sin(inc) ** 2) * t,
            M0 + (n0 + f * math.sqrt(1 - e0 * e0) *
                  (1 - 1.5 * math.sin(inc) ** 2)) * t)
# ---- end copied block ----------------------------------------------------------


def harmonics(phase, sig, mmax=6):
    """Least-squares projection onto {1, cos m.phase, sin m.phase}. Returns amplitude
    per m. Normal equations solved by exact Gaussian elimination on floats."""
    ncol = 1 + 2 * mmax
    B = []
    for ph in phase:
        row = [1.0]
        for m in range(1, mmax + 1):
            row.append(math.cos(m * ph))
            row.append(math.sin(m * ph))
        B.append(row)
    A = [[sum(B[k][i] * B[k][j] for k in range(len(B))) for j in range(ncol)]
         + [sum(B[k][i] * sig[k] for k in range(len(B)))] for i in range(ncol)]
    for i in range(ncol):
        p = max(range(i, ncol), key=lambda r: abs(A[r][i]))
        A[i], A[p] = A[p], A[i]
        if abs(A[i][i]) < 1e-300:
            return None
        for r in range(ncol):
            if r != i:
                f = A[r][i] / A[i][i]
                for c in range(i, ncol + 1):
                    A[r][c] -= f * A[i][c]
    co = [A[i][ncol] / A[i][i] for i in range(ncol)]
    amp = [abs(co[0])]
    for m in range(1, mmax + 1):
        amp.append(math.hypot(co[2 * m - 1], co[2 * m]))
    return amp


def residual_harmonics(a0, e0, inc, J2, nst, nsamp=240, mmax=6, clock='E'):
    """Short-period signature = truth minus secular-only, decomposed in E (or M)."""
    n0 = math.sqrt(MU / a0 ** 3)
    T = 2 * math.pi / n0
    ser = rk4_series(a0, e0, inc, 0.0, 0.0, 0.0, T, nst, J2, nsamp)
    ph, dr, dt_ = [], [], []
    for (t, rT, vT) in ser:
        raan, argp, M = secular_elements(a0, e0, inc, 0.0, 0.0, 0.0, t, J2)
        rS, vS = kep2cart(a0, e0, inc, raan, argp, M)
        # radial and along-track components of the difference, in the secular frame
        nrm = math.sqrt(sum(c * c for c in rS))
        er = [c / nrm for c in rS]
        vn = math.sqrt(sum(c * c for c in vS))
        et = [c / vn for c in vS]
        d = [rT[i] - rS[i] for i in range(3)]
        dr.append(sum(d[i] * er[i] for i in range(3)) * 1000.0)     # metres
        dt_.append(sum(d[i] * et[i] for i in range(3)) * 1000.0)
        # the CLOCK. E from the secular mean anomaly, by Newton -- the engine's clock.
        if clock == 'E':
            E = M
            for _ in range(80):
                E = E - (E - e0 * math.sin(E) - M) / (1 - e0 * math.cos(E))
            ph.append(E)
        else:
            ph.append(M)
    return harmonics(ph, dr, mmax), harmonics(ph, dt_, mmax), dr, dt_


def main():
    A0, INC = 7000.0, math.radians(51.6)
    OUT.append("=== SHORT-PERIOD RESIDUAL, MEASURED -- NOT RECALLED ====================")
    OUT.append("  orbit a=7000 km  i=51.6 deg  (tg_belt_compare's own case)")
    OUT.append("")

    # ------------------------------------------------------------------
    # POSITIVE CONTROL ON THE FITTER -- planted coefficients must come back
    # ------------------------------------------------------------------
    OUT.append("--- POSITIVE CONTROL: can the projector recover PLANTED coefficients? ---")
    ph = [2 * math.pi * k / 400 for k in range(400)]
    want = {1: 3.0, 2: 7.0, 3: 0.25}
    sig = [sum(want[m] * math.cos(m * p + 0.4) for m in want) for p in ph]
    got = harmonics(ph, sig)
    OUT.append("   planted m1=3.0 m2=7.0 m3=0.25 -> recovered %s"
               % ["%.6f" % g for g in got[1:4]])
    ck("the projector recovers planted coefficients to 1e-9",
       all(abs(got[m] - want[m]) < 1e-9 for m in want),
       "worst %.2e" % max(abs(got[m] - want[m]) for m in want))

    # ------------------------------------------------------------------
    # ZERO CONTROL -- J2 = 0 must give identically zero
    # ------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- ZERO CONTROL: J2 = 0, where the answer is known EXACTLY ------------")
    hr0, ht0, dr0, _ = residual_harmonics(A0, 0.01, INC, 0.0, 20000)
    OUT.append("   max |radial residual| at J2 = 0 : %.6e m" % max(abs(x) for x in dr0))
    OUT.append("   harmonic amplitudes m=0..3      : %s" % ["%.3e" % x for x in hr0[:4]])
    ck("J2 = 0 gives a residual at the integrator floor (< 1e-3 m)",
       max(abs(x) for x in dr0) < 1e-3,
       "%.2e m -- anything larger is my quadrature, not physics"
       % max(abs(x) for x in dr0))

    # ------------------------------------------------------------------
    # CONVERGENCE -- double the steps, amplitudes must agree
    # ------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- CONVERGENCE: an unconverged RK4 MANUFACTURES HIGH HARMONICS --------")
    e_ref = 0.01
    hA, _, _, _ = residual_harmonics(A0, e_ref, INC, J2_REAL, 20000)
    hB, _, _, _ = residual_harmonics(A0, e_ref, INC, J2_REAL, 40000)
    OUT.append("    m   nst=20000 (m)    nst=40000 (m)     rel change")
    worst = 0.0
    for m in range(0, 5):
        rc = abs(hB[m] - hA[m]) / hB[m] if hB[m] > 1e-12 else 0.0
        worst = max(worst, rc)
        OUT.append("   %2d   %14.4f   %14.4f   %10.2e" % (m, hA[m], hB[m], rc))
    ck("amplitudes converged: doubling the steps changes them < 1%",
       worst < 1e-2, "worst %.2e" % worst)

    # ------------------------------------------------------------------
    # THE ORDERING -- the thing the two gates disagree about
    # ------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- THE HARMONIC ORDERING, MEASURED, ACROSS ECCENTRICITY ---------------")
    OUT.append("  ⚠ m=0 is an ALIGNMENT CHOICE (truth starts from the model's own")
    OUT.append("    elements, so the difference is 0 at t=0) -- a mean-vs-osculating")
    OUT.append("    convention, NOT a short-period term. Excluded from the verdict.")
    OUT.append("")
    OUT.append("     e      clock      m1         m2         m3         m4    dominant")
    verdict = {}
    for e in (0.001, 0.01, 0.05, 0.2, 0.5):
        for clk in ('E', 'M'):
            hr, ht, dr, dt_ = residual_harmonics(A0, e, INC, J2_REAL, 40000, clock=clk)
            dom = max(range(1, 7), key=lambda m: hr[m])
            verdict[(e, clk)] = (hr, dom)
            OUT.append("   %6.3f    %s    %9.2f  %9.2f  %9.2f  %9.2f    m=%d"
                       % (e, clk, hr[1], hr[2], hr[3], hr[4], dom))
    OUT.append("")
    domE = [verdict[(e, 'E')][1] for e in (0.001, 0.01, 0.05, 0.2, 0.5)]
    domM = [verdict[(e, 'M')][1] for e in (0.001, 0.01, 0.05, 0.2, 0.5)]
    OUT.append("   dominant harmonic in E across e : %s" % domE)
    OUT.append("   dominant harmonic in M across e : %s" % domM)
    ck("the dominant harmonic is the SAME in E and M (clock does not decide it)",
       domE == domM, "E %s vs M %s" % (domE, domM))
    ck("the dominant harmonic is m=1 or m=2, as M31's FIT found (not m=3)",
       all(d in (1, 2) for d in domE), "measured %s" % domE)

    # ------------------------------------------------------------------
    # THE AMPLITUDE -- replacing the recalled 1,057 / 1,086
    # ------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- THE AMPLITUDE, MEASURED (replaces the recalled 1,057 / 1,086 m) ----")
    hr, ht, dr, dt_ = residual_harmonics(A0, 0.001, INC, J2_REAL, 40000)
    pk = max(abs(x) for x in dr)
    rms = math.sqrt(sum(x * x for x in dr) / len(dr))
    sp = math.sqrt(sum(hr[m] ** 2 for m in range(1, 7)))
    OUT.append("   at e = 0.001 (tg_belt_compare's own case):")
    OUT.append("     peak |radial residual|            %12.3f m" % pk)
    OUT.append("     RMS  radial residual              %12.3f m" % rms)
    OUT.append("     short-period only (m>=1, RSS)     %12.3f m" % sp)
    OUT.append("     m=0 alignment offset              %12.3f m   <- NOT short-period"
               % hr[0])
    OUT.append("     along-track peak                  %12.3f m"
               % max(abs(x) for x in dt_))
    OUT.append("   RECALLED in tg_shortperiod_derived.py : 1,057 m")
    OUT.append("   RECALLED in my own ladder as M33's    : 1,086 m")
    OUT.append("   derived scale (3/2) J2 (RE/a)^2 a     : %12.3f m"
               % (1.5 * J2_REAL * (RE / A0) ** 2 * A0 * 1000))
    OUT.append("   ⇒ ratio derived / MEASURED short-period = %.3f"
               % (1.5 * J2_REAL * (RE / A0) ** 2 * A0 * 1000 / sp))

    # ------------------------------------------------------------------
    # J2 SCALING -- must be MONOTONE and FIRST ORDER
    # ------------------------------------------------------------------
    OUT.append("")
    OUT.append("--- J2 SCALING: short-period terms are O(J2), so slope must be 1 -------")
    xs, ys = [], []
    OUT.append("     J2/J2_real        short-period RSS (m)")
    for f in (0.25, 0.5, 1.0, 2.0, 4.0):
        h, _, _, _ = residual_harmonics(A0, 0.01, INC, f * J2_REAL, 40000)
        s = math.sqrt(sum(h[m] ** 2 for m in range(1, 7)))
        xs.append(math.log(f))
        ys.append(math.log(s))
        OUT.append("     %8.2f        %18.3f" % (f, s))
    mono = all(ys[i + 1] > ys[i] for i in range(len(ys) - 1))
    nn = len(xs)
    mx = sum(xs) / nn
    my = sum(ys) / nn
    slope = sum((xs[i] - mx) * (ys[i] - my) for i in range(nn)) / \
        sum((xs[i] - mx) ** 2 for i in range(nn))
    OUT.append("     log-log slope : %.4f" % slope)
    ck("the J2 sweep is MONOTONE (a V-shape is a bug, not a result)", mono)
    ck("the short-period amplitude is FIRST ORDER in J2 (slope ~ 1)",
       abs(slope - 1.0) < 0.05, "slope %.4f" % slope)
    OUT.append("  ⇒ CONFIRMS tg_order_audit's slope 1.0070 FROM THE OTHER SIDE: the")
    OUT.append("    residual is first order in J2 because the MISSING TERMS are O(J2).")
    OUT.append("    M91's \"the floor is first-order truncation\" stays RETRACTED.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("SP_HARMONICS_%s" % ("MEASURED" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
