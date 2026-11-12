# ASSESSMENT -- rtl/zrns9.sv  (NEW)
`120302Z NOV 26` - HAILO, under CO order 092255Z.
CO `120302Z`: *"why are we using carries to do arithmetic, are we certain there is no native
structural solution that doesn't fucking rely on vonneumann considering we are building a
fabric that ISN'T that? It isn't so much about making it small as it is about making it
NATIVE, doing our math on the cell, not carrying info to external arithmetics if we can
help it."*
Target: `~/icosian-pf2`, branch `pf2/levels`.

## THE ANSWER TO HIS QUESTION IS YES, AND IT IS MEASURED
**The carry chain was never required by the physics. It came from my choosing a positional
binary word.** Three RTL attempts all carried, for the same reason:
`zresolv9` 12,736 LUT / 2,523 CARRY8 · `zrelax9` first form 5,659 / 658 · `zrelax9` after the
group-action fix and the carry-free detector 2,340 / 237. Every one of those 237 remaining
carries is a **40-bit positional add**. The width was the lever I kept reaching for, and the
**representation** was the actual variable.
⇒ **MEASURED, exact:** carrying the nine class values as **residues modulo four lanes
`{11,13,17,19}`** — chosen coprime to the solve's own denominator `D = 12600` — reproduces
`x[0] = 14804/12600 = 3701/3150`, **R40's defect, EXACTLY**, with all nine numerators
identical to the rational solve. **Widest lane: 5 bits.**

## NATIVITY: no carry crosses a lane, and the iteration disappears entirely
⚑ **Each lane is 5 bits.** `ztick8` reads **CARRY8 0** at 3-bit limbs for exactly this reason:
  narrow operands map into LUTs and no carry chain is built. Arithmetic happens **inside a
  lane, on the cell** — nothing propagates between lanes, ever. That is the fabric answer,
  not a smaller von Neumann datapath.
⚑ **The coefficients are the group action, reduced.** `12.Pbar` is the incidence of the twelve
  translations on the nine classes — entries `{0,1,2,3,4,5,12}`, every row summing to 12.
  Reduced mod a 5-bit lane they stay tiny. No literal is inflated by a scale I invented; the
  `120` and the `10` of the previous attempt are gone.
⚑ **D = 12600 is never divided by.** It is the **readout label**, which is precisely what the
  corpus says a scale is. Choosing the lanes coprime to D is what makes this legitimate: the
  lanes that share a factor with D are exactly `{2,3,5,7}` — the problem's own primes — and
  those are excluded, measured and stated.
⚑ **THE ITERATION IS GONE.** No step size, no convergence detector, no residual floor, no
  MAXIT, no approximation. `zrelax9` needed 98 cycles and converged only to within one step
  quantum; this is one pass and exact.
⛔ **0 DSP IS NOT THE TEST.** The claim is specific and falsifiable: **no carry propagation
  between lanes, 5-bit operands, no divider, and an EXACT rational answer.** Synthesis
  measures the carries; the host measurement above already fixes exactness.

## NECESSITY: three prior attempts are retained as the measured baseline
⛔ Re-derivation checks have fired 22 times. Checked: nothing in `rtl/` uses residue lanes
  (`grep -rliE "residue|crt|modul" rtl/` is empty). `zresolv9` and `zrelax9` both solve the
  same equation and are **RETAINED, not deleted** (RULE 7) — the three-way comparison
  direct / iterative / residue **is the result**, and deleting either would destroy it.
⚑ `pf/resolvent.py` and `pf/field.py` remain the exact-arithmetic witnesses, untouched. The
  host CRT check above agrees with both.

## LINEAR: one pass, nine lanes-worth of local matvec, no sequencing at all
⚑ **No iteration, no counter, no state machine, no accumulation over time.** Each lane
  computes a 9x9 matvec against **literal** coefficients and reduces mod q. That is
  combinational and parallel across all four lanes — **coresident, which is the architecture.**
⚑ **NO INDEX.** Coefficients are wiring. There is no `TABLE[state]`, no runtime subscript, and
  nothing selects a coefficient at run time. `pf/sweep_vonneumann.py` will sweep it.
⚠ The mod-q reduction is a small bounded map on a 10-bit product. It is **not** a lookup
  addressed by a name — it is a function of the datum itself, which is the "datum is its own
  address" reading.

## CONTAMINATION: only the nine source values enter
⚑ No SM token, no mass, no charge, no fitted constant, no float, **no mass-energy
  equivalence** (RULES 2, 3). The operator comes from the carrier's own conjugacy classes and
  the 12-element transport set.
⚠ **DECLARED — the one judgement call:** the lanes `{11,13,17,19}` are **chosen**, not derived
  from the carrier. Their constraints are forced (coprime to D, product > 2.max|numerator| =
  29,608), but the specific four are mine. **I am not claiming the carrier selects them.** The
  carrier does supply the primes they must AVOID: `120 = 2^3.3.5` and `D = 2^3.3^2.5^2.7`.
⚠ **DECLARED:** comparison figures are our own prior OOC runs on this same part.

## TAPPABILITY: the residues ARE the state, so every lane is a port
⚑ All four lanes' nine residues are exported, plus the CRT-reconstructed numerators. A residue
  vector is a complete representation — **nothing is lost by tapping it**, and the CRT is
  needed only at readout, exactly as the corpus puts its shift at readout.
⚑ `-debug off` and `-debug typical` have returned **opposite verdicts on identical RTL** here.
  **BOTH ARE RUN AND BOTH MUST AGREE.**

## THE CONTROLS THAT MUST FIRE
1. **PLANTED COEFFICIENT:** one entry of the per-lane inverse off by one must change the
   reconstructed answer.
2. **A BAD LANE:** a modulus sharing a factor with D (e.g. 7) must **fail** to reproduce the
   answer — that is what justifies the coprimality condition rather than assuming it.
3. **ZERO SOURCE:** must give zero in every lane and must not match the defect answer.
4. **EXACT COUNTS:** the reconstruction is compared to the rational numerators with `===` on
   all nine. **No inequality anywhere** — this solve is exact, so an approximate gate would be
   a lie about what was achieved.

## WHAT THIS IS NOT
⛔ **NO SILICON.** OOC synthesis and `xsim` only. Nothing programmed, `ring216_inj` untouched.
⛔ **STATICS.** The tick does not preserve class functions (118/120). No dynamics claim.
⛔ It does **not** make the previous modules wrong to have built — they are the baseline that
  makes this number mean something.
