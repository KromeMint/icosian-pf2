# ASSESSMENT -- pf/forcetop.py  (NEW)
`131500Z NOV 26` - HAILO. CO's instruction, verbatim, `131210Z`:
*"stop, there shouldnt be a force table, there should be force tops..."*
and the standing one this watch: *"keep working on the isosian compute IAM based physics model
built on completely prime framework native principles and our math. No Von Nuemann BS."*

## WHAT THIS IS
`rtl/force_class.vh` stores `RHO_A[0:3]` / `RHO_B[0:3]` as 18-bit signed values over
`RHO_SCALE = 1024`, selected by `NODE_CLASS[0:119]`, a 120-entry 2-bit map. **That is a
label -> datum lookup: an INDEX.** Its own header even concedes "This IS a 120-entry map".
⇒ The native object is the corpus's **TRACE TOP** (Jip, FTH-01 / N-06, P3-04):
      A = tr(x), B = tr(y), C = tr(xy)      doubled traces, EXACT Z[phi], NO division by 2
      tau(A,B,C) = (B, C, BC - A)           division-free: ONE multiply, ONE subtract
      J = A^2 + B^2 + C^2 - ABC = 2 + tr([x,y])
**The datum is its own address.** No RHO_SCALE, no 18-bit mantissa, no NODE_CLASS, no arccos.

## RE-DERIVATION CHECK, FIRST
⛔ `claims-index.py`: `trace top` -> 0 hits. `force top` -> 0. `fricke` -> 0. `commutator` -> 14,
all `pf/em_split.py` (face-commutator order/w-limb censuses, a different object).
`pf/forcetop.py` and `pf/tracetop.py` do not exist. **Not built.**

## WHAT I ALREADY MEASURED IN /tmp (131215Z), TO BE RE-GATED HERE
⚑ On all **14,400** ordered pairs, EXACT: `J == 2 + tr([x,y])` violations **0**;
  `tau` preserves `J` violations **0**; **261 distinct trace triples** -- Jip's number exactly;
  **9 distinct J values**.
⚑⚑ `(J-2)/2` lands on a carrier shell **9 of 9** -- the force top's value set **IS the
  nine-valued dot**. `theta_dev = 2.arccos((J-2)/2)` then reproduces R12's own landmarks:
  **120 deg = Lambda on the largest class (4320 pairs)** and **72 deg = 2pi/5**.
⛔ I FIRST CALLED NINE-AND-NINE "a coincidence of count" -- WRONG. The COUNTS differ (14,400
  ordered pairs vs 120 nodes); the VALUES are identical. Corrected before this file existed.

## NATIVITY -- the CO's explicit instruction this watch
⚑ Carrier only. `A, B, C` are **doubled** traces precisely so there is no readout division:
  a carrier limb pair is a numerator over 2, so `tr(q) = 2.Re(q)` is the limb pair ITSELF, an
  exact `Z[phi]` integer. Jip's own words: "no readout division by two".
⛔ **NO MASS, NO ENERGY, NO MASS-ENERGY EQUIVALENCE (Rule 2).** `J` is dimensionless.
⛔ **NO SM TOKEN (Rule 3).** No particle name in a derivation path.
⛔ **NO NAME -> PLACE MAP (Rule 4).** This file exists BECAUSE the thing it replaces is one.
  A shuffle gate with a plant is mandatory here, not optional -- it is the whole claim.
⚠ `theta_dev` uses `arccos` for the READOUT only. The angle is a comparison to R12's stated
  degrees; **no gate decides on it.** Every structural gate decides in exact `Z[phi]`.

## THE CONTROLS THAT MUST FIRE
1. **FRICKE**: `J == 2 + tr([x,y])` on all 14,400, with `tr([x,y])` computed INDEPENDENTLY
   from the quaternions, not from `A,B,C`. A planted wrong update must break it.
2. **TAU-INVARIANCE** with a PLANT: `BC - (A+1)` must break `J`-preservation. (Measured: it
   survives 21/324, so the plant fires but NOT universally -- report that honestly, do not
   claim a clean 0.)
3. **EXACT COUNTS ON STRUCTURE, `===`**: 14400, 261, 9, 120.
4. **SHUFFLE + PLANT** -- Rule 4 is the point of the file.
5. ⛔ **THE REPLACEMENT CLAIM MUST BE GATED, NOT ASSERTED**: the top's nine values must be
   shown to be the nine shells, or "it replaces the table" is prose.

## NOT
⛔ **NO RTL IN THIS FILE, NO SYNTHESIS, NO SILICON.** Costing a top against `force_class.vh`
  is a SEPARATE step with its own assessment. CO's standing order: no silicon.
⛔ **I DO NOT DELETE OR EDIT `rtl/force_class.vh`.** It has four recorded defects and is
  quarantined inside stood-down orbital code; `host/arbiter_loops.py` gates that its recorded
  table is kernel-illegal (weight 696/5). **Four reasons is not permission**, and the CO's
  instruction this watch is *"don't delete or overwrite shit."* This file provides the native
  alternative; retiring the table is his call, not mine.
⛔ **NO CLAIM THAT `J` IS F11's `curv_e`.** Jip lists "an edge-density or curvature observable
  equals a trace top" as NOT ESTABLISHED. The FORM is native; the identification is open.
⚠ **AND THE TOP IS LOSSY BY JIP'S OWN PROOF**: 296 gauge orbits -> 261 triples, 35 ambiguous
  doubles. A scalar invariant, not a reconstruction. Stated in the file.
