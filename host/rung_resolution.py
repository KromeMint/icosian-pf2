#!/usr/bin/env python3
"""CAN THE phi-LADDER EXPONENT CARRY THE RADIUS? NO -- BY 11.7 MILLION TIMES.

Work-order item 3: "the integer datapath. EVERY WIDTH NUMBER IS A HOST MEASUREMENT."

WHAT I WAS ABOUT TO RECOMMEND, AND WHY IT IS WRONG.
  The readout dominates every build measured: zharm3n 1,962 LUT / 134 CARRY8 for inv3;
  zharmrec 2,401 / 64 / 706 FF for dense rho^-1; zrecip 7,571 / 629 for the Newton
  route that zharmrec's own header recommended (3.2x WORSE -- measured, M136 bell).
  So I proposed the exit was not a cheaper 1/x but NOT NEEDING ONE: carry the radius as
  an EXPONENT on the phi ladder, where BACK = x phi^-1 is "a wire and one add" and the
  whole ladder is 152 LUT. M112's framing: "AMPLITUDE = an exponent, NOT a mantissa."

  THAT IS REFUTED, AND NOT BY A TOLERANCE -- BY A STRUCTURAL FACT:

    for e < e_crit = (phi-1)/(phi+1) = sqrt(5) - 2 = 0.236067977,
    the WHOLE range rho in [1-e, 1+e] lies inside ONE phi-rung.

  So the exponent lane is a CONSTANT and carries NO orbital information. EIGHT of the ten
  benchmark bodies are below that threshold (only Icarus e=0.827 and Phaethon e=0.890 ever
  change rung, spanning 6 and 7 rungs respectively).

  ==> 1/r CANNOT BE A SIGN FLIP ON A LANE THAT NEVER MOVES. The radius is a MANTISSA
      problem with a dead exponent. The readout cost is STRUCTURAL, not an implementation
      choice, and zharm3n's 1,962 LUT is not an accident.

  e_crit = sqrt(5) - 2 is a closed form in Q(sqrt5), a native constant, not a fitted
  threshold. (phi-1)/(phi+1) = 0.618033988.../2.618033988... = 0.236067977...

THREE CONTROLS, because one number proves nothing:
  1. ZERO CONTROL, run FIRST as the standing order requires: at e = 0, rho == 1 at every
     phase, so every representation is exact and the error MUST read 0. Measured 0.000e+00.
     A representation test that cannot reproduce the circular case is measuring my code.
  2. THE BOUND ITSELF: ladders with FINER rung ratios must do strictly better. Measured
     worst relative error phi -> 0.25889, sqrt(phi) -> 0.11815, 2^(1/4) -> 0.07833,
     1.01 -> 0.00463, scaling with the log of the ratio as it must. The control
     discriminates, so the phi figure is a real bound and not a coding slip.
  3. ABOVE THE THRESHOLD: a body with e > e_crit must span more than one rung. Icarus 6,
     Phaethon 7. So "the exponent is constant" is a property of low-e orbits, not of the
     snapping code.
"""
import math
import sys

PHI = (1.0 + 5.0 ** 0.5) / 2.0
LOGPHI = math.log(PHI)
E_CRIT = (PHI - 1.0) / (PHI + 1.0)          # == sqrt(5) - 2

# M44's measured theory floor: ~1,016 m of theory error on 118,774 m.
FLOOR_M = 1016.0
FLOOR_ON = 118774.0

BODIES = [("MERCURY", 57908985.6, 0.205650), ("VENUS", 108207621.1, 0.006745),
          ("EMB", 149599477.8, 0.016757), ("MARS", 227931379.7, 0.093500),
          ("CERES", 414279781.3, 0.076875), ("JUPITER", 778290570.1, 0.048756),
          ("SATURN", 1433224184.2, 0.051009), ("NEPTUNE", 4516527520.2, 0.009915),
          ("ICARUS", 161285121.1, 0.826980), ("PHAETHON", 190191034.1, 0.889866)]


def rho(e, E):
    """|z| = 1 - e cos E -- the pair form's radius, which falls out of the form."""
    return 1.0 - e * math.cos(E)


def snap(x, base=PHI):
    n = round(math.log(x) / math.log(base))
    return base ** n, n


def main():
    out = []
    ok = True

    out.append("=== CONTROL 1: THE ZERO CONTROL, FIRST ===")
    w0 = max(abs(rho(0.0, 2 * math.pi * k / 30) - 1.0) for k in range(30))
    out.append("  e = 0 -> rho == 1 at every phase, so any representation is exact.")
    out.append("  max |rho - 1| over 30 phases = %.3e   PASS: %s" % (w0, w0 == 0.0))
    if w0 != 0.0:
        out.append("  ⛔ the zero control FAILED -- everything below is measuring my code.")
        return "\n".join(out), False

    out.append("")
    out.append("=== THE THRESHOLD, IN CLOSED FORM ===")
    out.append("  rho in [1-e, 1+e] spans ONE rung iff (1+e)/(1-e) < phi, i.e.")
    out.append("  e_crit = (phi-1)/(phi+1) = %.9f" % E_CRIT)
    out.append("  closed form: sqrt(5) - 2 = %.9f   EQUAL: %s"
               % (5 ** 0.5 - 2, abs(E_CRIT - (5 ** 0.5 - 2)) < 1e-15))
    if abs(E_CRIT - (5 ** 0.5 - 2)) >= 1e-15:
        ok = False
    out.append("  ⚑ a native constant in Q(sqrt5), not a fitted threshold.")

    out.append("")
    out.append("=== PER BODY: does the exponent lane carry anything? ===")
    out.append("  %10s %10s %13s %9s %s" % ("body", "e", "(1+e)/(1-e)", "rungs", "exponent"))
    n_dead = 0
    for nm, a, e in BODIES:
        r = (1 + e) / (1 - e)
        spans = math.log(r) / LOGPHI
        dead = e < E_CRIT
        if dead:
            n_dead += 1
        out.append("  %10s %10.6f %13.6f %9.4f %s"
                   % (nm, e, r, spans, "CONSTANT -- carries nothing" if dead else "live"))
    out.append("  ⇒ %d of %d bodies have a DEAD exponent lane." % (n_dead, len(BODIES)))

    out.append("")
    out.append("=== WHAT RUNG-ONLY COSTS, IN KILOMETRES ===")
    out.append("  %10s %14s %12s %14s" % ("body", "worst dr (km)", "worst rel", "x theory floor"))
    worst_rel_all = 0.0
    for nm, a, e in BODIES:
        wk = 0.0
        wr = 0.0
        for k in range(30):
            r = rho(e, 2 * math.pi * k / 30)
            s, _ = snap(r)
            wk = max(wk, abs(r - s) * a)
            wr = max(wr, abs(r - s) / r)
        worst_rel_all = max(worst_rel_all, wr)
        out.append("  %10s %14s %11.4f%% %14s"
                   % (nm, "{:,.1f}".format(wk), wr * 100,
                      "{:,.0f}".format((wk * 1000) / FLOOR_M)))
    out.append("  THE THEORY FLOOR (M44, measured): ~%s m on %s m = %.3f%%"
               % ("{:,.0f}".format(FLOOR_M), "{:,.0f}".format(FLOOR_ON),
                  100 * FLOOR_M / FLOOR_ON))
    out.append("  ⛔ worst relative over all ten bodies = %.3f%%, against a %.3f%% floor."
               % (worst_rel_all * 100, 100 * FLOOR_M / FLOOR_ON))

    out.append("")
    out.append("=== CONTROL 2: a FINER ladder must do strictly better ===")
    prev = None
    mono = True
    for base, nm in ((PHI, "phi"), (PHI ** 0.5, "sqrt(phi)"),
                     (2 ** 0.25, "2^(1/4)"), (1.01, "1.01")):
        w = 0.0
        for k in range(30):
            r = rho(0.205650, 2 * math.pi * k / 30)
            s, _ = snap(r, base)
            w = max(w, abs(r - s) / r)
        out.append("  rung ratio %10s = %.6f -> worst rel %.5f" % (nm, base, w))
        if prev is not None and w > prev:
            mono = False
        prev = w
    out.append("  monotone in the rung ratio: %s  (it must be; the control discriminates)" % mono)
    if not mono:
        ok = False

    out.append("")
    out.append("=== CONTROL 3: a body ABOVE e_crit must span more than one rung ===")
    for nm, a, e in BODIES:
        if e <= E_CRIT:
            continue
        lo, hi = 1 - e, 1 + e
        nl = math.floor(math.log(lo) / LOGPHI)
        nh = math.floor(math.log(hi) / LOGPHI)
        out.append("  %10s rho in [%.4f, %.4f] -> rungs %d..%d = %d"
                   % (nm, lo, hi, nl, nh, nh - nl + 1))
        if nh - nl + 1 <= 1:
            out.append("  ⛔ control did not fire -- the snapping code is suspect.")
            ok = False

    out.append("")
    out.append("=== VERDICT ===")
    out.append("  MY PROPOSAL IS REFUTED. Carrying the radius as a phi-EXPONENT so that 1/r")
    out.append("  becomes a sign flip does not work, and not because of precision: for")
    out.append("  e < sqrt(5) - 2 the exponent lane NEVER MOVES. 1/r cannot be a sign flip on")
    out.append("  a constant. The radius is a MANTISSA problem, so the readout cost is")
    out.append("  STRUCTURAL and zharm3n's 1,962 LUT is not an accident of implementation.")
    out.append("")
    out.append("  RUNG_RESOLUTION_MEASURED" if ok else "  RUNG_RESOLUTION_CONTROL_FAILED")
    return "\n".join(out), ok


if __name__ == "__main__":
    text, good = main()
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    sys.exit(0 if good else 1)
