# ASSESSMENT -- rtl/zpfphys.sv  (NEW -- THE NATIVE PHYSICS TOP, WIRED)
`120714Z NOV 26` - HAILO, under CO order 092255Z. CO: *"also, wire them in, are we building a
native prime framework physics model or not? lmao"* and *"the area of a sphere/4, no?"*
Target `~/icosian-pf2`, branch `pf2/levels`.

## WHY THIS EXISTS: EVERY PIECE WAS COSTED ALONE AND NONE WERE CONNECTED
Measured fresh this watch, each standing by itself: `zdot` · `zforce_class` 12 LUT ·
`zforce4` 28/9/24/28 across its four sectors · `zeweak` 6 · `zcolour` 286 (LW=8) ·
`zhosted4` 186 (LW=44). **Six modules, six separate OOC runs, zero wires between them.** A
pile of costed blocks is not a model. This top instantiates them together so the stack has
**one** number and so every output has a **reader**.
⛔ **AND IT EXCLUDES `zharm3n` DELIBERATELY.** That block is `|z|^-3` for a Kepler orbit --
`e cos E`, eccentric anomaly, keyed to Mercury's `e = 0.2056` -- and **orbit was STOOD DOWN
(CO 111108Z).** It is **1,962 of the 2,331 LUT and 134 of the 140 CARRY8** in `zmanip_top`,
and its ten literals are **0 of 10 HOSTED** (primes 14723, 48371, 17011, 101, 157, 29, 31).
**The live manip top is 369 LUT / 6 CARRY8; the rest is a stood-down approximant.** Putting
it in this top would import the exact defect the watch was spent finding.

## NATIVITY: nine-valued geometry, lane adds, relabels, exponents
⚑ **`zdot` is the whole geometric content and it is NINE VALUES.** Measured this watch over
all **14,400 ordered pairs**: `4<p,q>` takes **exactly 9 distinct values**, limbs all in
`{-4,-2,0,2,4}` -- so `4<p,q>/4` gives `cos th in {±1, ±phi/2, ±1/2, ±1/(2phi), 0}`: **the
three currencies, their negatives, and the poles.** ⇒ **the "area of a sphere / 4" IS the
dot's own normalisation, and `N(4) = 16 = 4^2` so THE 4 IS HOSTED -- one exponent step, k=2.**
⇒⇒ **ANY function of the dot is nine values, i.e. A RELABEL.** That is why no polynomial
belongs on this path.
⚑ `zforce4`: every entry a ±2/±4 **shift**, 16 adds, no literal multiply.
⚑ `zforce_class`: `cls` is read **off the w limb** (`(w_b!=0) ? 3 : 2-|w_a|`), 120/120 --
it retired 240 bits of label-indexed ROM.
⚑ `zcolour`: `x omega = (-b, a-b)` ONE SUBTRACT, in `Q(omega)`, a **different number field**
from the carrier's `Q(sqrt5)`, so it commutes by construction.
⚑ `zhosted4`: `x phi^2` two adds, `x phi^-2` two subtracts, the `x2` an **exponent**.
⛔ **0 DSP IS NOT THE TEST, AND NEITHER IS 0 CARRY8** -- measured this watch: `zforce4`
SECTOR=3 reads **0 CARRY8 at LW=3 and 24 at LW=16, same RTL.** So **every carry figure in this
module's report carries its limb width**, and a bare "0 CARRY8" is not a result.

## NECESSITY: no top wires these together, and `zmanip_top` is the wrong stack
⛔ Re-derivation checks have fired **25** times, one this watch. So, explicitly: `zmanip_top`
exists and is **RETAINED** (RULE 7), but it instantiates `zclock4`/`zband`/`zparity`/`ztrit`/
`fib_lane_shift`/`zharm3n` -- **the orbital propagation stack, not the force stack.** It
contains **none** of the six modules here. `orbit_engine_z` likewise is the stood-down lane.
⚑ **AND `zband`/`zparity`/`ztrit` MEASURED 0 LUT / 0 FF / 0 CARRY8 inside `zmanip_top`** --
they are the three that already got the what=where treatment and were retired into the limb
pair, 0/120 mismatches. **That is the precedent this top is built on, not an argument against
it.**

## LINEAR: holonomic, no counter walked, no accumulation
⚑ The dot is **nine values**, not a sum over a loop. A product on the carrier is a
**RELABEL**. The gauge step is a **monomial** `P^c D^d`, not a chained power. `zeweak`'s `y6`
advances on **the same tick that advances the carrier** -- one tick, not a private clock.
⛔ **NO INDEX, AND THIS IS THE TRAP I MUST NOT FALL INTO HERE.** `zdot` emits `shell` 0..8.
**It would be very easy to write `INV3[shell]` or `TAU[shell]` and call it native.** That is a
phase->value table -- **the error that cost 92.9% of a chip** -- and `shell` is a NAME. Any
derived quantity must come from the **limb pair `(ca,cb)`** algebraically, the way
`zforce_class` reads `cls` off `w`. **`shell` is exported for observation ONLY and must index
nothing.**

## CONTAMINATION: a NAME must not stand for a PLACE
⚑ No SM token, no mass, no charge value, no fitted coefficient, no float, **no mass-energy
equivalence** (RULES 2, 3). ⚑ Nothing here holds what the tick regenerates. ⚑ No exposed
input that should come from a lower top: the node limbs are the only primary input, plus the
clock/tick and the gauge step.
⛔ **THE `zharm3n` LESSON, WRITTEN DOWN SO IT IS NOT REPEATED:** its header claims *"this is
'adds and shifts' BY CONSTRUCTION -- the work order's actual test."* **That is the wrong
test and I wrote it.** I optimised the NAF digit weight 82 -> 54 on **operands that are 0 of
10 hosted.** Cheap digits on an unhosted operand is still the disease. **The test is whether
the GEOMETRY HOSTS THE OPERAND.**

## TAPPABILITY: every output gets a reader, because an unread output is a removable output
⛔⛔ **`-debug off` and `-debug typical` have returned OPPOSITE VERDICTS on identical RTL in
this repo** (`fold=0 ZNT_FAIL` vs `fold=2 ZNT_PASS`): a signal with no reader is pruned and
**reads constant 0**, and a whole module can vanish that way. **In a six-block top this is the
dominant risk** -- an unobserved sub-block synthesises to nothing and the total looks good for
the worst possible reason.
⇒ **EVERY sub-block output is brought to a top-level port AND folded into an observable
reduction, so no block can be optimised away silently.** Both `-debug` modes are run and must
print the same token. ⚑ CO's own rule: *"no need to prune a signal that can be used later and
is cheap"* -- **give cheap signals readers.**

## THE CONTROLS THAT MUST FIRE
1. **NO BLOCK VANISHED:** each sub-block must contribute **nonzero** cells, and the per-block
   LUT report must name **all six**. A missing block is the failure mode this top invites.
2. **BLOCKS SUM TO THE TOTAL:** per-block LUT/FF/CARRY8 must sum to the top's totals, which is
   how I proved `zmanip_top` had zero glue. A gap means hidden top-level logic.
3. **PLANTED PRUNE:** tie one sub-block's output off and confirm its LUT count **drops** --
   proof the reader is what is keeping it alive.
4. **`shell` INDEXES NOTHING:** a text check that no array is subscripted by `shell`.
⛔ **EXACT COUNTS ON STRUCTURE, `===`, NEVER INEQUALITIES.**
⛔ **GATES WRITTEN AFTER THE TRAJECTORY IS MEASURED.**

## NOT
⛔ **NO SILICON.** OOC synthesis + `xsim` only. Nothing programmed. `ring216_inj` untouched.
⛔ **NO ORBIT.** No `zharm3n`, no `|z|^-3`, no eccentricity, no Kepler anything.
⛔ **THIS TOP COMPUTES NO PREDICTION.** It is the native **operator stack**, wired and costed.
The numbers against measurement live in `host/predictive_bench.py` (11/11). Reporting this as
"the model predicts X" would be a category error.
⛔ **MAGNETISM HAS ZERO CORPUS CONTENT** and will not be invented in a top-level wiring file.
⛔ **GRAVITY IS CONJECTURE** by the corpus's own grading; `zforce4`'s sector-3/6 output is a
bracket field, not a gravity law.
