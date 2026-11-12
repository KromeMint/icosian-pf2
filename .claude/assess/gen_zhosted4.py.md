# ASSESSMENT -- rtl/gen_zhosted4.py  (NEW)
`120656Z NOV 26` - HAILO, under CO order 092255Z. Companion to `.claude/assess/zhosted4.sv.md`,
which carries the full argument. CO: *"this zresolv9 bs needs to be redone because those lut and
carry numbers tell a story."*

## WHY A GENERATOR AND NOT A HAND-TYPED MODULE
The four hosted retentions are **derived**, not chosen. This emits the RTL from `pf/scale.py`'s
own predicate so **no exponent is typed**: it re-runs `hosted(tau)` for each mode, takes the
`(sign, n, k)` it returns, and **aborts** if any of the four fails to be `±phi^n·2^k` or if the
rejected fifth (`tau(phi/3)`) ever reads hosted. The module cannot be generated from a wrong
spectrum.

## NATIVITY: it emits lane permutations with one add, and an exponent increment
```
x phi    : (a,b) -> (b, a+b)      ONE ADD          irrep 2   tau = +phi^2 · 2^1
x phi^-1 : (a,b) -> (b-a, a)      ONE SUBTRACT     irrep 2'  tau = +phi^-2 · 2^1
x 2      : s -> s+1               EXPONENT, not a mantissa shift
irrep 5  : tau = 1 EXACTLY        A WIRE (F15's transparent kernel)
irrep 1  : conserved register     NO OPERATION (Pi restores it)
```
⚑ No multiply, no divider, no reciprocal, no rounding, no Q-format, no DSP, **no
non-power-of-two literal.** ⛔ **0 DSP IS NOT THE TEST** -- the claim is two adds, two
subtracts, two exponent increments, two wires, and no odd prime.
⚠ **DECLARED: HOST build code.** Only the lane wiring and the exponent deltas reach hardware.

## NECESSITY: no retained module restricts to the hosted four
⛔ Re-derivation checks have fired **25** times, one of them this watch. `zresolv9`, `zrelax9`
(**rounds**), `zrns9` (**refuted**, 28,908 LUT), `zprop9` (uncosted) are **all retained**
(RULE 7) and **all nine-mode matvecs.** Until `pf/scale.py` there was no test naming which
modes were hosted, so no module could have restricted to them.
⛔ **It closes a NOT-MEASURED item I wrote myself** in `pf/scale.py`: *"the LUT cost of either
sector."*
⚠ **NOT a cheaper `(I - Pbar + Pi)^-1`** -- the unhosted five are **real eigenvalues** and
dropping them changes the operator. A **PARTIAL** operator, labelled as one in every output.

## LINEAR: two combinational stages, no counter, no chained powers
⚑ Two applications of a single-stage lane permutation -- not a loop, not a power chain, no
accumulation. **NO INDEX**, no phase->value table; the exponent is a budget, not an address.
⛔ A determinant-scaled inverse can never be a pure-shift readout (`111412Z`). This emits **no
inversion at all** -- the four retentions are already in closed `±phi^n·2^k` form.
⚠ `(I - (phi/2)R)` is **NOT** `(I - Pbar + Pi)`. Unreconciled; not reconciled here.

## CONTAMINATION: only the source enters, and the exponents come from the norm
⚑ No SM token, no mass, no charge, no fitted constant, no float in the emitted datapath, no
mass-energy equivalence. ⚑ Every `mu` is re-verified as an exact root of the carrier's **own**
charpoly before use (M156 verified a formula against itself). ⚑ `k` is **pinned by the norm**
before any exponent is tried, so `n` is read off, not fitted.
⛔ **NAME MUST NOT STAND FOR PLACE:** it must emit **structural lanes** -- the add-lane IS
irrep 2, the subtract-lane IS irrep 2'. If it emits `TAU[d]`, it has built a table and the
wrong thing.

## TAPPABILITY: every lane a port, no detector to prune
⚑ All lane outputs exported; the exponent is the readout scale, so no convergence flag exists
-- `zrelax9`'s detector was 34% of its carries and its whole 63-level critical path.
⛔⛔ Emits a TB that runs under **both** `-debug off` and `-debug typical`, which have given
**opposite verdicts on identical RTL here**; both must agree or the result is void. Pass tokens
are literal `$display`, never a ternary over strings (that printed
`6504960788430672723`), and every gate `$fatal`s.

## THE CONTROLS THAT MUST FIRE
1. **HOSTING, at build time:** all four `N(tau) = ±4^k`; `tau(phi/3)` must be **REJECTED**.
   Abort the generator otherwise.
2. **LANE IDENTITY:** `x phi` then `x phi^-1` returns the input exactly, every vector.
3. **PLANTED LANE:** swapping add-lane for subtract-lane must **FAIL** (`2phi^2` vs `2phi^-2`).
4. **PRODUCT:** `tau_2 · tau_2' === 4` in integers, R40 C5 at d=2. No float compare.
⛔ `===` on structure, never inequalities. Gates written **after** the trajectory is measured.

## NOT
⛔ **NO SILICON.** Emits RTL + TB; OOC synthesis for cost, `xsim` for correctness.
⛔ **STATICS.** No gravity, no charge value, no magnetism (**zero corpus content**).
⛔ If it comes out carry-free the headline is *"the hosted four cost X"* -- **never** *"the
resolvent now costs X."*
