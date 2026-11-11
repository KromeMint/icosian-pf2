# ASSESSMENT -- host/sp_modes_cannot_split.py  (NEW)
`110852Z NOV 26` - HAILO, under CO order 092255Z. Work order 081200Z **ITEM 1**.
Target repo: `~/icosian-pf2`, branch `pf2/levels`.

## WHAT IS OPEN AND WHY THIS FILE
`tg_pair_shortperiod_native.py` leaves **P2 PERIODICITY deliberately RED**: its own words make
closure "THE DEFINING PROPERTY OF A SHORT PERIOD, so it is the test that the split is REAL and
not merely a smaller number." It reads `closure / peak = 2.000000`. This file asks whether the
homogeneous-mode projection **can** close it, and answers by exhaustion over the basis.

## NATIVITY: the basis is the pair form's own, and that is the whole point
⚑ Nothing is imported as a decomposition. The modes are the derivatives of the pair form with
  respect to its own constants -- `h_A = dz0/dA`, `h_B = dz0/dB`, `h_w = i.z0`, `h_tau = -dz0/dt`
  -- which is `tg_pair_shortperiod_native`'s stated construction, REUSED not rebuilt. The only
  additions are the **resonant partners** `t.h_k`, which are forced by the structure: a term that
  grows linearly in `t` cannot lie in the span of the homogeneous modes with CONSTANT
  coefficients, so if the drift is resonant the constant basis provably cannot absorb it.
⚑ **E IS THE CLOCK** (M28). Harmonics are projected on `E`, never on `M`.
⚠ **DECLARED: HOST measurement of the physics target in km and seconds** -- F17's consistency
  layer, the external witness, which the STRUCK item 2 says IS the architecture. Floats are
  correct here. **NOTHING enters the datapath, NO coefficient is emitted, no RTL is touched.**
  The adds-and-shifts question does not apply to this file and I am not claiming it does.
  0 DSP is irrelevant.

## NECESSITY: relooked the stack first, and most of this watch's "findings" were already on disk
⛔ `tg_pair_native_sp.py` lines 5-6 ALREADY state the 1/e pole AND the 4,094 km figure I
  "found" and committed an hour ago: *"so dw ~ 1/e, and the omega term read 4,094 km against a
  MEASURED total residual of 1.086 km. A pole in omega cannot move a spacecraft."* **NINTH
  re-derivation.** So this file reuses `variational`, `basis_at`, `solveE`, `t_of_E` from the
  files that own them and adds only what is genuinely absent: the resonant partners, and the
  exhaustive subset sweep.
⇒ What does NOT exist anywhere: a test of whether this basis can satisfy closure and the
  measured harmonic ordering **at the same time.**

## LINEAR: holonomic where it matters, and the one sequential part is declared
The harmonic content is read by projection against `exp(-i m E)`, not by walking a counter. The
variational solve IS a sequential integration over one revolution -- that is the host physics
target, not a carrier walk, and no result from it is accumulated into the datapath or chained
into a power series on the carrier.

## CONTAMINATION:
⛔ **ZERO CONTROL, GUARDED:** J2 = 0 must give a residual identically zero. My first version of
  this control crashed with `ZeroDivisionError` because closure is normalised by a peak that is
  legitimately zero -- the guard is in, and a crash is not a pass.
⛔ **RAMP CONTROL:** a genuinely periodic signal must read `closure ~ 0`, so that
  `closure/peak = 2.000000` is identified as a RAMP and not as an arbitrary large number.
⛔ **ANNIHILATION CONTROL:** a basis WITHOUT `h_A` must NOT zero the m=1 harmonic. Otherwise
  "m=1 is exactly 0" would be a property of my projector code rather than of the basis.
⛔ **J2 SCALING:** the surviving residual must be first order in J2 (ratios -> 0.5).
⛔ **EXHAUSTION, NOT ASSERTION:** the mutual-exclusivity claim is tested over ALL subsets of the
  eight modes, not argued from two hand-picked cases. If some subset achieves both, the claim is
  FALSE and the file reports that subset.
⛔ **NO FITTING TO A TARGET.** The measured values (m=1 dominant; RSS 5654.8 m; peak radial
  11238.8 m) come from `sp_harmonics_measured.py`, which passes 7/7, and are used ONLY as the
  external witness to compare against. Nothing is tuned to reach them.
⛔ No `2>/dev/null` (order 071430Z); `sys.exit` wired to the gate list.
⚠ **AND THE NORM IS NOT THE SAME ON BOTH SIDES, SO NO AGREEMENT IS CLAIMED FROM MAGNITUDE:**
  the measured 11,238.8 m is a peak **radial** residual; `peak |dz|` is the full in-plane complex
  magnitude. Different quantities. Earlier this watch I killed one of my own candidate findings
  for exactly this reason (two numbers agreeing to 4% were both just ~0.9x the natural J2
  amplitude), and I am not repeating it one hour later.

## TAPPABILITY:
One row per basis choice and per eccentricity: peak residual, closure/peak, `|res_m|` for
m=1..4, the dominant harmonic and the RSS. The subset sweep prints every subset that satisfies
either criterion, so the next question can see near-misses rather than only the verdict. One
`SP_MODES_*` token wired to rc.

**VERDICT: WRITE. It closes a gate that has been deliberately red (adding the resonant modes
takes closure from 2.000000 to 0.079), it identifies why the same basis then reads the WRONG
harmonic (h_A and h_B ARE the m=+-1 modes, so projecting them out annihilates m=1 by
construction), and it settles by exhaustion whether any subset can do both -- which decides
whether the projection route is the right instrument at all.**
