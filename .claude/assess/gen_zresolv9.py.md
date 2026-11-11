# ASSESSMENT -- rtl/gen_zresolv9.py  (NEW)
`111412Z NOV 26` - HAILO, under CO order 092255Z. Companion to
`.claude/assess/zresolv9.sv.md`, which carries the full answer for the module this file emits.
CO's live order: *"I want a full engine cost number, and a test run of us against SM, and against
known measurements. And a time-to-solve / cost-to-solve estimate."*
Target repo: `~/icosian-pf2`, branch `pf2/levels`.

## WHY A GENERATOR AND NOT HAND-WRITTEN RTL
The 81 coefficients and the scale `D = 12600` are **derived from the carrier, not chosen**. Typed
by hand they become an unaudited tabulated input -- the exact defect still open against the four
`rho_hat` coefficients (round to 0.01 deg, the signature of a typed table). This derives them from
`pf.field.Carrier9` at build time and prints them as source literals, so every constant's
provenance is one `git grep` away. Same pattern as the existing `rtl/gen_zharm3.py`.

## NATIVITY: build-time exact rationals, emitting integers; the datapath has no multiplier
⚑ The generator works in `fractions.Fraction` throughout and **asserts** every emitted
  coefficient is an exact integer after scaling. **It ABORTS rather than round** -- that assert is
  the only thing standing between a float and a literal, so it is not decorative.
⚑ What it emits is adds and shifts and nothing else: `12 . Pbar` entries are **only**
  `{0,1,2,3,4,5,12}` (`3 = x+(x<<1)`, `5 = x+(x<<2)`, `12 = (x<<2)+(x<<3)`; rows 0,1 are
  `12/12 = 1`, **pure copies -- free wires**). The inverse has a **single** common denominator
  `D = 12600 = 2^3.3^2.5^2.7`, all 81 numerators integer, `max|.| = 30228` (15 bits).
⛔ **0 DSP IS NOT THE TEST** (CO). The claim is that **no runtime multiplier and no divider exist
  in the emitted datapath**, because every multiplying operand is known at elaboration. `D` is the
  **output unit**, never a division.
⚠ **DECLARED: this is HOST build code.** The adds-and-shifts question does not apply to the
  generator itself and I am not claiming it does. Nothing it computes at runtime enters hardware
  -- only the literals it prints.

## NECESSITY: checked the stack first, and two checks fired and were obeyed
⛔ **RE-DERIVATION CHECK #18 FIRED.** I was about to build and cost the down arm. `ztick8_inv.sv`
  already existed and `M137` (lines 474/687) already had it: **57 vs 56 LUT, CARRY8 0 both.**
  **Dropped, not rebuilt.**
⛔ **RE-DERIVATION CHECK #19 FIRED.** I was about to build a two-arm module. **`zpair8.sv` already
  is one**, measured **231 LUT / 49 FF / WNS +0.501** (`M137` line 1372). **Dropped, not rebuilt.**
⚑ **What is genuinely absent:** nothing in `rtl/` solves the nine-class field equation -- no
  generator emits the transport, the resolvent, the nine retention times or the character basis
  (`command grep -rl` over `rtl/`). `gen_zdot.py` emits the 9-valued **edge-overlap** shells, a
  different object from the conjugacy classes. `ztap_dot.sv` is a dot product, not a solve. So
  `pf/`'s engine core has **never** been in hardware and its plate cost is **NOT MEASURED**.

## LINEAR: holonomic -- one combinational transform, no counter, no chained powers
⚑ Emits a single matvec. **No state machine, no counter, no phase register, no index.** The datum
  is its own address: each input is wired to its own coefficient networks. There is no
  `TABLE[state]`, no runtime subscript, and nothing selects a coefficient at run time -- **the
  coefficients ARE the wiring.** `pf/sweep_vonneumann.py` will sweep the emitted file like the
  other 49.
⚠ Latency is **0 cycles (pure combinational)**; the combinational level count comes from synthesis
  and I will quote it rather than predict it. **Ticks/sec is not measured and will not be.**

## CONTAMINATION: nothing enters but the nine runtime source values
⚑ No SM token, no mass, no charge, no fitted coefficient, no ephemeris, no float literal in the
  emitted datapath, **no mass-energy equivalence** (RULES 2 and 3). The coefficients come from
  `Pbar`, built from the carrier's own conjugacy classes and the 12-element transport set --
  **content, not labels.** No name stands in for a place.
⚑ `D = 12600 = 4 . 3150` is **R40's own scale** (`3701/3150`, `-299/3150`), which
  `pf/resolvent.py` reproduces exactly. The hardware scale is the corpus's, not one I picked.
⚠ **DECLARED:** the "vs conventional" comparison uses figures **measured on this same part with
  this same tool** -- `golden_mul` runtime multiply **7,351 LUT at W=32 / 3,703 LUT at W=24**
  (M118's own correction, quoted **with** its width, because I have quoted it unqualified before).
  No spec sheet, no vendor claim, **no timed interpreter.**

## TAPPABILITY: every intermediate is a port, because an unobserved output is removable
⚑ Emits all nine outputs as **ports**. CO `092255Z`: *"no need to prune a signal that can be used
  later and is cheap."* This is a **correctness** property here: `-debug off` and `-debug typical`
  have already given **opposite verdicts on identical RTL** in this repo when a signal had no
  reader (`zpair8`'s `coincide` read X under one, 1 under the other).
⚑ It emits a **planted-fault twin** (one literal off by one) whose comparison **must** fail, and
  the TB fails the suite if the plant does **not** fire. A sweep that reports zero is worthless
  unless it can be shown to fire.
⚑ The TB checks the solve **against the operator** -- `(120.M).x == 12600.s` in integers -- not
  against a stored expected vector. **A lookup cannot satisfy a residual check**, so the gate
  cannot be passed by memorisation. Gates are **exact counts**, never inequalities (`>=1` passed
  one run silently once).

## NOT
⛔ **NO SILICON.** Emits RTL + TB only; OOC synthesis for a cost number, `xsim` for correctness.
  Nothing is programmed and `ring216_inj` is not restarted.
⛔ **STATICS ONLY.** The tick does **not** preserve class functions (118/120) -- it preserves the
  nine **isotypic blocks**. A shared index is not a shared space (retracted M161). No dynamics
  claim is made from this module.
