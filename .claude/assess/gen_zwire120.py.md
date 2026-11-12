# ASSESSMENT -- rtl/gen_zwire120.py  (NEW)
`120613Z NOV 26` - HAILO, under CO order 092255Z. Companion to `.claude/assess/zwire120.sv.md`,
which carries the full argument. CO: *"keep going, cost it"* / *"bull shit, Hailo, you are
muddling"* — I was costing basis changes of a matrix instead of the machine.

## WHY A GENERATOR
The wire is a **carrier element**, and its permutation of the 120 is derived, not typed. This
emits it from `pf.carrier` + `pf.field.Carrier9`, **asserts `R^10 = I` on all 120 cells**, and
**aborts** if the closure fails — the module's whole termination rests on that one fact.

## NATIVITY: emits wiring and one add; the scale is an exponent
⚑ Emits a **permutation** (0 LUT, build-time, no fetch, no index) and, per cell,
`×φ = (a,b) -> (b, a+b)`: **one integer add in the b-lane, a wire in the a-lane.**
⚑ The halving is an **exponent decrement**, the corpus's own node form — **no truncation, no
rounding.** CO: *"we shouldn't be rounding in an exact arithmetic structure at all."*
⛔⛔ **The 1/12 is gone and it was mine.** Summing 12 neighbours then applying φ/2 **diverged at
7.854102 = 12 × 0.6545**. A2b says one hop per tick; one wire has nothing to average.
⛔ **0 DSP IS NOT THE TEST.** Claim: no matrix, no divider, no rounding, one add per cell per
tick, exact answer.
⚠ **DECLARED: HOST build code.** Only the literals and the wiring it prints enter hardware.

## NECESSITY: the nine-class basis is CLOSED by measurement
⛔ `Σ_c a_c K_c` collapses to **77 nonzeros, max 30228, CSD 357 — entry for entry the matrix
`zresolv9` already synthesised at 12,736 LUT / 2,523 CARRY8.** Keeping the class-sums separate
costs **261 relabel-adds + 81 multiplies** vs 77 multiplies collapsed. **Strictly more work.**
`zresolv9`, `zrelax9`, `zrns9`, `zprop9` all retained (RULE 7); **all four are matvecs on nine
class values.** This is the first module on the **120 cells**.

## LINEAR: one hop per tick, depth = diameter 5
⚑ Measured: eccentricity **{5: 120}**; the front from the lowest-index seed gives shells
**{0:1, 1:12, 2:32, 3:42, 4:32, 5:1}**. **No index**; a tick counter is a budget.
⛔ **Measured negatives that constrain it:** an in-place causal-order sweep does **not**
converge (nine classes *and* 120 nodes, three step sizes, failing identically to index order),
and **cycling all twelve wires does not settle** (ratio 1.244 at tick 79). **One held wire
does.** No round-robin and no Gauss-Seidel is emitted.

## CONTAMINATION: only the source enters
⚑ No SM token, no mass, no charge, no fitted constant, no float in the datapath, no
mass-energy equivalence. Rate φ/2 is the corpus's, not tuned. Source is R40's defect,
mean-free.
⚠ **DECLARED: this solves `(I - (φ/2)R)x = src` for ONE wire — NOT F11's
`(I - Pbar + Pi)x = s`.** Different operators; no field-equation claim. Open, stated.

## TAPPABILITY: all 120 cells exported, and no detector exists to prune
⚑ The exponent **is** the tick count, so the readout shift is known without a flag.
`zrelax9`'s detector was 34% of its carries and its whole critical path — **not having one is
a cost result.** Emits a **planted-wire control** (wrong order must fail to close at ten) and
runs under **both** `-debug` modes, which have disagreed on identical RTL here.

## THE CONTROLS THAT MUST FIRE
1. `R^10 = I` on all 120 — asserted at build time, aborts otherwise.
2. The ten-term closed form equals the iterate, and the residual is **zero, not small**
   (host: `0.000e+00`).
3. A planted wire of different order must **not** terminate at ten.
4. Zero source stays at zero.
⛔ `===` on structure, no inequalities. **Gates written AFTER the trajectory is measured** —
three malformed gates this watch came from doing it the other way round.

## NOT
⛔ **NO SILICON.** Emits RTL + TB; OOC synthesis for the cost, `xsim` for correctness.
⛔ **STATICS only.**
