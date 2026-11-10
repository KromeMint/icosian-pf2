#!/usr/bin/env python3
"""check_zphys.py -- THE ORACLE for tb_zphys.sv. 100140Z NOV 26.

Reads the ZPHYS lines the RTL simulation printed and compares them, INTEGER TO INTEGER,
against the pair-form numerator computed independently from plate/'s own carrier.

⛔ THE ORACLE IS NOT A SECOND COPY OF THE RTL. The carrier and the tick come from
   plate/plate.py (V, TICK, ANTI, CENTER -- built from the 600-cell), and the amplitude
   uses the Z[phi] product rule written out directly. "A control built from the object
   under test is not a control."
⛔ NEVER FORMS `a + b*phi`. M54: my own print read 0.000e+00 at rung 46 where the true
   value was ~1e-10, because a+b*phi in float catastrophically cancels. Integers only.
⛔ A PLANTED CONTROL IS MANDATORY (--control). If a failing run would print the same thing
   as a passing one, I have a ritual, not a test.

⛔ WHAT THIS CANNOT SEE: s is quantised to ~1e-7 and this oracle uses THE SAME literal, so
   the quantisation error is invisible here BY CONSTRUCTION. Quote that floor from the host
   (density.py best_pair), never from a zero here. And this says NOTHING about DE441.
"""
import os, sys, math

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "plate"))
import plate

# (label, SA, SB, WS) -- must match tb_zphys.sv exactly. s = (SA + SB*phi)/2^WS.
BODIES = [
    ("MERCURY",  692,  811, 11),
    ("VENUS",   1019, -610,  5),
    ("EMB",      642,  236, 10),
    ("MARS",     517, -162,  8),
    ("JUPITER",  827,  121, 10),
    ("CERES",    576,  906, 11),
]
NC = 30


def inv_tick():
    """The tick's inverse permutation, read off TICK rather than re-derived.
    ⚑ M52 measured conj(g5)*q*conj(g6) inverts 120/120 with an identical entry census;
    inverting the permutation is the same statement and cannot drift from it."""
    inv = [0] * plate.N
    for n, t in enumerate(plate.TICK):
        inv[t] = n
    return inv

INV = inv_tick()


def limbs(node):
    """The 8 integer limbs of node index `node`: 4 quaternion components x (a, b).
    ⚑ These ARE the RTL's q[0..7] -- the carrier limbs are the quaternion numerators
    over 2, which is why the RTL never needs a divide here."""
    q = plate.V[node]
    out = []
    for comp in q:
        out.append(comp[0])
        out.append(comp[1])
    return out


def expected(sa, sb, ws):
    """num[0:7] per phase, exactly as zpairform computes it, in Python integers.

      zpair8:        qu = C^k(seed),  qd = C^-k(seed),  sum = qu+qd,  dif = qu-qd
      golden_mul_cp: (x + y*phi)(CA + CB*phi) = (x*CA + y*CB) + (x*CB + y*CA + y*CB)*phi
      zpairform:     num[2i]   = (sum[2i]   << WS) + ya
                     num[2i+1] = (sum[2i+1] << WS) + yb
    """
    rows = []
    up = plate.CENTER
    dn = plate.CENTER
    for k in range(NC):
        qu = limbs(up)
        qd = limbs(dn)
        s8 = [qu[i] + qd[i] for i in range(8)]
        d8 = [qu[i] - qd[i] for i in range(8)]
        num = [0] * 8
        for i in range(4):
            x = d8[2 * i]
            y = d8[2 * i + 1]
            ya = x * sa + y * sb
            yb = x * sb + y * sa + y * sb
            num[2 * i]     = (s8[2 * i]     << ws) + ya
            num[2 * i + 1] = (s8[2 * i + 1] << ws) + yb
        rows.append(num)
        up = plate.TICK[up]
        dn = INV[dn]
    return rows


def parse(path):
    """ZPHYS <body> <phase> <nscale> l0 .. l7

    ⛔ THE EXPONENT IS PART OF THE DATUM. A line without nscale is not a number -- the
    limbs alone cannot be compared to anything, because golden_norm may have halved them.
    """
    got = {}
    with open(path) as f:
        for line in f:
            if not line.startswith("ZPHYS "):
                continue
            p = line.split()
            if len(p) != 12:
                continue
            got[(int(p[1]), int(p[2]))] = (int(p[3]), [int(v) for v in p[4:12]])
    return got


def main():
    if len(sys.argv) < 2:
        print("usage: check_zphys.py <sim.log> [--control]")
        return 2
    path = sys.argv[1]
    control = "--control" in sys.argv

    got = parse(path)
    if not got:
        print("ZPHYS_CHECK NOT MEASURED -- no ZPHYS lines found in " + path)
        return 2

    print("=" * 92)
    print("RTL PAIR FORM vs HOST ORACLE -- INTEGER EXACT, six real eccentricities")
    print("⚑ golden_norm IS WIRED. The check is VALUE INVARIANCE:")
    print("    raw == num << ((WS+1) - nscale)   exactly, in integers.")
    print("  The limbs alone are NOT comparable -- the exponent is half the number.")
    if control:
        print("⚑ PLANTED CONTROL ACTIVE: every SA perturbed by +1. The mismatch count MUST")
        print("  become large. A control that cannot fail is not a control.")
    print("=" * 92)
    print(f"  {'body':>9} {'SA':>6} {'SB':>6} {'WS':>4} {'checked':>9} {'mismatch':>9}  first disagreement")

    total = 0
    bad = 0
    for b, (label, sa, sb, ws) in enumerate(BODIES):
        if control:
            sa = sa + 1
        exp = expected(sa, sb, ws)
        n = 0
        m = 0
        first = ""
        for k in range(NC):
            if (b, k) not in got:
                continue
            # ⛔ NOT `limbs` -- that is the module-level FUNCTION expected() calls, and
            #   shadowing it here would TypeError on the next body. Caught before running.
            nsc, lb = got[(b, k)]
            # ⚑ VALUE INVARIANCE, golden_norm's own promise, as an exact integer identity:
            #   raw == num << ((WS+1) - nscale).  No tolerance, nothing to tune.
            d_steps = (ws + 1) - nsc
            if d_steps < 0:
                m += 8
                if not first:
                    first = f"k={k} nscale={nsc} EXCEEDS WS+1={ws+1} -- exponent went UP"
                n += 8
                continue
            for i in range(8):
                n += 1
                if (lb[i] << d_steps) != exp[k][i]:
                    m += 1
                    if not first:
                        first = (f"k={k} limb={i} nscale={nsc} "
                                 f"rtl={lb[i]}<<{d_steps}={lb[i] << d_steps} "
                                 f"host_raw={exp[k][i]}")
        total += n
        bad += m
        print(f"  {label:>9} {sa:>6} {sb:>6} {ws:>4} {n:>9} {m:>9}  {first}")

    print("-" * 92)
    print(f"  TOTAL {total} integer comparisons, {bad} mismatches")
    if control:
        ok = bad > 0
        print(("  [PASS] " if ok else "  [FAIL] ")
              + "the planted control FIRES"
              + f" ({bad} of {total} disagree)")
        print("ZPHYS_CHECK " + ("CONTROL_ALIVE" if ok else "CONTROL_DEAD"))
        return 0 if ok else 1

    ok = (bad == 0 and total == len(BODIES) * NC * 8)
    print(("  [PASS] " if ok else "  [FAIL] ")
          + f"RTL == host oracle, bit-exact, over all {len(BODIES)} bodies")
    print()
    print("  ⛔ WHAT THIS DOES NOT SAY: s is quantised to ~1e-7 and this oracle uses the")
    print("    SAME literal, so the quantisation error is invisible here BY CONSTRUCTION.")
    print("    Quote that floor from the host. And this says NOTHING about DE441 -- the")
    print("    chain is two separate measurements and must be reported as two.")
    print("ZPHYS_CHECK " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
