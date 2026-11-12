# ASSESSMENT -- rtl/zhosted4.sv  (NEW -- zresolv9 REDONE ON THE HOSTED SECTOR)
`120656Z NOV 26` - HAILO, under CO order 092255Z. CO, this watch: *"this zresolv9 bs needs to be
redone because those lut and carry numbers tell a story."* Target `~/icosian-pf2`, `pf2/levels`.

## THE STORY THE NUMBERS TELL, MEASURED FRESH THIS WATCH
```
zresolv9       15,807 LUT   2,523 CARRY8    all NINE retentions, one matvec
zcolour LW8       286 LUT      25 CARRY8
zforce4 S3/4/5/6   28/9/24/28    0 CARRY8   all four sectors
zforce_class       12 LUT        0 CARRY8
zeweak              6 LUT        0 CARRY8
```
**EVERY FORCE IS CARRY-FREE. THE RESOLVENT IS THE ONLY MODULE BLEEDING CARRIES.** And
`pf/scale.py` (PASS 12) names the culprit without ambiguity: of the nine retentions
`tau_d = 1/(1-mu_d)`, **exactly FOUR are hosted** (`= ±phi^n·2^k`) and **FIVE are not** --
and `odd(12600) = 3·5·7` is a **census of those five**, multiplicity for multiplicity, derived
with no reference to 12600, while the hosted four contribute **no odd prime at all**.
⇒ **zresolv9 did not have a LUT problem. It had FIVE MODES whose scale the carrier has no unit
for, and it paid 2,523 carry chains for them.** This module is the other half: the four the
carrier does host, built as what they actually are.

## NATIVITY: Fibonacci shifts and exponent bits. That is the whole datapath.
The hosted four, from `pf/scale.py`, each in `±phi^n·2^k` form:
```
tau(mu=1)        = conserved register (Pi restores it)   -- NO OPERATION
tau(mu=phi/2)    = +phi^2 · 2^1    irrep 2    -- x phi TWICE, then ONE exponent bit
tau(mu=(1-phi)/2)= +phi^-2 · 2^1   irrep 2'   -- x phi^-1 TWICE, then ONE exponent bit
tau(mu=0)        = +phi^0 · 2^0    irrep 5    -- TRANSPARENT (F15's kernel), A WIRE
```
and the two lane operations are the carrier's own, not arithmetic I chose:
```
x phi    : (a,b) -> (b, a+b)        ONE ADD
x phi^-1 : (a,b) -> (b-a, a)        ONE SUBTRACT     (phi^-1 = phi-1)
x 2      : s -> s+1                 AN EXPONENT INCREMENT, NOT A SHIFT OF THE MANTISSA
```
⚑ **NO multiply, NO divider, NO reciprocal, NO rounding mode, NO Q-format mantissa, NO DSP,
and NO non-power-of-two literal anywhere.** The scale is the exponent `s`, cleared by **one
right-shift at readout** -- the corpus ALU node form exactly (*"eight integers plus one small
integer s that records the running power-of-two scale"*).
⛔ **0 DSP IS NOT THE TEST.** The claim is: **two adds, two subtracts, two exponent
increments, two wires -- and NO odd prime.** Synthesis measures the carries, and whether a
narrow add infers CARRY8 at all is the open number this module exists to get.
⚠ **DECLARED AND NOT HIDDEN:** `tau_2 · tau_2' = 4` exactly (R40 C5 at d=2), so the pair's
*product* is a pure power of two. That is **why** this sector is hosted, and it is R40's own
identity, not a convenience of mine.

## NECESSITY: four modules are retained, and none of them applies ONLY the hosted four
⛔ Re-derivation checks have fired **25** times, the last one this watch. So, explicitly:
`zresolv9` (direct, all nine), `zrelax9` (Richardson, all nine, **and it ROUNDS**), `zrns9`
(residue, REFUTED by synthesis at 28,908 LUT), `zprop9` (phi/2 on nine classes, uncosted) are
**ALL RETAINED** (RULE 7) and **ALL NINE-MODE matvecs.** **No existing module restricts to the
hosted sector, because until `pf/scale.py` there was no test that said which modes those were.**
⛔ **AND THIS CLOSES AN ITEM I MYSELF FLAGGED:** `pf/scale.py` prints *"⚠ NOT MEASURED: the LUT
cost of either sector."* I wrote that warning; this module is how it stops being true.
⚠ **WHAT THIS IS NOT:** it is **NOT** a cheaper `(I - Pbar + Pi)^-1`. It cannot be -- the
unhosted five are **real eigenvalues of the carrier's own transport** and dropping them changes
the operator. **This is a PARTIAL operator and every output must say so.**

## LINEAR: no counter, no chained powers, no accumulation
⚑ `x phi` and `x phi^-1` are **single-stage lane permutations with one add**, not a loop and not
a power chain. The two applications are **two combinational stages**, not an iteration.
⚑ **NO INDEX.** Nothing is addressed by a label; no phase->value table; the exponent is a
budget, not an address.
⛔ **AND THE GLOBAL-SOLVE TRAP IS AVOIDED BY CONSTRUCTION:** a determinant-scaled inverse can
never be a pure-shift readout (that is the `111412Z` finding). This module **does not invert
anything** -- it applies four retentions that are already in closed `±phi^n·2^k` form.
⚠ **STILL OPEN AND NOT PAPERED OVER:** `(I - (phi/2)R)` is **NOT** `(I - Pbar + Pi)`.
Unreconciled. This module does not reconcile them and does not pretend to.

## CONTAMINATION: nothing enters but the source
⚑ No SM token, no mass, no charge, no fitted coefficient, no float in the datapath, **no
mass-energy equivalence** (RULES 2, 3). ⚑ The four retentions are **derived** -- `pf/scale.py`
re-verifies every `mu` as an exact root of the carrier's **own** charpoly before using it
(M156's defect was verifying a formula against itself). ⚑ The `phi^n` exponents come from the
**norm**, which pins `k` before any exponent is tried, so they are read off, not fitted.
⛔ **A NAME MUST NOT STAND FOR A PLACE:** the irrep label is **not** an index into a table of
retentions. Each lane's operation is **structural** -- the add-lane IS irrep 2, the
subtract-lane IS irrep 2'. If I find myself writing `TAU[d]`, I have built the wrong thing.

## TAPPABILITY: no convergence detector exists to prune, and that is a cost result
⚑ Every lane output is a port. ⚑ **There is NO convergence detector and nothing to prune:**
`zrelax9`'s detector was **34% of its carries and its entire 63-level critical path** (62.9 MHz
against the datapath's 201.8). Not having one is measured savings, not convenience.
⛔⛔ **`-debug off` and `-debug typical` have returned OPPOSITE VERDICTS on identical RTL in this
repo** (`fold=0 ZNT_FAIL` vs `fold=2 ZNT_PASS`) because an unread signal is pruned and reads
constant 0. **BOTH modes run; both must print the same token, or the result is void.**
⛔ **A PASS TOKEN IS A LITERAL `$display`, NEVER A TERNARY OVER STRINGS** -- that coerced to an
integer and printed `6504960788430672723`, so the token a harness greps for did not exist. And
every gate `$fatal`s: I have shipped `ck(label, True)`, a gate that could not fail.

## THE CONTROLS THAT MUST FIRE
1. **HOSTING:** each of the four retentions must satisfy `N(tau) = ±4^k`; a FIFTH mode
   (`tau(phi/3)`) must be **REJECTED** by the same predicate. Already PASS in `pf/scale.py`.
2. **LANE IDENTITY:** `x phi` then `x phi^-1` must return the input **exactly**, all vectors.
3. **PLANTED LANE:** swapping the add-lane for the subtract-lane must **FAIL** -- the Galois
   partners are distinct (`2phi^2` vs `2phi^-2`), so a swap is detectable, not cosmetic.
4. **PRODUCT:** `tau_2 · tau_2' === 4` exactly, in integers, no float compare.
⛔ **EXACT COUNTS ON STRUCTURE, `===`, NEVER INEQUALITIES** -- `fold_cnt == 2` caught a pruning
bug that `>=1` and `<=2` both passed silently.
⛔ **GATES WRITTEN AFTER THE TRAJECTORY IS MEASURED.** Three malformed gates this watch
(signed-vs-abs, an unreachable threshold, a dead window) all came from the reverse order.

## NOT
⛔ **NO SILICON.** OOC synthesis + `xsim` only. Nothing programmed. `ring216_inj` untouched.
⛔ **STATICS.** No dynamics claim, no gravity claim, no charge value, no magnetism -- magnetism
has **zero corpus content** and will not be manufactured here.
⛔ **AND THE PARTIAL-OPERATOR CAVEAT IS NOT A FOOTNOTE.** If this comes out cheap and
carry-free, the honest headline is *"the hosted four cost X"* -- **never** *"the resolvent now
costs X."*
