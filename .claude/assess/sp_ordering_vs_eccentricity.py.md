# ASSESSMENT -- host/sp_ordering_vs_eccentricity.py  (NEW)
`110829Z NOV 26` - HAILO, under CO order 092255Z. Work order 081200Z **ITEM 1**.
Target repo: `~/icosian-pf2`, branch `pf2/levels`.

## WHAT IS OPEN AND WHY THIS FILE
`tg_pair_coeffs_derived.py` completes the derivation with zero free parameters and then FAILS
its own ordering gate, saying verbatim: *"THE HARMONIC ORDERING DISAGREES WITH M31's FIT (m=3
exceeds m=1,2 here). I DO NOT KNOW WHICH IS RIGHT."* It offers two candidates -- my algebra, or
M31's fit. **THIS FILE MEASURES A THIRD: THE TEST POINT.**

## THREE DEFECTS FOUND IN THE EXISTING DERIVATION, EACH VERIFIED BEFORE THIS FILE WAS WRITTEN
1. ⛔ **A MISSING FACTOR OF `e`.** The docstring states `dA/de = -e/(2s)`; the code is
   `dAdE=[-ee/(2*s) for ee in de]` where `ee` iterates the DELTA-e SIGNAL, so it computes
   `-delta_e/(2s)`. Confirmed numerically: the printed peak `7.961892e-04` IS `-de/(2s)`, and
   the correct first-order term is `7.95e-07` -- **1000x at e = 0.001.**
   ⇒ **ITS FINITE-DIFFERENCE GATE PASSED BECAUSE IT VERIFIED THE FORMULA IN A SEPARATE LOOP AND
     NEVER ITS USE.** That is M156's "verified a formula against itself" one step over, and it is
     why this file checks the APPLIED signal rather than the symbol.
2. ⛔ **AT e = 0.001 THE LINEARISATION IS INVALID.** `|delta_e| = 1.59e-03` EXCEEDS `e = 0.001`,
   so the quadratic term dominates: true `A(e+de)-A(e) = -1.427e-06` vs linear `-7.950e-07`,
   **only 56% of the truth.** The existing file's own header flags "an eccentricity perturbation
   200x the eccentricity" and adds a MAGNITUDE gate -- which cannot see that the EXPANSION has
   failed.
   ⇒ A near-circular orbit is the worst possible test point for the pair amplitudes, because
     `A -> 1`, `B -> 0` and `delta_e` swamps `e`. **THE ORDERING WAS MEASURED WHERE THE
     COEFFICIENTS' OWN EXPANSION DOES NOT HOLD.**
3. ⛔ **CLOCK MISMATCH.** `element_sp` builds `Ms=[2*pi*j/N ...]`, a uniform MEAN-ANOMALY grid,
   and `pair_coeffs` renames it `Es` at the function boundary and projects `exp(-1j*m*Es[j])`.
   Work order: **"CLOCK E, NOT M -- Kepler's equation is a consequence of choosing the wrong
   clock."** My own tell: *"every bug was a CLOCK-MISMATCH bug."* Both clocks are computed here
   so the difference is VISIBLE rather than argued.

## NATIVITY:
⚠ **DECLARED: this is a HOST measurement of the PHYSICS TARGET in km and radians** -- the
  external witness the native form is checked against, F17's consistency layer, which the STRUCK
  item 2 says IS the architecture. Floats are correct here. **NOTHING from this file enters the
  datapath and NO A_m/B_m is emitted for the build.** 0 DSP is irrelevant; no RTL is touched, so
  the adds-and-shifts question does not apply to this file and I am not claiming it does.
⚑ The one genuinely native thing it adds is a DERIVED IDENTITY, not a number:
  `dz_omega = i.z0.domega` expands on the pair form to give **`dA + dB = i.domega` EXACTLY**
  (since `A+B=1`), while `dA - dB` carries `delta_e`. **THE SUM OF THE ARMS IS THE ROTATION, A
  PURE PHASE; THE DIFFERENCE OF THE ARMS IS THE ECCENTRICITY.** The pair form supplies its own
  decomposition again, and this is a check my arithmetic can fail.

## NECESSITY:
grepped first (seven re-derivations now). `tg_pair_coeffs_derived.py` (the derivation),
`sp_harmonics_measured.py` (the measurement), `tg_pair_shortperiod_native.py` (the four
homogeneous modes) all exist and are **REUSED -- `element_sp` is IMPORTED, not re-derived.**
What does not exist: the ordering measured ACROSS eccentricity with the factor corrected, on the
E clock, with the fourth piece included.

## LINEAR:
n/a -- a host quadrature over one revolution, not a carrier walk. No counter stands in for an
exponent, nothing chains powers, and no result here is accumulated into the datapath.

## CONTAMINATION:
⛔ **ZERO CONTROL:** J2 = 0 must give identically zero coefficients at EVERY eccentricity.
⛔ **VALIDITY CONTROL, AND IT IS THE POINT:** report `|delta_e|/e` at each eccentricity and
  **REFUSE TO REPORT AN ORDERING WHERE IT EXCEEDS 0.1.** A number from outside the expansion's
  domain is not a result, and quoting one is what produced the open disagreement.
⛔ **REDUCTION CONTROL:** forcing `domega = 0` must collapse the four-piece form back onto the
  three-piece one, and `dA + dB` must go to 0. If it does not, my fourth piece is wrong.
⛔ **NO FITTING.** Nothing is adjusted to match M31 or any remembered figure. If the ordering
  disagrees at every valid eccentricity, THAT is the reported result and it gets reported first.
⛔ No `2>/dev/null` (order 071430Z); `sys.exit` wired to the gate list. No fitted coefficient is
  emitted, no name stands in for a place, and no table is produced.

## TAPPABILITY:
One row per eccentricity: `|delta_e|/e`, the validity verdict, `|doff_m|` for m = 0..4 on BOTH
clocks, and the winning harmonic. Plus the `dA + dB = i.domega` residual and one
`SP_ORDERING_*` token wired to rc, so a later question can reach every intermediate.

**VERDICT: WRITE. It attacks the one thing standing between item 1 and closure, it reuses the
existing derivation rather than rebuilding it, and its primary job is to refuse to report an
ordering measured outside the expansion's own domain.**

---
## OUTCOME, appended after the run (the assessment above is the PRE-WORK record and stands)
⛔ **THE HYPOTHESIS IN THIS ASSESSMENT IS REFUTED.** m=3 dominates at e = 0.05, 0.10 AND 0.20,
all of which pass the validity test. The test point was NOT the explanation. 5/6 gates, rc=1;
the failing gate is left DELIBERATELY RED.
⛔ **AND IT WAS ALREADY ADJUDICATED BY MEASUREMENT I SHOULD HAVE RUN FIRST** —
`sp_harmonics_measured.py` passes 7/7 with m=1 dominant at all five eccentricities in BOTH
clocks, and `inventory.py` already records *"the derivation is the wrong one."* So the m=3
result reproduces a known defect. **Eighth re-derivation this watch.**
⚑ **WHAT SURVIVES AS NEW: THE MECHANISM.** `peak|dw| * e = 5.85e-04` constant to 1% over
e = 0.001..0.100 ⇒ **dw ∝ 1/e**. `tg_pair_verify.py`'s own passing output prints the ω piece at
**4094.613 km** against a measured whole residual of **11.24 km** — **353×**, diverging as
e→0. Fixing all three listed defects does NOT repair the ordering, so **the defect is the
VEHICLE**: `element_sp` is the classical Lagrange route and carries the pole the pair form was
introduced to remove.
⛔ **TWO GATE DEFECTS FOUND:** `tg_pair_verify.py` gates "the ω rotation is NOT negligible" and
passes — **a divergent term passes that test as happily as a correct one**; and its stated real
test (substitute back vs the measured residual) **was never written** — 132 lines, ends at 124,
prints rc=0 "FAILED: none".
