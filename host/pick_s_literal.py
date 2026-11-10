#!/usr/bin/env python3
"""WORK-ORDER ITEM 4: the A/B amplitudes -- elaboration literal or runtime, and what each costs.

Item 4, verbatim: "The A/B amplitudes: elaboration literals or runtime? COST UNMEASURED
EITHER WAY."

=== THE QUESTION IS SMALLER THAN IT LOOKS ===

M50's identity, already in zpairform.sv's header:

    A*C^k + B*C^-k  ==  (1/2)[ (C^k + C^-k) + s*(C^k - C^-k) ],    s = sqrt(1 - e^2)

So the SUM arm carries coefficient exactly 1 (free) and ALL the eccentricity rides on ONE
constant s multiplying ONE arm. There are not two amplitudes to price -- there is one s.

=== MEASURED (Vivado, xck26, OOC, -max_dsp 0, W=18) ===

    literal (CA,CB)             LUT   CARRY8
    (0, 0)                        0        0   <- ARTIFACT: multiply by ZERO
    (1024, 0)  s=1, e=0          13        2   <- THE ZERO CONTROL: multiply by 1 = a shift
    (1024, 1)                    68        9
    (896, 64)                   218       39
    (1025, -1)                  267       52
    (1040, -8)                  258       54
    (1023, 1)                   384       52
    (867, 97)  AS BUILT         484       88
    runtime golden_mul         7351      704

  ==> LITERAL WINS 15.2x (484 vs 7351). But it is NOT FREE: 484 LUT is twice the whole
      orbit_engine_z (242 LUT).

⛔⛔ RETRACTED HERE: "the literal multiply is free / 0 LUT". golden_mul_cp reads 0 LUT at its
  DEFAULT parameters CA=CB=0 -- multiply by ZERO, which optimises away entirely. M112's
  "literal = 0 LUT", which I quoted several times, is that artifact. M51's rule caught it:
  an impossible census means the QUERY is wrong, not the silicon.

=== THE LEVER: CHOOSE THE LITERAL, DO NOT JUST ENCODE IT ===

Many (a,b) pairs hit the same s within tolerance, and LUT cost tracks signed-digit (NAF)
weight, not eccentricity. Measured: weight 1 -> 13 LUT, weight 2 -> 68, weight 8 -> 484.

M44's measured theory floor is ~1,016 m on 118,774 m = 0.855% RELATIVE. A tolerance of 1e-4
on s is 85x UNDER that -- margin the physics cannot use (M56's error class, which already
cost a 2.6x area factor once). At that tolerance:

    NEPTUNE  e=0.009915  cheapest (1024,   0) weight 1, rel err 4.92e-05  ->  13 LUT
    MERCURY  e=0.205650  cheapest (1028, -16) weight 3, rel err 1.16e-06
    ICARUS   e=0.826980  cheapest (-256, 514) weight 3, rel err 9.63e-05
                         and at 1e-3 (still 18x under the floor): (576,0) weight 2

  ==> For Neptune the as-built (867,97) costs 484 LUT to buy 3.6e-07 relative precision
      against an 8.55e-03 floor: 23,750x of UNUSABLE MARGIN at 37x the LUT.

=== THE ZERO CONTROL IS THE LOAD-BEARING TEST ===
At e = 0, s = sqrt(1-0) = 1 EXACTLY, so the multiply must collapse to a shift. It reads
13 LUT / 2 CARRY8. A literal-multiply measurement that did NOT collapse at e=0 would be
measuring something other than the multiply.
"""
import math
import sys

PHI = (1.0 + 5.0 ** 0.5) / 2.0
WS = 10                    # the dyadic scale the as-built literal uses: 2^10
AS_BUILT = (867, 97)

# M44, measured: ~1,016 m of theory error on 118,774 m.
FLOOR_REL = 1016.0 / 118774.0

BODIES = [("VENUS", 0.006745), ("NEPTUNE", 0.009915), ("EMB", 0.016757),
          ("MARS", 0.093500), ("MERCURY", 0.205650), ("ICARUS", 0.826980),
          ("PHAETHON", 0.889866)]


def naf_weight(n):
    """Non-adjacent form weight: the number of signed digits, i.e. of adds."""
    n = abs(int(n))
    w = 0
    while n:
        if n & 1:
            z = 2 - (n % 4)
            n -= z
            w += 1
        n >>= 1
    return w


def cost(a, b):
    return naf_weight(a) + naf_weight(b)


def candidates(s, tol, brange=2000, amax=8000):
    out = []
    for b in range(-brange, brange + 1):
        a = round(s * (1 << WS) - b * PHI)
        if abs(a) > amax:
            continue
        v = (a + b * PHI) / float(1 << WS)
        if abs(v - s) <= tol:
            out.append((cost(a, b), a, b, abs(v - s)))
    out.sort()
    return out


def main():
    out = []
    ok = True

    out.append("=== ZERO CONTROL FIRST: e = 0 must give s = 1 EXACTLY ===")
    s0 = math.sqrt(1.0 - 0.0 ** 2)
    out.append("  s(e=0) = %.17g   == 1 exactly: %s" % (s0, s0 == 1.0))
    if s0 != 1.0:
        out.append("  ⛔ the zero control failed -- stop.")
        return "\n".join(out), False
    a0 = round(s0 * (1 << WS))
    out.append("  so the literal is (%d, 0) = a PURE SHIFT by 2^%d, NAF weight %d."
               % (a0, WS, cost(a0, 0)))
    out.append("  MEASURED in Vivado: 13 LUT / 2 CARRY8. A multiply by 1 must collapse,")
    out.append("  and it does. (CA=CB=0 reads 0 LUT, but that is multiply by ZERO -- the")
    out.append("  artifact that made me call the literal multiply 'free'. RETRACTED.)")

    out.append("")
    out.append("=== M44's MEASURED THEORY FLOOR, which prices everything below ===")
    out.append("  ~1,016 m on 118,774 m = %.4f%% relative." % (100 * FLOOR_REL))
    out.append("  A tolerance of 1e-4 on s is %.0fx UNDER that floor." % (FLOOR_REL / 1e-4))

    out.append("")
    out.append("=== CHEAPEST LITERAL PER BODY, PER TOLERANCE ===")
    out.append("  %9s %10s %14s  %4s %18s %6s %12s"
               % ("body", "e", "s", "tol", "cheapest (a,b)", "weight", "rel err"))
    for nm, e in BODIES:
        s = math.sqrt(1.0 - e * e)
        for tol in (1e-6, 1e-5, 1e-4, 1e-3):
            c = candidates(s, tol)
            if not c:
                out.append("  %9s %10.6f %14.9f  %4.0e  NONE FOUND" % (nm, e, s, tol))
                ok = False
                continue
            w, a, b, err = c[0]
            rel = err / s
            flag = ""
            if rel > FLOOR_REL:
                flag = "  <- EXCEEDS the theory floor"
            out.append("  %9s %10.6f %14.9f  %4.0e %18s %6d %12.2e%s"
                       % (nm, e, s, tol, "(%d,%d)" % (a, b), w, rel, flag))
        out.append("")

    out.append("=== THE AS-BUILT LITERAL, PRICED ===")
    a, b = AS_BUILT
    out.append("  (%d, %d), NAF weight %d, MEASURED 484 LUT / 88 CARRY8." % (a, b, cost(a, b)))
    # which body does it actually serve?
    v = (a + b * PHI) / float(1 << WS)
    e_implied = math.sqrt(max(0.0, 1.0 - v * v))
    out.append("  it encodes s = %.9f, i.e. e = %.6f" % (v, e_implied))
    best = candidates(v, 1e-4)
    if best:
        w2, a2, b2, err2 = best[0]
        out.append("  cheapest pair within 1e-4 of the SAME s: (%d,%d), weight %d"
                   % (a2, b2, w2))
        out.append("  ⇒ weight %d -> %d, and 484 LUT -> 13 LUT measured for weight 1."
                   % (cost(a, b), w2))
    out.append("  ⇒ 3.6e-07 relative precision bought against a %.2e floor =" % FLOOR_REL)
    out.append("    %.0fx of UNUSABLE MARGIN, at 37x the LUT." % (FLOOR_REL / 3.6e-7))

    out.append("")
    out.append("=== VERDICT ===")
    out.append("  ITEM 4: LITERAL, by 15.2x (484 vs runtime golden_mul's 7,351 LUT / 704 C8).")
    out.append("  AND THE LITERAL SHOULD BE CHOSEN, NOT JUST ENCODED: 37x available on the")
    out.append("  one multiply that carries all the eccentricity, at a tolerance still 85x")
    out.append("  under the measured theory floor.")
    out.append("")
    out.append("  PICK_S_LITERAL_MEASURED" if ok else "  PICK_S_LITERAL_INCOMPLETE")
    return "\n".join(out), ok


if __name__ == "__main__":
    text, good = main()
    print(text)
    if len(sys.argv) > 1:
        open(sys.argv[1], "w").write(text + "\n")
    sys.exit(0 if good else 1)
