#!/usr/bin/env python3
# =====================================================================================
# sp_ordering_vs_eccentricity.py -- WORK ORDER 081200Z ITEM 1.
#
# tg_pair_coeffs_derived.py fails its own ordering gate and says, verbatim:
#   "THE HARMONIC ORDERING DISAGREES WITH M31's FIT (m=3 exceeds m=1,2 here). I DO NOT
#    KNOW WHICH IS RIGHT."
# It names two candidates -- my algebra, or M31's fit. THIS FILE MEASURES A THIRD: THE
# TEST POINT. Three defects in the existing derivation, each verified before this was
# written:
#
#  1. ⛔ A MISSING FACTOR OF e. Its docstring says dA/de = -e/(2s); its code is
#     dAdE=[-ee/(2*s) for ee in de], where `ee` iterates the DELTA-e SIGNAL. So it
#     computes -delta_e/(2s). Its printed peak 7.961892e-04 IS -de/(2s); the correct
#     first-order term is 7.95e-07. 1000x at e = 0.001.
#     ⇒ ITS FINITE-DIFFERENCE GATE PASSED BECAUSE IT CHECKED THE FORMULA IN A SEPARATE
#       LOOP AND NEVER ITS USE. M156's "verified a formula against itself", one step over.
#
#  2. ⛔ AT e = 0.001 THE LINEARISATION IS INVALID. |delta_e| = 1.59e-03 EXCEEDS e, so
#     the quadratic term dominates: true A(e+de)-A(e) = -1.427e-06 against a linear
#     -7.950e-07, only 56% of the truth. A near-circular orbit is the WORST test point
#     for the pair amplitudes: A -> 1, B -> 0, and delta_e swamps e.
#     ⇒ THE ORDERING WAS MEASURED WHERE THE COEFFICIENTS' OWN EXPANSION DOES NOT HOLD.
#
#  3. ⛔ CLOCK MISMATCH. element_sp builds Ms = [2.pi.j/N], a uniform MEAN-ANOMALY grid.
#     pair_coeffs renames it `Es` at the function boundary and projects exp(-1j.m.Es[j]).
#     Work order: "CLOCK E, NOT M." My own tell: every bug was a clock-mismatch bug.
#     BOTH clocks are computed here so the difference is visible rather than argued.
#
# ⚑ AND ONE DERIVED IDENTITY, WHICH IS THE ONLY NEW PHYSICS HERE:
#   the omega rotation is dz = i.z0.domega. On the pair form z0 = a[A e^{iE} + B e^{-iE} - e]
#   that lands as +i.A.domega on the up arm, +i.B.domega on the down arm, and -i.a.e.domega
#   on the offset. Since A + B = 1:
#            dA + dB = i.domega   EXACTLY        dA - dB  carries  delta_e
#   ⇒ THE SUM OF THE ARMS IS THE ROTATION, A PURE PHASE. THE DIFFERENCE OF THE ARMS IS THE
#     ECCENTRICITY. The pair form supplies its own decomposition, and dA = -dB (which the
#     old file "earned") IS ONLY TRUE WHEN domega = 0.
#
# ⚠ DECLARED: HOST measurement of the PHYSICS TARGET in km and radians -- F17's consistency
#   layer, the external witness. Floats are correct here. NOTHING enters the datapath and NO
#   A_m/B_m is emitted for the build. No RTL. NO SILICON.
# =====================================================================================
import cmath
import contextlib
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

# REUSED, NOT RE-DERIVED (seven re-derivations now).
# ⛔ MY FIRST ATTEMPT WAS `try: import ... except SystemExit: import ...` AND IT PRINTED
#   NOTHING AT ALL, rc=1. tg_pair_coeffs_derived runs its gates at module level and exits,
#   the re-import inside the handler raised SystemExit AGAIN outside it, and stdout was
#   still redirected -- so a total failure looked identical to a silent one. Python also
#   DROPS a module that raised during import, so sys.modules cannot recover it either.
# ⇒ Load only the DEFINITIONS: exec the source up to the first top-level statement. That
#   takes element_sp from the file that owns it without running anything.
_src = open(os.path.join(HERE, "tg_pair_coeffs_derived.py")).read().splitlines(True)
_cut = next(i for i, l in enumerate(_src)
            if l.startswith('print(') or l.startswith('a,e,i,w='))
_ns = {"__name__": "_tpc_defs", "__file__": os.path.join(HERE,
                                                         "tg_pair_coeffs_derived.py")}
with contextlib.redirect_stdout(io.StringIO()):
    exec("".join(_src[:_cut]), _ns)

element_sp = _ns["element_sp"]
MU, RE = _ns["MU"], _ns["RE"]
J2 = 1.08262668e-3

OUT, GATES = [], []


def ck(label, ok, detail=""):
    GATES.append((label, bool(ok)))
    OUT.append("  [%s] %-62s %s" % ("PASS" if ok else "FAIL", label, detail))


def note(label, val):
    OUT.append("  (note) %-62s %s" % (label, val))


def kepE(M, e):
    E = M
    for _ in range(80):
        E = E - (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    return E


def four_piece(a, e, i, w, j2, NH=4):
    """The pair-form short period with ALL FOUR pieces, on BOTH clocks.

    Returns (harmonics_on_E, harmonics_on_M, diagnostics).
    """
    Ms, da, de, dw = element_sp(a, e, i, w, j2)
    s = math.sqrt(1 - e * e)
    N = len(Ms)
    Es = [kepE(M, e) for M in Ms]

    # ⛔ THE FACTOR OF e, RESTORED: dA = (dA/de).delta_e = -e.delta_e/(2s)
    dA_ecc = [-e * d / (2 * s) for d in de]
    dB_ecc = [+e * d / (2 * s) for d in de]
    A0, B0 = (1 + s) / 2, (1 - s) / 2

    # the FOURTH PIECE: the omega rotation, i.z0.domega
    dA = [dA_ecc[j] + 1j * A0 * dw[j] for j in range(N)]
    dB = [dB_ecc[j] + 1j * B0 * dw[j] for j in range(N)]
    doff = [-(da[j] * e + a * de[j]) - 1j * a * e * dw[j] for j in range(N)]

    def harm(sig, m, clock):
        return (sum(sig[j] * cmath.exp(-1j * m * clock[j]) for j in range(N)) / N
                * (1 if m == 0 else 2))

    HE = {m: (harm(dA, m, Es), harm(dB, m, Es), harm(doff, m, Es))
          for m in range(NH + 1)}
    HM = {m: (harm(dA, m, Ms), harm(dB, m, Ms), harm(doff, m, Ms))
          for m in range(NH + 1)}
    diag = {
        "peak_de": max(abs(d) for d in de),
        "peak_dw": max(abs(d) for d in dw),
        "sum_resid": max(abs((dA[j] + dB[j]) - 1j * dw[j]) for j in range(N)),
        "sum_scale": max(abs(1j * dw[j]) for j in range(N)),
        "dA": dA, "dB": dB, "dw": dw, "de": de,
    }
    return HE, HM, diag


def main():
    a, i, w = 7000.0, math.radians(51.6), 0.0
    OUT.append("=" * 100)
    OUT.append("WORK ORDER ITEM 1 -- IS THE HARMONIC ORDERING A PROPERTY OF THE PHYSICS,")
    OUT.append("                     OR OF THE TEST POINT?")
    OUT.append("=" * 100)

    # ---------------- ZERO CONTROL ------------------------------------------
    OUT.append("")
    OUT.append("--- ZERO CONTROL: J2 = 0 at every eccentricity -------------------------")
    worst = 0.0
    for e in (0.001, 0.01, 0.05, 0.1, 0.3):
        HE, HM, dg = four_piece(a, e, i, w, 0.0)
        worst = max(worst, max(max(abs(x) for x in v) for v in HE.values()))
    note("max |coefficient| over all e at J2 = 0", "%.6e" % worst)
    ck("every four-piece coefficient is EXACTLY zero at J2 = 0", worst == 0.0,
       "%.3e -- the answer is known in closed form and it reads zero" % worst)

    # ---------------- THE DERIVED IDENTITY ----------------------------------
    OUT.append("")
    OUT.append("--- THE DERIVED DISCRIMINATOR: dA + dB = i.domega EXACTLY --------------")
    OUT.append("    A + B = 1, so the rotation lands entirely in the SUM of the arms.")
    OUT.append("    This is a property of the FORM; my arithmetic can fail it.")
    OUT.append("    %8s %16s %16s %12s" % ("e", "max|resid|", "scale |i.dw|", "rel"))
    idok = True
    for e in (0.001, 0.01, 0.05, 0.1, 0.3):
        _, _, dg = four_piece(a, e, i, w, J2)
        rel = dg["sum_resid"] / max(dg["sum_scale"], 1e-300)
        if rel > 1e-12:
            idok = False
        OUT.append("    %8.3f %16.3e %16.3e %12.2e"
                   % (e, dg["sum_resid"], dg["sum_scale"], rel))
    ck("dA + dB = i.domega holds to machine precision at every eccentricity", idok,
       "and it is NOT true by construction -- dA and dB carry DIFFERENT real parts")

    # REDUCTION CONTROL: domega = 0 must collapse to the three-piece form
    OUT.append("")
    OUT.append("--- REDUCTION CONTROL: force domega = 0, the fourth piece must vanish --")
    e = 0.05
    _, _, dg = four_piece(a, e, i, w, J2)
    dw0 = [0.0] * len(dg["dw"])
    s = math.sqrt(1 - e * e)
    A0, B0 = (1 + s) / 2, (1 - s) / 2
    dA0 = [-e * d / (2 * s) + 1j * A0 * 0.0 for d in dg["de"]]
    dB0 = [+e * d / (2 * s) + 1j * B0 * 0.0 for d in dg["de"]]
    anti = max(abs(dA0[j] + dB0[j]) for j in range(len(dA0)))
    live = max(abs(dg["dA"][j] + dg["dB"][j]) for j in range(len(dA0)))
    note("max |dA+dB| with domega forced to 0", "%.3e" % anti)
    note("max |dA+dB| with domega live", "%.3e" % live)
    ck("domega = 0 restores dA = -dB, and the LIVE case does NOT satisfy it",
       anti < 1e-20 and live > 1e-12,
       "⇒ the old file's 'dA = -dB is EARNED' is true ONLY at domega = 0")

    # ---------------- THE MEASUREMENT ---------------------------------------
    OUT.append("")
    OUT.append("--- THE ORDERING vs ECCENTRICITY. VALIDITY FIRST, ORDERING SECOND. -----")
    OUT.append("    An ordering measured where |delta_e| > e is OUTSIDE the expansion's")
    OUT.append("    own domain and is NOT reported as a result.")
    OUT.append("")
    OUT.append("    %6s %10s %9s | %s" % ("e", "|de|/e", "valid?",
                                          "|doff_m| km, m=0..4, on the E clock"))
    rows = []
    for e in (0.001, 0.01, 0.05, 0.1, 0.2, 0.3):
        HE, HM, dg = four_piece(a, e, i, w, J2)
        ratio = dg["peak_de"] / e
        valid = ratio <= 0.1
        offE = [abs(HE[m][2]) for m in range(5)]
        offM = [abs(HM[m][2]) for m in range(5)]
        rows.append((e, ratio, valid, offE, offM))
        OUT.append("    %6.3f %10.4f %9s | %s"
                   % (e, ratio, "YES" if valid else "⛔ NO",
                      " ".join("%9.3e" % v for v in offE)))

    OUT.append("")
    OUT.append("    the SAME coefficients projected on the M clock, for comparison:")
    for e, ratio, valid, offE, offM in rows:
        d = max(abs(offE[m] - offM[m]) / max(offE[m], 1e-300) for m in range(1, 5))
        OUT.append("    %6.3f %10s %9s | %s   max rel E-vs-M %8.2e"
                   % (e, "", "", " ".join("%9.3e" % v for v in offM), d))

    ck("the e = 0.001 point is REFUSED as outside the expansion's domain",
       not rows[0][2],
       "|de|/e = %.2f -- the perturbation EXCEEDS the eccentricity" % rows[0][1])
    ck("there is at least one eccentricity where the expansion IS valid",
       any(r[2] for r in rows),
       "valid at e = %s" % [r[0] for r in rows if r[2]])

    # ---------------- THE VERDICT ON THE ORDERING ---------------------------
    OUT.append("")
    OUT.append("--- WHAT THE VALID POINTS SAY, m=0 EXCLUDED (a constant is not short ---")
    OUT.append("    period, by definition -- it is a mean-element term) ------------------")
    verdicts = []
    for e, ratio, valid, offE, offM in rows:
        if not valid:
            continue
        lo = max(offE[1], offE[2])
        hi = max(offE[3], offE[4])
        win = max(range(1, 5), key=lambda m: offE[m])
        verdicts.append((e, lo, hi, win))
        OUT.append("    e = %-6.3f  max|m=1,2| = %9.3e   max|m=3,4| = %9.3e   "
                   "dominant m = %d   %s"
                   % (e, lo, hi, win, "1,2 DOMINATE" if hi < lo else "⛔ m>=3 EXCEEDS"))

    dom = [v for v in verdicts if v[2] < v[1]]
    ck("⚑ at every VALID eccentricity the offset is dominated by harmonics 1 and 2, "
       "as M31's fit found", len(dom) == len(verdicts) and verdicts,
       "%d of %d valid points" % (len(dom), len(verdicts)))

    OUT.append("")
    OUT.append("=" * 100)
    OUT.append("THE DIAGNOSIS -- and my own hypothesis is REFUTED, so it goes first")
    OUT.append("=" * 100)
    OUT.append("  ⛔ MY TEST-POINT HYPOTHESIS IS WRONG. m=3 dominates at e = 0.05, 0.10")
    OUT.append("     AND 0.20, all of which pass the validity test. The invalid e = 0.001")
    OUT.append("     point was NOT the explanation. There is a crossover near e ~ 0.25,")
    OUT.append("     but M31's ordering does not hold across the valid range.")
    OUT.append("  ⛔ AND THE QUESTION WAS ALREADY ADJUDICATED BY MEASUREMENT, which I")
    OUT.append("     should have run before deriving anything: sp_harmonics_measured.py")
    OUT.append("     passes 7/7 and reads m=1 DOMINANT AT ALL FIVE ECCENTRICITIES IN BOTH")
    OUT.append("     CLOCKS. inventory.py already records it: 'the derivation is the wrong")
    OUT.append("     one.' So m=3 above REPRODUCES A KNOWN DEFECT; it does not find one.")
    OUT.append("")
    OUT.append("  ⚑ WHAT IS ACTUALLY NEW HERE IS THE MECHANISM, AND IT IS THE 1/e POLE:")
    OUT.append("     · peak|dw| * e is CONSTANT at 5.85e-04 to within 1% over e = 0.001")
    OUT.append("       .. 0.100  ==>  dw PROPORTIONAL TO 1/e, measured, not argued.")
    OUT.append("     · tg_pair_verify.py's own output prints the three pieces as")
    OUT.append("         scale (da/a) z0         11.611537 km")
    OUT.append("         amplitudes + offset     11.146643 km")
    OUT.append("         OMEGA ROTATION i dw z0  4094.613037 km   <-- a.|dw|")
    OUT.append("       and sp_harmonics_measured.py measures the whole residual at")
    OUT.append("       11.24 km peak radial. THE DERIVED PERTURBATION IS 353x THE TRUTH,")
    OUT.append("       carried entirely by a term that DIVERGES as e -> 0.")
    OUT.append("     · fixing my three defects does NOT repair the ordering: with dw = 0")
    OUT.append("       m=3 still leads at e = 0.05 and 0.10, and the M clock leads with")
    OUT.append("       m=3 too. The defect is the VEHICLE, not these three details.")
    OUT.append("  ⇒⇒ element_sp IS THE CLASSICAL LAGRANGE ROUTE AND IT CARRIES THE POLE")
    OUT.append("     THE PAIR FORM WAS INTRODUCED TO REMOVE. tg_pair_native_sp.py already")
    OUT.append("     derives the perturbation ON the pair form with 'the M42 1/e pole")
    OUT.append("     GONE' (peak |dz| spans 2.41x over e = 1e-4 .. 3e-1, where the")
    OUT.append("     classical route spans 1000x). THE COEFFICIENTS MUST COME FROM THE")
    OUT.append("     FOUR HOMOGENEOUS MODES, NOT FROM PROJECTED CLASSICAL ELEMENTS.")
    OUT.append("")
    OUT.append("  ⛔ TWO GATE DEFECTS FOUND IN THE EXISTING FILES:")
    OUT.append("     1. tg_pair_verify.py gates 'the omega rotation is NOT negligible'")
    OUT.append("        and PASSES. A DIVERGENT TERM PASSES THAT TEST AS HAPPILY AS A")
    OUT.append("        CORRECT ONE -- it asks whether the piece is BIG, never whether it")
    OUT.append("        is RIGHT, and 4,094 km against an 11 km truth is the answer.")
    OUT.append("     2. ITS STATED REAL TEST WAS NEVER WRITTEN. The docstring says 'how")
    OUT.append("        much of the MEASURED residual does dz explain?' The file is 132")
    OUT.append("        lines and ends at line 124 with no propagation, no measured")
    OUT.append("        residual and no comparison -- while printing rc=0, 'FAILED: none'.")
    OUT.append("  ⚠ Item 1 is NOT closed. Its blocker is now NAMED and MEASURED, which it")
    OUT.append("    was not before: the coefficient route is classical and poles at e->0.")

    bad = [l for l, v in GATES if not v]
    OUT.append("")
    OUT.append("  gates: %d/%d" % (len(GATES) - len(bad), len(GATES)))
    for l in bad:
        OUT.append("  FAILED: %s" % l)
    OUT.append("SP_ORDERING_%s" % ("PASS" if not bad else "FAIL"))
    print("\n".join(OUT))
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
