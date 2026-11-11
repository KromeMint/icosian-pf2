# ASSESSMENT -- rtl/zresolv9.sv  (NEW)
`111412Z NOV 26` - HAILO, under CO order 092255Z. CO's live order: *"lets get the rtl started,
and get the native build sim'd, cost checked, and tested against both SM and physical
observation"* + *"I want a full engine cost number ... and a time-to-solve / cost-to-solve
estimate."*
Target repo: `~/icosian-pf2`, branch `pf2/levels`.

## WHAT IS OPEN AND WHY THIS FILE
`pf/` is 35 suites and 203 gates of engine with **ZERO RTL**. The arm (`ztick8` 57 LUT), the
conjugate-inverse arm (`ztick8_inv` 56 LUT) and the co-resident pair (`zpair8` 231 LUT / 49 FF /
WNS +0.501) are all built and all measured in `M137`. **The nine-channel engine core -- the thing
that actually solves the field equation -- has never been in hardware, so the engine's plate cost
is NOT MEASURED.** This file is that core.

It solves `(I - Pbar + Pi) x = s` on the nine classes, which is F11's field equation in the form
`pf/resolvent.py` and `pf/field.py` already agree on exactly (two routes, no shared code).

## NATIVITY: every coefficient is a literal integer; there is no runtime multiplier
⚑ **MEASURED, not asserted, before writing a line of RTL:**
  - `12 * Pbar` is an **integer** 9x9 matrix whose entries are drawn **only** from
    `{0,1,2,3,4,5,12}`, 31 nonzeros, rows stochastic (row sums exactly 1). Every one of those is
    a trivial shift-add: `3 = x + (x<<1)`, `5 = x + (x<<2)`, `12 = (x<<2)+(x<<3)`. Rows 0 and 1
    are `12/12 = 1`, i.e. **pure copies -- free wires, not arithmetic.**
  - The exact inverse `(I - Pbar + Pi)^-1` has a **SINGLE common denominator D = 12600 =
    2^3 . 3^2 . 5^2 . 7**, with all 81 numerators integer and `max|.| = 30228` (15 bits).
⇒ The solve is **one integer matrix-vector product by literal coefficients**, and `D` is a
  **build-time scale on the output units**. A constant is free only as a literal in the source
  (CO's rule) -- `D` never appears as a divider; it is what the output *means*.
⇒ **0 DSP is NOT my nativity claim** (CO: *"0 DSP IS NOT A NATIVITY TEST"*). The claim is
  **no runtime multiplier and no divider exist in this datapath at all**, because every operand
  that multiplies is known at elaboration. That is checkable by reading the netlist, and the
  control below makes it fire.
⚑ `D = 12600 = 4 . 3150` matches R40's own `3701/3150` and `-299/3150`, which `pf/resolvent.py`
  reproduces exactly. The hardware scale is the corpus's scale, not one I chose.

## NECESSITY: I checked the stack FIRST, and two checks fired
⛔ **RE-DERIVATION CHECK #18 FIRED.** I was about to build and measure the down arm. `ztick8_inv.sv`
  already existed, and its cost was already on disk in `M137` (lines 474/687): **57 vs 56 LUT,
  CARRY8 0 both.** Dropped, not rebuilt.
⛔ **RE-DERIVATION CHECK #19 FIRED.** I was about to build a two-arm module. **`zpair8.sv` already
  is one**, measured at **231 LUT / 49 FF / WNS +0.501** (`M137` line 1372). Dropped, not rebuilt.
⚑ **What is genuinely absent:** no module anywhere in `rtl/` solves the nine-class field
  equation. `command grep -rl` over `rtl/` for the transport, the resolvent, the nine retention
  times and the character basis returns **nothing**. `ztap_dot.sv` is a dot product, not a solve.
  This file is therefore new work, not a re-derivation.
⚠ **AND IT MAY STILL BE THE WRONG SHAPE, WHICH IS THE MEASUREMENT.** `pf/resolvent.py`'s result is
  that the solve is **nine multiplications** in the character basis. In silicon that costs **two
  character transforms (2 x 81 literal multiplies) to save 72 multiplies**, whereas the adjugate
  form here is **one transform (77 nonzero literal multiplies) and no scaling stage at all**.
  The literals differ in kind: the adjugate's are 15-bit, the character basis's are small
  algebraic units (`|chi . chi^gal| = 1`, R26). **Shift-add cost tracks the literal's CSD weight,
  not the multiply count, so which form wins is NOT deducible from the math and must be
  synthesised.** This file builds the adjugate form; the spectral form is the stated next
  measurement, not a loose end.

## LINEAR: it is a single combinational transform, no sequencing, no address
⚑ No state machine, no counter, no phase register, **no index**. The datum is its own address:
  each of the nine inputs is wired to its own 9 coefficient networks. There is no
  `TABLE[state]`, no `A[i]`, and nothing selects a coefficient at runtime -- the coefficients
  ARE the wiring. That is the von Neumann signature (`state <= TABLE[state]`) absent by
  construction, and `pf/sweep_vonneumann.py` will sweep this file like the other 49.
⚠ One combinational level-count is reported by synthesis and I will quote it rather than
  predict it; latency in cycles is 0 (pure combinational) and that is a structural fact, not a
  benchmark.

## CONTAMINATION: nothing enters but the nine source values
⚑ **No SM quantity, no mass, no charge, no fitted constant, no ephemeris, no float.** The
  coefficients are derived from `Pbar`, which is built from the carrier's own conjugacy classes
  and the 12-element transport set -- content, not labels. There is no mass-energy equivalence
  anywhere in this file (ENGINE RULE 2), and no SM token (RULE 3).
⚑ The source `s` is a **runtime input**, so nothing about the answer is baked in. The control
  below is specifically that a **wrong/zero source gives a different answer** -- the trap I fell
  into at `golden_mul_cp_CA=0_CB=0 LUT 0`, where multiply-by-zero read as free arithmetic.
⚠ **DECLARED:** the comparison numbers for "vs conventional" are **measured on this same part
  with this same tool** (`golden_mul` runtime multiply = **7,351 LUT at W=32, 3,703 LUT at W=24**
  -- M118's correction, quoted WITH its width because I have quoted it unqualified before). No
  spec sheet, no vendor claim, no timed interpreter. **Ticks/sec is not measured and will not be.**

## TAPPABILITY: every intermediate is a port, because an unobserved output is removable
⚑ CO's rule (`092255Z`): *"no need to prune a signal that can be used later and is cheap."* All
  nine outputs are ports; the nine pre-scale accumulators are exported too. This is a
  **correctness** property here, not a convenience: `-debug off` and `-debug typical` have
  already given me **opposite verdicts on identical RTL** when a signal had no reader
  (`zpair8`'s `coincide` read X under one and 1 under the other).
⇒ **THE SIM RUNS IN BOTH MODES AND BOTH MUST AGREE**, and the gate is an **exact count**
  (`mismatch == 0` and `checked == 9`), never an inequality -- `>=1` passed one run silently once.

## THE CONTROLS THAT MUST FIRE
1. **Planted coefficient fault:** one literal perturbed by 1 -> the exact comparison must FAIL.
   A suite that cannot fail is `ck(label, True)`, which I have written before.
2. **Zero source:** must give zero out and must NOT match the defect answer -- so the match is a
   property of the solve, not of the wiring.
3. **The residual check is the real gate:** `(120 . M) . x` recomputed in integers must equal
   `12600 . s` **exactly**, on every one of the nine components. This verifies the solve against
   the *operator*, not against a stored expected vector -- i.e. it cannot be satisfied by a
   lookup, which is the whole point.

## WHAT THIS IS NOT
⛔ **NO SILICON.** No bitstream, no PAR, nothing programmed, `ring216_inj` not restarted. OOC
  synthesis for a LUT/FF/DSP/BRAM number and `xsim` for correctness -- that is all.
⛔ This is the **statics** solve. The tick does **NOT** preserve class functions (118/120) --
  it preserves the nine isotypic blocks. **A shared index is not a shared space**, and I
  retracted the opposite claim. This module therefore does not evolve anything and I am not
  claiming a dynamics engine from it.
