# ASSESSMENT -- rtl/gen_zrns9.py  (NEW)
`120302Z NOV 26` - HAILO, under CO order 092255Z. Companion to `.claude/assess/zrns9.sv.md`,
which carries the full argument. CO `120302Z`: *"why are we using carries to do arithmetic …
doing our math on the cell, not carrying info to external arithmetics if we can help it."*

## WHY A GENERATOR
The per-lane inverse matrices are **derived from the carrier**, not chosen: `12.Pbar` is the
incidence of the twelve translations on the nine classes, and its inverse mod each lane is a
build-time consequence. Typed by hand they become an unaudited table. This derives them from
`pf.field.Carrier9`, **asserts** each lane reproduces the exact rational numerators under CRT,
and **aborts if any lane fails** — so a wrong literal cannot reach the RTL.

## NATIVITY: build-time exact integers; the emitted datapath has no inter-lane carry
⚑ Emits **four lanes `{11,13,17,19}`, widest 5 bits**. `ztick8` reads **CARRY8 0** at 3-bit
  limbs for exactly this reason — narrow operands map into LUTs and no carry chain is built.
  **Nothing propagates between lanes, ever.** Arithmetic is local, on the cell.
⚑ `D = 12600` is **never divided by** — it is the readout label, which is all the corpus ever
  asks a scale to be. Lanes are chosen **coprime to D**; the lanes that share a factor with it
  are exactly `{2,3,5,7}`, the problem's own primes, and they are excluded by measurement.
⚑ **No iteration is emitted at all** — no step, no convergence flag, no residual floor. One
  pass, exact.
⛔ **0 DSP IS NOT THE TEST.** The claim: **no inter-lane carry, 5-bit operands, no divider,
  exact rational answer.** Synthesis measures the carries.
⚠ **DECLARED: HOST build code.** The adds-and-shifts question does not apply to the generator;
  nothing it computes at runtime enters hardware, only the literals it prints.

## NECESSITY: nothing in rtl/ uses residues, and the baselines are retained
⛔ Checked before writing (`grep -rliE "residue|crt|modul" rtl/` empty). `zresolv9` (direct)
  and `zrelax9` (iterative) are **RETAINED, not deleted** (RULE 7) — the three-way comparison
  direct / iterative / residue **is the result**.

## LINEAR: emits a parallel one-pass matvec per lane, no sequencing
⚑ Four lanes, each a 9x9 matvec against literal coefficients plus a mod-q reduction. All four
  **coresident and combinational** — no counter, no state machine, no accumulation over time.
⚑ **NO INDEX:** coefficients are wiring, no `TABLE[state]`, no runtime subscript. The mod-q
  reduction is a function **of the datum itself**, not a name-addressed lookup.

## CONTAMINATION: only the nine source values enter
⚑ No SM token, no mass, no charge, no fitted coefficient, no float in the emitted datapath, no
  mass-energy equivalence (RULES 2, 3). Operator from the carrier's own conjugacy classes and
  the 12-element transport set.
⚠ **DECLARED, the one judgement call:** the four lanes are **chosen**, not derived. Their
  constraints are forced (coprime to D; product 46,189 > 2·max|numerator| = 29,608) but the
  specific four are mine. **I do not claim the carrier selects them.** It does supply the
  primes they must avoid.

## TAPPABILITY: residues are a complete representation, so every lane is a port
⚑ Emits all four lanes' nine residues **and** the CRT reconstruction. Tapping a residue vector
  loses nothing; the CRT is needed only at readout, exactly where the corpus puts its shift.
⚑ Emits a **planted-fault twin** and a **bad-lane control** (a modulus sharing a factor with D
  must FAIL), and the TB fails if either does not fire. Runs under **both** `-debug` modes.

## NOT
⛔ **NO SILICON.** Emits RTL + TB; OOC synthesis for the cost, `xsim` for correctness.
⛔ **STATICS only.** No dynamics claim.
