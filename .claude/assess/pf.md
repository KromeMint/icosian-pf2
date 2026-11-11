# ASSESSMENT -- pf/ (NEW MODULE SET: exact, gate, provenance, levels, carrier, selftest)
`110804Z NOV 26` - HAILO, under CO order 092255Z. Fork `~/icosian-pf2`, branch `pf2/levels`.
CO: *"then fork the current repo and build what you just suggested"* and, mid-build,
*"You better stay native to holonomic/topographical compute, you start building von neumann
into this and Ima fire you"* + *"you will ABSOLUTELY stay native to the framework and string
math too."*

## NATIVITY -- this is the axis the CO's warning is about, so it is answered first
⚑ **THE DATUM IS ITS OWN ADDRESS, AND IT IS NOW MECHANICALLY TESTED.** `levels.shuffle_invariant`
  reorders the carrier's enumeration and demands every answer be unchanged. A value fetched
  from a table keyed on position moves; a content read cannot notice. **Measured: the content
  class read is identical, the PLANTED label-indexed class ROM gives 80/120 WRONG ANSWERS.**
  ⇒ That is the first mechanical discriminator I have between the two machines. M132 retired
    240 bits of label-indexed ROM by hand; this makes the same question automatic.
⚑ **COMPUTE IS TRANSPORT.** The only primitive is `carrier.transport` = `P = (1/12) SUM_s R(s)`,
  twelve right-translations built from content. **No inverse is formed, no matrix is stored,
  no integer indexes anything in the step.** C7's sag is `Holonomy` = `SUM_k P^k s`, a WALK.
⚑ **STRING MATH.** Limbs are `plate/zphi.py`'s exact Z[phi] pairs -- numerator over 2, nine
  integers per node, `phi^2 = phi+1`. `pf/exact.py` is the Q(phi) EXTENSION over it (Fractions,
  needed for C7's 3701/3150), **not a rewrite** -- zphi already had the integer pairs and I
  checked before writing.
⚠ **DECLARED, NOT HIDDEN: the host walk runs in Fractions and the denominators reach ~1e151.**
  That is for EXACTNESS on the host and it is NOT the datapath form. M144 already measured the
  native form -- pure integers scaled by 12^n, **which needs no divider.** The hardware form is
  the measured one; this file is the host witness.
⛔ No DSP claim is made; nothing here enters a datapath. **0 DSP IS NOT A NATIVITY TEST.**

## NECESSITY
grepped first (five re-derivations last watch). `plate/zphi.py` has exact Z[phi] -> REUSED, not
rewritten. `host/c7_sag_iteration.py` has the walk and the Cayley test -> its RESULT is the
target this reproduces, through the new types, so agreement is a cross-check of the
architecture and not a new claim. **What did NOT exist: a level type, a provenance tag, a
no-PASS-without-a-fired-fault registry, and a shuffle detector.** Those four are the delta.

## LINEAR
n/a -- host only, no RTL touched this watch.

## CONTAMINATION
⛔ `provenance.py` makes the audit mechanical: `predict()` REFUSES any value whose input path
  carries a MEASURED-TARGET. First test case is the CO's correction 110754Z: **F9 DERIVES
  Q = 1/3 + A^2/6 from sum cos = 0, sum cos^2 = 3/2 over C3 (THEOREM R24). Koide 1981 is a
  SECOND INDEPENDENT ARRIVAL at the same number, not our source, and labelling it as the
  source was my error.** `sin^2 theta_W = 1/phi^3` is REFUSED by the same gate, because F17's
  own row says the exponent was fixed by inversion-then-match.
⛔ CALIBRATION (GM, J2, RE) is a DISTINCT tag from TARGET and is LEGAL in a prediction --
  struck item 2: *"USING MU AND J2 IS NOT DRIFT, IT IS THE ARCHITECTURE."*
⛔ Every gate carries a fault that MUST fire; `gate.py` has no PASS state without one.
  **Two of my own faults failed on the first run and the registry caught both**: the contraction
  window sat inside M144's derived burn-in of 35, and one "control" was A FALSE STATEMENT
  ABOUT THE DATA (it claimed class-averaged and node sources differ pointwise; the identity is
  its own class and every other class is uniformly -u, so they are equal BY CONSTRUCTION).
  Replaced with the unweighted transpose of Pbar, which does fire.

## TAPPABILITY
One line per gate with state, label and detail; notes print a number with NO claim attached;
one `PF_SELFTEST_*` token wired to rc. rc=1 on FAIL **or** on a fault that did not fire.

**VERDICT: WRITE. 15/15, rc=0, 0.57 s. It reproduces R40/C7's defect +1.174921, antipode
-0.094921 and exact-zero sum through the new types, and it adds the one check the old suite
could never pose: whether the computation is reading a datum or a place.**
