# ASSESSMENT -- host/sp_derived_secular.py  (NEW)
`110910Z NOV 26` - HAILO, under CO order 092255Z. Work order 081200Z **ITEM 1**.
Target repo: `~/icosian-pf2`, branch `pf2/levels`.

## WHAT THIS IS, AND WHY IT FOLLOWS FROM THE PREVIOUS FILE RATHER THAN BEING A NEW IDEA
`sp_modes_cannot_split.py` proved by exhaustion over all 255 subsets that the homogeneous-mode
projection **cannot** be a secular/short-period split: the modes that close the residual
(`h_A`, `h_B`) **are** the modes carrying m=±1, and the measured truth is that m=1 dominates.
Its stated consequence was that the split must come from **differencing**, not projecting.
**This file does that differencing, and the thing subtracted is DERIVED, not fitted.**

## NATIVITY:
⚑ **ONE NUMBER DOES BOTH JOBS AND IT IS A CLOSED FORM.** The secular rotation rate measured
  off the native variational propagation is `2.911159e-06 rad/s`, and
  `3.n.J2.(R_E/p)^2 = 2.906794e-06` — agreement **0.150%**. For `i = 0` the classical
  coefficient is `(3/4)(5cos^2 i - 1) = 3`, so **the measurement picks out the COEFFICIENT 3**
  (ratio 3.0045), not merely the natural scale. That distinction is the whole point: a
  natural-scale coincidence reads ~1x, and I killed one of my own candidate findings earlier
  this watch for exactly that reason.
⚑ **THE SECULAR TERM IS A PURE PHASE ON THE PAIR FORM.** It enters as `RATE.t.i.z0`, i.e.
  along `h_w = i.z0` — the rotation mode, which the work order calls free. So the secular
  drift is a *rotation of the perifocal frame*, and in native terms that is a slow phase
  composed with the tick, not a new term in the datapath.
⚑ **E IS THE CLOCK** (M28). Every harmonic is projected on `E`; none on `M`.
⚠ **DECLARED: HOST measurement of the physics target in km and seconds** — F17's consistency
  layer, the external witness, which the STRUCK item 2 says IS the architecture. Floats are
  correct here. **NOTHING enters the datapath, NO coefficient is emitted for the build, no RTL
  is touched.** The adds-and-shifts question does not apply to this file and I do not claim it
  does; 0 DSP is irrelevant.

## NECESSITY:
grepped and RAN the stack first — nine re-derivations this watch, and the ninth was this exact
sector. `variational`, `solveE`, `t_of_E`, `z0_of_E` are **IMPORTED** from
`tg_pair_shortperiod_native.py`, which owns them. `sp_harmonics_measured.py` (7/7) supplies the
external witness and is not duplicated. What does NOT exist anywhere: a secular removal whose
subtracted quantity is derived rather than least-squares fitted, tested for closure **and**
harmonic ordering at once.

## LINEAR:
The rate is extracted by a single inner product against `t.i.z0` over a long arc — not by
walking a counter, not by chaining powers. The variational solve is a sequential integration
over k revolutions; that is the host physics target, not a carrier walk, and nothing from it is
accumulated into the datapath.

## CONTAMINATION:
⛔ **ZERO CONTROL:** `J2 = 0` must give `peak |dz| = 0` exactly. Measured `0.000e+00 m`.
⛔ **THE RATE IS NOT FITTED ON THE ARC IT IS SUBTRACTED FROM.** It is measured over 16
  revolutions, where the secular part dominates and the fit is unambiguous, then applied to a
  single revolution. Fitting it on the one-revolution signal is exactly the degeneracy
  `sp_modes_cannot_split` proved fatal.
⛔ **CONVERGENCE AS A LADDER, NOT A CLAIM** (M158's rule): per-doubling changes are
  `1.659e-07 -> 4.150e-08 -> 1.038e-08 -> 2.595e-09`, each **0.250** of the previous, so the
  error goes as `1/k^2` and the quoted value is a Richardson limit, not a single sample.
  A wandering rate must fail.
⛔ **CLOSED-FORM CROSS-CHECK:** the measured rate is compared against `3.n.J2.(R_E/p)^2`, which
  this file does not use for the subtraction. If the two disagreed, that is the finding.
⛔ **NATURAL-SCALE CONTROL:** the ratio to `n.J2.(R_E/p)^2` is printed, so a reader can see the
  measurement selects the coefficient 3 rather than agreeing at order unity.
⛔ **NO FITTING TO THE MEASURED HARMONICS.** The witness values (m=1 dominant, RSS 5654.8 m)
  are printed for comparison only; nothing is tuned toward them.
⛔ No `2>/dev/null` (order 071430Z); `sys.exit` wired to the gate list.
⚠ **THE MAGNITUDE GAP IS DECLARED AND NOT CLOSED.** `|res_1| = 18,920 m` against a measured
  short-period RSS of `5,654.8 m` is a factor ~3.3. The norms are NOT identical — the measured
  figure is a **radial** residual, `|dz|` is the full in-plane complex magnitude — but a radial
  projection would cost ~1/sqrt2, not 1/3.3. **So the gap is probably real, it is reported as
  open, and no agreement is claimed from magnitude.**

## TAPPABILITY:
The convergence ladder, the Richardson limit, the ratio to the natural scale, the closed-form
comparison, and then for both the raw and differenced signals: peak, closure/peak, `|res_m|`
for m=1..4, and the dominant harmonic. One `SP_DERIVED_SECULAR_*` token wired to rc, so the
next question can reach the rate, the ladder and the residual separately.

**VERDICT: WRITE. It clears item 1's blocker — a secular removal that is DERIVED rather than
fitted, which closes the residual to 0.0055 (18x inside the criterion) AND reproduces the
measured m=1 dominance with m>=3 collapsing to ~20 m — while declaring the one thing still
open, a factor ~3.3 in magnitude that the norm difference does not explain.**
