# ASSESSMENT -- rtl/zprop9.sv  (NEW)
`120500Z NOV 26` - HAILO, under CO order 092255Z. CO `120530Z`: *"the build and cost it"* —
the φ/2-rate propagative fixed point. Target: `~/icosian-pf2`, branch `pf2/levels`.

## WHY THIS EXISTS: THE CORPUS GAVE THE RATE AND I HAD BEEN SEARCHING FOR IT
The Notation Reference states, verbatim: *"**Propagative tick T.** The **NON-SIMULTANEOUS,
ONE-HOP-PER-TICK** transfer (A2b) whose causal depth is the graph diameter 5… **Distinct from
ℰ; not its competitor**"* and *"the propagative tick with 5-hop causal depth (R7) and **φ/2
RELAXATION RATE**"* and *"**Graph diameter 5 (the causal depth, R7)**."*
⇒ **MEASURED: the plain fixed point `x <- Pbar.x + s` converges at exactly φ/2 per tick —
0.809016982 against φ/2 = 0.809016994 over the last 20 ticks.** No step size, no ω, no
convergence threshold. `zrelax9` carries a `K` parameter **and** a convergence detector purely
because I did not know the rate; both are deleted here.
⛔ Non-simultaneity is **AXIOM A2b**, not an optimisation I chose. And `T` is a **distinct
object from ℰ** — I had been conflating the propagative tick with the evolution tick.

## NATIVITY: honest about the one division, and it is NOT removed by the rate
⚑ `12·Pbar = Σ_s R(s)` — **twelve right-translations, each a PERMUTATION of the 120, i.e. a
RELABEL, 0 LUT.** On the nine classes it is the incidence with entries `{0,1,2,3,4,5,12}`,
every row summing to 12, CSD ≤ 2 per entry. That half is free.
⛔⛔ **BUT `Pbar` IS AN AVERAGE AND CARRIES 1/12, AND I PROVED EARLIER THAT 12 IS NOT A POWER
OF TWO TIMES A UNIT OF ℤ[φ]** (units are ±φⁿ with norm ±1, so `m = 2^k·unit` needs
`N(m) = ±4^k`; `N(12) = 144`, not a power of 4). **So knowing the rate is φ/2 does NOT make the
operator divider-free.** I am not going to claim otherwise.
⇒ What I do instead, and it stays in adds and shifts: `1/12 = (1/4)·(1/3)`, and `1/3` is the
binary series `0.01010101…`, so **`/12` is one shift plus a truncated shift-add series** —
roughly `FW/2` adds, no divider primitive. **That is a real cost and it is measured, not
waved through.**
⚑ The state is the corpus's node form: integers with a power-of-two fractional point, readout
by shift.
⛔ **0 DSP IS NOT THE TEST.** The claim: **no divider primitive, no non-power-of-two scale in
the state, and no invented step size.** Synthesis measures the carries.

## NECESSITY: three prior forms retained; this one removes two parameters, not the operator
⛔ Re-derivation checks have fired 23 times. `zresolv9` (direct), `zrelax9` (Richardson),
`zrns9` (residue) all solve the same equation and are **RETAINED** (RULE 7) — the comparison
**is** the result, and `zrns9`'s failure is part of it. Nothing in `rtl/` implements a
parameter-free φ/2 fixed point; `grep -rliE "prop|phi.?2.?rate" rtl/` finds nothing relevant.
⚑ What is genuinely new: **no `K`, no `MAXIT`, no convergence detector.** `zrelax9`'s detector
was 34% of its carries and its entire critical path; a known rate makes it unnecessary.

## LINEAR: one hop per tick, which is the axiom, not a scheduling choice
⚑ A2b says the transfer is **one hop per tick** and the causal depth is the **diameter 5**.
This module advances one tick per cycle: `x <- Pbar·x + s`. No counter addresses anything; a
tick index is a **budget**, and the geometry fixes the depth at 5 hops.
⚑ **NO INDEX.** Coefficients are wiring; no `TABLE[state]`, no runtime subscript.
⚠ Latency is reported as a **tick count**, never a time. Ticks/sec is not measured.
⛔ **AND A MEASURED NEGATIVE THAT CONSTRAINS THIS FILE:** an **in-place** sweep in causal hop
order does **NOT** converge — tested at 2⁻³, 2⁻⁴, 2⁻⁵, on the nine classes **and** on all 120
nodes, failing identically to index order. So this module uses the **simultaneous** update per
tick. The front is real in the geometry (hop census `{0:1,1:12,2:32,3:42,4:32,5:1}`, 0 of 9
classes mixing hops) but it does **not** license a Gauss-Seidel sweep, and I am not building one.

## CONTAMINATION: only the nine source values enter
⚑ No SM token, no mass, no charge, no fitted coefficient, no mass-energy equivalence
(RULES 2, 3). The operator is the carrier's conjugacy classes and the 12-element transport set.
**The rate is not a parameter — it is φ/2, read from the corpus and verified to nine digits.**
⚠ **DECLARED:** the source must be **mean-free**; without Π the operator is singular on the
constant mode. R40's defect source `(119, −1×8)` satisfies `Σ size_j·s_j = 0` exactly, and the
TB **gates** that before solving (a raw unit source drifted along the kernel in both `-debug`
modes once already).
⚠ Comparison figures are our own prior OOC runs on this same part.

## TAPPABILITY: the per-tick delta is the witness
⚑ Exports the state and the per-tick change. The **ratio** of successive deltas should read
φ/2 — that is the on-chip evidence the machine is relaxing at the rate the corpus specifies,
and it is the only such evidence. An unobserved output is removable.
⚑ `-debug off` vs `-debug typical` have given **opposite verdicts on identical RTL** here.
**Both are run; both must agree.**

## THE CONTROLS THAT MUST FIRE
1. **RATE CONTROL:** the measured decay ratio must approach **φ/2**, not an arbitrary number.
   A machine that converges at the wrong rate is not this machine.
2. **MEAN-FREE GATE:** a non-mean-free source must be **rejected** before solving.
3. **PLANTED COEFFICIENT:** one incidence entry off by one must move the fixed point.
4. **ZERO SOURCE:** must stay at zero and must not match the defect answer.
⛔ Structural comparisons with `===`; the rate is a measured ratio and is declared as such.

## NOT
⛔ **NO SILICON.** OOC synthesis and `xsim` only. Nothing programmed, `ring216_inj` untouched.
⛔ **STATICS.** No dynamics claim; the tick does not preserve class functions (118/120).
⛔ This does **not** implement A2b's one-hop-per-tick on the 120 nodes with per-node firing —
that is a larger object and it is **not built**. What is built is the nine-class fixed point at
the corpus's rate.
