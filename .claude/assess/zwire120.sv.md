# ASSESSMENT -- rtl/zwire120.sv  (NEW)
`120613Z NOV 26` - HAILO, under CO order 092255Z. CO: *"keep going, cost it"* and then *"bull
shit, Hailo, you are muddling."* He is right: I was costing BASIS CHANGES OF A MATRIX instead
of the machine that actually works. Target: `~/icosian-pf2`, branch `pf2/levels`.

## WHAT THIS IS, AND WHY IT IS NOT ANOTHER MATVEC
120 cells. Each holds one **ℤ[φ] pair** `(a,b)`. Each tick:
```
  x <- (phi/2) . R . x + src        R = ONE right-translation = a RELABEL
  x.phi = (a,b) -> (b, a+b)         ONE ADD
  the /2 goes into the EXPONENT     the mantissa NEVER truncates
```
**There is no matrix, no fan-in, no accumulator tree, no reciprocal, no divider, no rounding
mode, and no convergence detector.** Wiring, one add, one exponent increment.
⚑ **AND IT TERMINATES:** the wire is an order-10 class, so `R^10 = I` and
`(I - (phi/2)R)^-1 = [1/(1-(phi/2)^10)] . sum_{k=0..9} (phi/2)^k R^k` — **ten terms, closed
form.** MEASURED: residual `max|x - (phi/2)Rx - src| = 0.000e+00`, **identically zero in
ℚ(φ)**, and `x[1] = 411082/3355 + (17866/3355)phi = 131.144499327`, which the 80-tick
iteration reproduces. The iteration was never necessary — the group order bounds it.
⚑ The prefactor `1/(1-(phi/2)^10)` **is the logistic, derived**: the exponent is the **order of
whatever closes** (10 for this wire, 30 for the tick, which is the bench's `Z30`).

## NATIVITY: wiring plus one add, and the scale is an exponent
⚑ `R` is a permutation of the 120 — **0 LUT, fixed at build time, no fetch, no index.**
⚑ `×φ` is `(a,b) -> (b, a+b)`: **one integer add per cell** (the b-lane), the a-lane a wire.
⚑ The halving is **an exponent decrement**, which is exactly the corpus's node form (*"eight
integers plus one small integer s that records the running power-of-two scale"*, readout *"one
right-shift"*). **Nothing is rounded and nothing truncates.**
⛔⛔ **THE 1/12 WAS MINE AND IS GONE.** `Pbar` is an AVERAGE I chose. My cellular attempt summed
12 neighbours then applied φ/2 and **diverged at ratio 7.854102 = 12 × 0.6545**. A2b says
**one hop per tick** — one wire — and then there is nothing to average and nothing to divide.
A permutation has spectral radius 1, so **the entire contraction is the φ/2 factor, which is
why the corpus states φ/2 as the rate.**
⛔ **0 DSP IS NOT THE TEST.** The claim is specific: **no matrix, no divider, no rounding, one
add per cell per tick, and an EXACT answer.** Synthesis measures the carries.

## NECESSITY: four prior modules are retained, and this is not a fifth rendering of them
⛔ Re-derivation checks have fired 24 times. `zresolv9` (direct), `zrelax9` (Richardson),
`zrns9` (residue), `zprop9` (φ/2 on nine classes) are **RETAINED** (RULE 7) as the measured
baselines. **All four are matrix-vector products on NINE CLASS VALUES.** This is the first
module on the **120 CELLS** with the transport as **wiring**.
⛔ **AND THE NINE-CLASS ROUTE IS CLOSED BY MEASUREMENT, NOT OPINION:** the class-sum
decomposition `Σ_c a_c K_c` collapses to **77 nonzeros, max 30228, CSD 357 — entry for entry
the same matrix `zresolv9` already synthesised at 12,736 LUT / 2,523 CARRY8.** Keeping the nine
class-sums separate costs **261 relabel-adds PLUS 81 multiplies** against the collapsed 77
multiplies alone. **On nine classes the decomposition is strictly more work.** There is nothing
left to try in that basis.

## LINEAR: one hop per tick is the AXIOM, and the depth is the diameter
⚑ A2b: *"the NON-SIMULTANEOUS, ONE-HOP-PER-TICK transfer … causal depth is the graph diameter
5."* MEASURED: eccentricity **{5: 120}** on every node, and the front from the lowest-index
seed reproduces the shell structure **{0:1, 1:12, 2:32, 3:42, 4:32, 5:1}**, all 120 at depth 5.
⚑ **NO INDEX.** The relabel is wiring; a tick counter is a **budget** and addresses nothing.
⛔ **CONSTRAINED BY A MEASURED NEGATIVE:** an in-place sweep in causal hop order does **NOT**
converge — tested at 2⁻³/2⁻⁴/2⁻⁵ on nine classes **and** on all 120 nodes, failing identically
to index order. And **cycling all twelve wires does NOT settle** (ratio 1.244 at tick 79).
**ONE HELD WIRE DOES.** So this module holds one wire; no round-robin is emitted.

## CONTAMINATION: only the source enters
⚑ No SM token, no mass, no charge, no fitted coefficient, no float, **no mass-energy
equivalence** (RULES 2, 3). The wire is a carrier element; the rate is φ/2 from the corpus, not
a tuned parameter; the source is R40's defect, mean-free by construction.
⚠ **DECLARED:** this solves `(I - (φ/2)R)x = src` for **one** wire. **That is NOT F11's
`(I - Pbar + Pi)x = s`.** The two are different operators and I am **not** claiming this
computes the field equation. Reconciling them is the open question, stated as such.
⚠ Comparison figures are our own prior OOC runs on this same part.

## TAPPABILITY: every cell is a port and the tick index is the readout scale
⚑ The 120 cell pairs are exported. **The exponent IS the tick count**, so the readout shift is
known without a flag — there is no convergence detector to prune or to throttle the clock.
⚑ `zrelax9`'s detector was **34% of its carries and its entire 63-level critical path**
(62.9 MHz against the datapath's 201.8). **Not having one is a cost result, not a convenience.**
⚑ `-debug off` vs `-debug typical` have returned **opposite verdicts on identical RTL** here.
**Both are run; both must agree.**

## THE CONTROLS THAT MUST FIRE
1. **CLOSURE:** `R^10 = I` must hold on all 120 cells — the whole termination rests on it, and
   a wire of the wrong order breaks it.
2. **EXACTNESS:** the ten-term closed form must equal the iterate, and the residual
   `x - (φ/2)Rx - src` must be **zero**, not small. Host-measured at `0.000e+00`.
3. **PLANTED WIRE:** a different-order translation must **fail** to terminate at ten.
4. **ZERO SOURCE:** must stay at zero.
⛔ Exact counts on structure with `===`. **No inequality on anything structural** — this
machine is exact, so an approximate gate would misstate what was built.
⛔ **AND THE GATE GOES IN AFTER THE TRAJECTORY IS KNOWN.** Three malformed gates this watch
(signed-vs-abs, an unreachable threshold, a dead measurement window) all came from writing the
threshold before measuring the motion.

## NOT
⛔ **NO SILICON.** OOC synthesis and `xsim` only. Nothing programmed, `ring216_inj` untouched.
⛔ **STATICS.** No dynamics claim.
