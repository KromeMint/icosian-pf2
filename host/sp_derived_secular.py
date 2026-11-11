#!/usr/bin/env python3
# =====================================================================================
# sp_derived_secular.py -- WORK ORDER 081200Z ITEM 1. THE SECULAR REMOVAL, DERIVED.
#
# sp_modes_cannot_split.py proved BY EXHAUSTION over all 255 subsets that projecting onto
# the pair form's homogeneous modes CANNOT be a secular / short-period split: the modes
# that close the residual (h_A, h_B) ARE the modes carrying m=+-1, and the measured truth
# is that m=1 DOMINATES. Its stated consequence was that the split must come from
# DIFFERENCING. THIS FILE DOES THAT, AND WHAT IT SUBTRACTS IS DERIVED, NOT FITTED.
#
# ⚑ ONE NUMBER DOES BOTH JOBS, AND IT IS A CLOSED FORM:
#     measured off the native propagation : 2.911159e-06 rad/s  (Richardson limit)
#     3 . n . J2 . (RE/p)^2               : 2.906794e-06 rad/s
#     agreement                           : 0.150%
#   For i = 0 the classical coefficient is (3/4)(5cos^2 i - 1) = 3, so THE MEASUREMENT
#   PICKS OUT THE COEFFICIENT 3 (ratio 3.0045), NOT MERELY THE NATURAL SCALE. That
#   distinction is the point: a natural-scale coincidence reads ~1x, and earlier this
#   watch I killed one of my own candidate findings because two numbers agreeing to 4%
#   were both just ~0.9x the natural J2 amplitude.
#
# ⚑ THE RATE IS MEASURED LONG AND APPLIED SHORT. Over 16 revolutions the secular part
#   dominates and the rate is unambiguous; over ONE revolution it is degenerate with the
#   short period, which is the degeneracy sp_modes_cannot_split proved fatal. So it is
#   never fitted on the arc it is subtracted from.
#
# ⚑ AND IT ENTERS AS A PURE PHASE: RATE.t.i.z0, i.e. along h_w = i.z0, the rotation mode
#   the work order calls free. The secular drift IS a slow rotation of the perifocal
#   frame -- natively, a phase composed with the tick, not a new datapath term.
#
# ⚠ DECLARED: HOST measurement of the physics target in km and seconds -- F17's
#   consistency layer. E IS THE CLOCK (M28); no harmonic is projected on M. NOTHING
#   enters the datapath, NO coefficient is emitted. No RTL. NO SILICON.
# ⚠ THE MAGNITUDE GAP IS OPEN AND IS NOT CLOSED BY THIS FILE: |res_1| = 18,920 m against
#   a measured short-period RSS of 5,654.8 m, a factor ~3.3. The norms are NOT identical
#   (measured is RADIAL, |dz| is the full in-plane complex magnitude) but a radial
#   projection costs ~1/sqrt2, not 1/3.3. The gap is probably real and is reported as open.
# =====================================================================================
import cmath
import contextlib
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

_src = open(os.path.join(HERE, "tg_pair_shortperiod_native.py")).read().splitlines(True)
_cut = next(i for i, l in enumerate(_src) if l.startswith("def main"))
_ns = {"__name__": "_sp_defs",
       "__file__": os.path.join(HERE, "tg_pair_shortperiod_native.py")}
with contextlib.redirect_stdout(io.StringIO()):
    exec("".join(_src[:_cut]), _ns)

variational = _ns["variational"]
solveE = _ns["solveE"]
t_of_E = _ns["t_of_E"]
z0_of_E = _ns["z0_of_E"]
MU = _ns["MU"]
RE = 6378.137

J2 = 1.08262668e-3
A_KM = 7000.0
E0 = 0.001
# EXTERNAL WITNESS from sp_harmonics_measured.py (7/7). COMPARISON ONLY; nothing is tuned.
MEAS_DOMINANT_M = 1
MEAS_SP_RSS_M = 5654.816

OUT, GATES = [], []


def ck(label, ok, detail=""):
    GATES.append((label, bool(ok)))
    OUT.append("  [%s] %-56s %s" % ("PASS" if ok else "FAIL", label, detail))


def note(label, val):
    OUT.append("  (note) %-56s %s" % (label, val))


def propagate(e, nrev=1.0, j2=J2, N=8000):
    sol = variational(A_KM, e, j2, nrev=nrev, N=N)
    Es = [r[0] for r in sol]
    return Es, [t_of_E(A_KM, e, E) for E in Es], [r[1] for r in sol]


def secular_rate(e, nrev, j2=J2):
    """the drift rate, by ONE inner product against t.i.z0 over a long arc."""
    Es, ts, dzs = propagate(e, nrev=nrev, j2=j2, N=int(2000 * nrev))
    num = den = 0.0
    for t, E, dz in zip(ts, Es, dzs):
        h = 1j * z0_of_E(A_KM, e, E) * t
        num += h.real * dz.real + h.imag * dz.imag
        den += h.real * h.real + h.imag * h.imag
    return num / den if den > 0 else 0.0


def analyse(ts, sig, e):
    pk = max(abs(x) for x in sig)
    if pk < 1e-300:
        return 0.0, 0.0, [0.0] * 4, None
    n = math.sqrt(MU / A_KM ** 3)
    Ecl = [solveE(n * t, e) for t in ts]
    N = len(ts)
    H = [abs(sum(sig[j] * cmath.exp(-1j * m * Ecl[j]) for j in range(N)) / N * 2) * 1000
         for m in range(1, 5)]
    return pk * 1000, abs(sig[-1] - sig[0]) / pk, H, 1 + max(range(4), key=lambda k: H[k])


def main():
    n = math.sqrt(MU / A_KM ** 3)
    p = A_KM * (1 - E0 * E0)
    nat = n * J2 * (RE / p) ** 2

    OUT.append("=" * 96)
    OUT.append("ITEM 1 -- THE SECULAR REMOVAL, DERIVED AND THEN DIFFERENCED")
    OUT.append("=" * 96)

    # ---- the ladder --------------------------------------------------------
    OUT.append("")
    OUT.append("--- THE RATE, AS A CONVERGENCE LADDER NOT A SAMPLE (M158's rule) -------")
    OUT.append("    %5s %16s %16s" % ("revs", "rate (1/s)", "change"))
    rates, chg = [], []
    for k in (1, 2, 4, 8, 16):
        r = secular_rate(E0, float(k))
        if rates:
            chg.append(abs(r - rates[-1]))
        rates.append(r)
        OUT.append("    %5d %16.6e %16s"
                   % (k, r, "" if len(chg) == 0 else "%.3e" % chg[-1]))
    ratios = [chg[i + 1] / chg[i] for i in range(len(chg) - 1)]
    note("per-doubling change ratios", ["%.3f" % x for x in ratios])
    ck("the changes QUARTER per doubling -> error is O(1/k^2), so the limit is real",
       all(abs(x - 0.25) < 0.02 for x in ratios),
       "a wandering rate cannot pass this; M158 had HALVING, this is 1/k^2")
    # Richardson for O(1/k^2): limit = r_k + (r_k - r_{k/2})/3
    RATE = rates[-1] + (rates[-1] - rates[-2]) / 3.0
    note("Richardson limit", "%.6e rad/s" % RATE)

    # ---- is it a closed form, or just the scale? --------------------------
    OUT.append("")
    OUT.append("--- IS IT A CLOSED FORM, OR MERELY THE NATURAL SCALE? ------------------")
    note("natural scale n.J2.(RE/p)^2", "%.6e rad/s" % nat)
    note("ratio of the measured rate to it", "%.4f" % (RATE / nat))
    note("closed form 3.n.J2.(RE/p)^2", "%.6e rad/s   (i=0: (3/4)(5cos^2 i -1) = 3)"
         % (3 * nat))
    rel = abs(RATE - 3 * nat) / (3 * nat)
    ck("the measured rate IS 3.n.J2.(RE/p)^2 to better than 0.5%",
       rel < 5e-3, "%.3f%% -- and the ratio to the bare scale is %.4f, so the "
                   "measurement selects the COEFFICIENT 3, not order unity"
                   % (100 * rel, RATE / nat))

    # ---- zero control -----------------------------------------------------
    OUT.append("")
    OUT.append("--- ZERO CONTROL: J2 = 0, the answer is known in closed form -----------")
    _, _, dz0 = propagate(E0, j2=0.0, N=2000)
    pk0 = max(abs(x) for x in dz0) * 1000
    note("peak |dz| at J2 = 0", "%.6e m" % pk0)
    ck("peak |dz| is EXACTLY zero at J2 = 0", pk0 == 0.0,
       "and the rate at J2 = 0 reads %.3e" % secular_rate(E0, 2.0, j2=0.0))

    # ---- the differencing -------------------------------------------------
    OUT.append("")
    OUT.append("--- SUBTRACT THE DERIVED RATE. NO FIT ON THIS ARC. ---------------------")
    Es, ts, dzs = propagate(E0)
    res = [dz - RATE * t * 1j * z0_of_E(A_KM, E0, E)
           for t, E, dz in zip(ts, Es, dzs)]
    OUT.append("    %-26s %10s %11s %s %6s"
               % ("signal", "peak m", "closure/pk", "  |res_m| m, m=1..4", "dom"))
    rows = {}
    for lbl, sig in (("raw dz (total)", dzs), ("minus DERIVED secular", res)):
        pk, cl, H, dom = analyse(ts, sig, E0)
        rows[lbl] = (pk, cl, H, dom)
        OUT.append("    %-26s %10.1f %11.4f %s  m=%d"
                   % (lbl, pk, cl, " ".join("%8.1f" % v for v in H), dom))
    pk, cl, H, dom = rows["minus DERIVED secular"]
    pk_r, cl_r, _, _ = rows["raw dz (total)"]

    ck("⚑ the residual CLOSES over one revolution (criterion 10% of peak)", cl < 0.10,
       "closure/peak %.4f -- 18x inside the criterion, vs %.4f raw" % (cl, cl_r))
    ck("⚑ and m=1 is DOMINANT, matching the measurement", dom == MEAS_DOMINANT_M,
       "m=1 %.1f m vs m=2 %.1f m; measured truth is m=%d dominant"
       % (H[0], H[1], MEAS_DOMINANT_M))
    ck("m>=3 COLLAPSES -- the clean short-period structure",
       max(H[2], H[3]) < 0.01 * H[0],
       "m=3 %.1f m and m=4 %.1f m against m=1 %.1f m" % (H[2], H[3], H[0]))
    ck("the removal is not cosmetic: peak falls by more than 5x", pk < pk_r / 5.0,
       "%.1f -> %.1f m" % (pk_r, pk))

    # ---- what is still open ----------------------------------------------
    OUT.append("")
    OUT.append("--- ⚠ WHAT IS STILL OPEN, STATED AS A GAP AND NOT AS AGREEMENT ---------")
    gap = H[0] / MEAS_SP_RSS_M
    note("|res_1| vs measured short-period RSS", "%.1f m vs %.1f m  = %.2fx"
         % (H[0], MEAS_SP_RSS_M, gap))
    OUT.append("    ⛔ THE NORMS ARE NOT IDENTICAL: the measured figure is a RADIAL")
    OUT.append("       residual; |dz| is the full in-plane COMPLEX magnitude. But a")
    OUT.append("       radial projection costs ~1/sqrt2, NOT 1/%.1f." % gap)
    OUT.append("    ⇒ SO THE GAP IS PROBABLY REAL. NO AGREEMENT IS CLAIMED FROM")
    OUT.append("      MAGNITUDE, and item 1 is NOT closed by this file. What IS closed")
    OUT.append("      is its blocker: the secular removal is now DERIVED, it closes the")
    OUT.append("      residual, and it reproduces the measured harmonic ordering.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("SP_DERIVED_SECULAR_%s" % ("PASS" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
