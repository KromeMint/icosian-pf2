# ASSESSMENT -- host/anomaly_weighting.py  (NEW)
`110936Z NOV 26` - HAILO, under CO order 092255Z. CO 110920Z: a ground-up general physics
engine, native. Target repo: `~/icosian-pf2`, branch `pf2/levels`.

## WHY THIS FILE EXISTS, AND WHY IT IS NOT A TENTH RE-DERIVATION
`gauge_fillout.py` measured F14's anomaly condition and then **stopped at an honest boundary**,
in its own words: *"this is ENUMERATION, NOT SELECTION,"* and *"AND THIS IS WHERE I STOP. F14
does not state t per irrep, so I CANNOT say which assignment is physical -- and picking one
that works is exactly the fit the work order forbids."* It also recorded a **hard negative**:
over all nine irreps, **0 of 19,683** triality assignments satisfy both sums with
dimension weights, and named exactly three escapes:
> *"Either the content is a SUBSET, or the weighting is not by dimension, or t is not free
> per irrep."*
⇒ **THIS FILE TESTS THE SECOND ESCAPE AND ONLY THE SECOND.** It does not choose a content, it
does not choose a `t`, and it does not search for a weight that vanishes.

## NATIVITY:
⚑ **THE ALTERNATIVE WEIGHT IS DERIVED, NOT INVENTED, AND IT PREDATES THE QUESTION.**
  `pf/observables.py` established an hour earlier, for an unrelated reason, that every
  character on the generator class is a **unit in ℤ[φ]** except dim 5 which is exactly 0, so
  the Galois norm of `lambda_d = (12/d).chi_d(S)` collapses and
  `sqrt|N(lambda_d)| = 12/dim_d` — weights `{12,6,6,4,4,3,3,0,2}`. **That is a weighting "not
  by dimension" that came out of the carrier's own transport spectrum before this question was
  asked**, which is the only reason using it is not fitting.
⚑ `Y6 = -(2t+3w) mod 6` with `w` forced by F14's central-character split, exactly as
  `gauge_fillout` builds it — the grading is the tick phase mod 6, not a new object.
⚠ **DECLARED: no RTL, no datapath, no coefficient emitted.** This is a counting argument over
  3^9 assignments. 0 DSP is irrelevant and the adds-and-shifts question does not apply.
⛔ **NO MASS, NO ENERGY, NO ELECTRIC CHARGE.** F14: *"Q = T3 + Y is MASS-FOUNDED and NOT
  used."* The weights are DIMENSIONLESS spectral integers; the work order's STRUCK item 2 and
  F15's *"clean (NO MASS INPUT)"* audit both apply and are respected.

## NECESSITY:
grepped and READ `gauge_fillout.py` first — ten re-derivations this watch and the ninth was in
this same sector. Its `y_of`, its central-character split and its named contents are REUSED
verbatim rather than rebuilt. **What does not exist anywhere: the same sweep under the derived
spectral weight.** The dimension-weight column is recomputed only so the two sit side by side
and a disagreement would be visible.

## LINEAR:
A direct enumeration over `3^k` assignments; nothing walks a counter standing in for an
exponent, nothing chains powers, no result enters a datapath.

## CONTAMINATION:
⛔ **THE DECISIVE CONTROL IS A MADE-UP WEIGHT.** `(d+1)` must give a NONZERO count, or a zero
  under the spectral weight would prove nothing — the sweep would simply be returning zero for
  everything handed to it. Measured: `(d+1)` reads **6 of 19,683**.
⛔ **UNWEIGHTED CONTROL:** all-ones reads **306 of 19,683**, so the condition is far from empty
  and the zero is a property of the weighting, not of the sum.
⛔ **NO SEARCH FOR A VANISHING WEIGHT.** Exactly one alternative weight is tested, it is the
  one `observables.py` derived, and it is reported whether it helps or not.
⛔ **NO CONTENT IS CHOSEN.** Only the four contents the corpus names for its own reasons.
⛔ No `2>/dev/null` (order 071430Z); `sys.exit` wired to the gate list.
⚠ **AND IT CORRECTS MY OWN MEMORY INDEX, WHICH OVERSTATED THIS SECTOR.** `MEMORY.md` claims
  *"F14's anomaly is non-vacuous (0.79%) and SELECTS the matter lattice {1,3,3′,5}."* The
  matter lattice admits solutions under **every** weighting tried (5, 9, 19, 9 of 81), so it
  does not discriminate and "selects" is not supported. Corrected in the index, not just here.

## TAPPABILITY:
One row per named content with both weight columns side by side, plus both controls, so the
next question can see which weightings were tried and what each read. One `ANOMALY_WEIGHT_*`
token wired to rc.

**VERDICT: WRITE. It closes one of the three escapes `gauge_fillout` itself named, using a
weight derived earlier for an unrelated reason, with a control proving the zero is not
automatic — and it narrows F14's remaining options from three to two without choosing a
content, a triality, or a weight that works.**
