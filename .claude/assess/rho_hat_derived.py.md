# ASSESSMENT -- host/rho_hat_derived.py  (CORRECTION IN PLACE, not a rewrite)
`131430Z NOV 26` - HAILO. Triggered by CO `131215Z`: *"how sure are you bout that"* -- asked
after I reported this file's result as settled. I audited it and its strongest claim broke.

## WHAT IS WRONG, MEASURED
⛔⛔ **THE "INDEPENDENT WITNESS" IS VACUOUS.** Lines 24-29 and 250-263 claim M133's spinor zeros
are reproduced "BY A ROUTE INDEPENDENT OF HOW IT WAS BUILT ... the real test, and it is the only
independent one I have."
  · gate 1 establishes node and antipode share a loop;
  · gate 2 then checks rho_hat is EVEN under q -> -q.
  **But gate 2 FOLLOWS FROM GATE 1 FOR ANY FUNCTION OF LOOP.** Measured `131230Z`:
  **2000/2000 random loop-indexed functions pass it.** The spinor zeros are forced by the
  CARRIER, not by the VALUES. ⇒ **the derivation has ZERO independent witnesses, not one.**
⛔ **THE "EXACTLY ONE PAIRING" GATE (line 165) TESTS "AT LEAST ONE".** Line 160-161 is
  `if isrg: winner = (A, B)` with no uniqueness count -- a second match silently overwrites.
  **72 curvature assignments in the legal limb range have >=2 matching pairings**; I planted one
  and the gate passes. On the REAL curvatures the count IS 1, so the conclusion survives -- but
  the gate could not have caught it being otherwise.

## WHAT IS RIGHT AND MUST NOT BE TOUCHED
⚑ **KERNEL-FREENESS IS A REAL DISCRIMINATOR** -- 392/400 random mean-zero loop functions have
  NONZERO kernel weight, so the derived rho_hat landing at exactly 0 in both limbs is NOT
  automatic. **This is the file's one genuine constraint and it stands.**
⚑ The chirality pairing is independently fixed (signed 4-volume, ratio phi^2) and I verified
  `131210Z` that it is **INVARIANT 30/30 under rotating the loop start** -- values exactly
  `-1/(4phi)` and `-phi/4`. My artifact suspicion was WRONG; `L[:4]` is a true loop invariant.
⚑ The coefficients themselves -- `(-phi/2, +phi/2, -gap, +gap)`, summing to exactly 1 -- are
  exact `Z[phi]` integer pairs and are not in question.
⛔ **MY FIRST RUN OF THE KERNEL CONTROL SAID "VACUOUS" AND THAT WAS MY BROKEN INSTRUMENT** -- I
  used a quaternion-product `zdot` giving RANK 0 against the file's RANK 95. Re-running with the
  file's own `zdot` reversed it. **It would have produced a FALSE ACCUSATION against working
  code.** Recorded so the correction below is not over-read.

## WHAT THIS EDIT DOES, AND WHAT IT REFUSES TO DO
1. **DOWNGRADE the witness text to what the controls support.** It keeps the spinor-zero
   observation, states plainly that it is FORCED BY THE CARRIER for any loop function, and
   removes "independent" and "the real test".
2. **FIX the uniqueness gate** to count matches and require exactly one.
3. ⛔ **IT DELETES NO GATE AND NO RESULT.** CO this watch: *"don't delete or overwrite shit and
   leave us hanging."* The witness gate stays -- correctly labelled as a CONSISTENCY CHECK, not
   a confirmation. A gate that tests something real but weak is not the same as a gate that
   lies about what it tests.
4. ⛔ **IT DOES NOT RETRACT THE COEFFICIENTS.** The values are unchanged. What changes is the
   confidence language: **"well-constructed and probably right", NOT "verified"** -- one real
   discriminator, zero independent confirmations, and a 216/6561 = 3.29% prior.

## NATIVITY -- unchanged by this edit
⚑ Exact `Z[phi]` pairs and exact rationals throughout. No mass, no energy, no mass-energy
  equivalence, no SM token in a derivation path. No RTL, NO SILICON.

## THE CONTROL THAT MUST FIRE AFTER THE EDIT
⛔ The file must still run and its gate count must be REPORTED, not assumed. If the uniqueness
  fix changes a PASS to a FAIL, **that is the correction working** and I report it as such
  rather than tuning the gate until it goes green.
