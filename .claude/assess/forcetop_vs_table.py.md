# ASSESSMENT -- host/forcetop_vs_table.py  (NEW)
`131530Z NOV 26` - HAILO, under CO order 092255Z. Serves the CO's `131210Z` instruction
*"there shouldnt be a force table, there should be force tops"* and this watch's standing one
*"keep working on the isosian compute IAM based physics model ... No Von Nuemann BS."*

## WHAT THIS IS, AND WHY IT IS NOT pf/forcetop.py AGAIN
`pf/forcetop.py` (PASS 7, `131500Z`) builds the top and shows its value set IS the nine-valued
dot. **It does NOT show the top can do the TABLE'S JOB.** That is a separate, falsifiable claim
and it needs the recorded table present to test against -- which is exactly why it cannot live
in `pf/`: embedding `[-56.70, +5.10, +14.10, -10.70]` there would add the very lookup the file
exists to remove. **It goes in `host/`, with the stack's established comparison fencing.**

## THE CLAIM UNDER TEST
`rtl/force_class.vh` selects one of FOUR values via `NODE_CLASS[0:119]`, a 120-entry map.
`host/r12_partner_sets.py` already gates that rho_hat IS a function of the trace, invariant
under negation and Galois (nine traces -> five up to sign -> four up to Galois, partition
`[2, 30, 40, 48]`), and names its own gap: **"NOT CLOSED: the scalar map from a trace-orbit to
its deficit value. tg_force.py has never existed in git."**
⇒ MEASURED IN /tmp `131220Z`, to be gated here: **`N(w) = a^2 + ab - b^2`, the NORM of the
trace, partitions the 120 nodes as `[48, 30, 40, 2]` and EACH NORM CARRIES EXACTLY ONE recorded
value** (`-1 -> -10.7001 deg`, `0 -> +14.1001`, `+1 -> +5.0996`, `+4 -> -56.7004`).
⇒ So the force CLASS is a two-multiply-one-add function OF THE DATUM. No `NODE_CLASS` array.

## AND THE NEGATIVE THAT COMES WITH IT -- reported first
⛔⛔ **theta_dev CANNOT BE THE TABLE.** Every theta_dev aggregation I tried gives FIVE values;
the recorded table has FOUR. Tested five candidates (mean/sum over all 120, over the 12
neighbours, bare theta_dev) -- all class functions, all five-valued, none within 35 deg.
**MECHANISM: the table merges 72 deg and 144 deg into one value (-10.7001, 48 nodes), and that
merge IS the Galois map sigma(a,b) = (a+b,-b), since sigma(0,1) = (1,-1). theta_dev is
Galois-EQUIVARIANT; the target is Galois-INVARIANT.** That is WHY `r12_partner_sets` could not
close its own gap -- it was reaching with a quantity that structurally cannot be it.
⚠ **AND THE CO SAID SOMETHING I MUST NOT BURY:** *"its funny it produces 5 because in Prime
Framework there are 5 forces."* If that reading holds, **the FIVE-valued object is the right
one and the FOUR-valued table is the lossy one** -- the Galois collapse destroying a real
distinction rather than revealing an invariant. **This file reports the five/four split as a
measurement and does NOT adjudicate that.** `The_Temporal_Quintet` names a fifth channel with
an owed discriminator; that is a separate thread (see `131222Z`).

## NATIVITY -- and the fence, which is the whole design
⚑ Every NATIVE cell computes from the carrier alone: traces, norms, exact `Z[phi]`.
⛔ **THE RECORDED TABLE IS HELD IN ONE CLEARLY-NAMED BLOCK, FLAGGED RECORDED-ONLY, AND USED
  ONLY IN COMPARISON CELLS.** No native cell may read it.
⚑ **THE FENCE GATE:** perturb every recorded value to nonsense and every NATIVE cell must be
  BIT-IDENTICAL. Without it, "the top reproduces the partition" could be the table laundered.
  This is the same fence `host/native_vs_sm.py` uses and for the same reason.
⛔ **NO MASS, NO ENERGY, NO MASS-ENERGY EQUIVALENCE (Rule 2).** Norms and partitions only.
⛔ **NO SM TOKEN (Rule 3).** The recorded values are CORPUS numbers, not SM ones.
⚠ It must not be imported by any `pf/` module. A gate asserts that.

## THE CONTROLS THAT MUST FIRE
1. **THE FENCE** -- perturb the recorded block; native cells bit-identical.
2. **PARTITION, EXACT COUNTS, `===`**: `[48, 30, 40, 2]`, summing to 120.
3. **ONE VALUE PER NORM** -- and a plant (a deliberately wrong index function) must SPLIT a
   class. If a wrong index also gives one-value-per-class, the test is vacuous.
4. **THE FIVE/FOUR NEGATIVE MUST BE SHOWN, NOT ASSERTED**: theta_dev's value count printed
   next to the table's, with the Galois pair that merges named explicitly.
5. **SHUFFLE** -- the norm index must be position-independent.

## NOT
⛔ **NO RTL, NO SYNTHESIS, NO SILICON.** Costing is a separate step with its own assessment.
⛔ **I DO NOT EDIT OR DELETE `rtl/force_class.vh`.** Four recorded defects is not permission,
  and the CO said *"don't delete or overwrite shit."*
⛔ **NO CLAIM THAT THIS CLOSES `r12_partner_sets`'s GAP.** It supplies the INDEX natively; the
  scalar map from a norm to a deficit VALUE is still four numbers, and I will not fit it --
  four points with four free values is inversion-then-match, which F17 names and M159 caught.
⛔ **AND `tg_force.py` HAS NEVER EXISTED IN GIT** -- the generator `force_class.vh` credits is
  not in the repository. That is reported as a provenance fact, not a mathematical one.
