# ASSESSMENT -- rtl/tb_zwire120.sv  (NEW)
`120613Z NOV 26` - HAILO, under CO order 092255Z. Companion to `.claude/assess/zwire120.sv.md`.

## WHAT IT MUST PROVE, AND THE SHAPE OF THE PROOF
The module's claim is **exactness**, not accuracy. So every gate is `===` against an **ℤ[φ]
integer pair** computed on the host in exact rational arithmetic — **no tolerance anywhere**, no
`$abs`, no epsilon. If a gate needed a tolerance, the claim would be false and the gate would be
hiding it.

## NATIVITY: compares integer pairs, never a reconstructed real
⚑ The DUT holds `(a,b)` per cell and a shared exponent. The TB compares **`a` and `b` as
integers**. ⛔ **It must NOT reconstruct `a + bφ` to a float to compare** — that is the
`'proj bits 16' while projecting IN FLOAT` defect, a column that was a lie.
⚑ The expected vectors are **emitted by the generator from `pf/`**, so the TB types no
constant it did not derive. ⚠ **DECLARED: VERIFICATION code — enters no hardware.**

## NECESSITY: no existing TB covers a 120-cell relabel fabric
⛔ `tb_zrelax9` and `tb_zprop9` are **retained** (RULE 7) and both drive **nine class values**
through a matvec. Neither can address a cell, so neither can see a wiring error. ⛔ And
`tb_zprop9` **gated a dead window** (ticks past the point delta hit the 1-LSB floor) — that
failure is why this TB's windows are set from the **measured** trajectory, not chosen first.

## LINEAR: the gates are placed where the structure says, not on a round number
⚑ **Tick 10 is the closure**, because the wire's order is 10 — the gate sits there because
`R^10 = I`, not because ten is tidy. The front gate sits at **depth 5 = the measured
eccentricity {5:120}**.
⛔ **EXACT COUNTS ON STRUCTURE, NEVER INEQUALITIES** (order 092255Z): `fold_cnt == 2` caught a
pruning bug that `>=1` and `<=2` both passed silently. Every structural gate here is `===`.

## CONTAMINATION: no SM token, and the plant is a real wire
⚑ No mass, charge, fitted coefficient, or SM name. ⚑ The **planted fault is a different
carrier element** — a translation whose order is not 10 — so the control tests the *claim*
(closure at the group order) and not a typo.
⛔ **A PASS TOKEN MUST BE A LITERAL `$display`, NEVER A TERNARY OVER STRINGS** — that coerced to
an integer and printed `6504960788430672723`, so **the token a harness greps for did not
exist.** Explicit `if/else` with two separate `$display` calls.
⛔ **AND IT MUST `$fatal` ON FAILURE.** I shipped `ck(label, True)` — a gate that cannot fail —
and a harness that printed its own warning and still exited `rc=0`.

## TAPPABILITY: both -debug modes, and a signal with no reader is a lie
⛔⛔ **`-debug off` and `-debug typical` have returned OPPOSITE VERDICTS on identical RTL in
this repo** (`fold=0 ZNT_FAIL` vs `fold=2 ZNT_PASS`): a signal with **no reader is pruned and
reads constant 0**. **BOTH modes are run and both must print the same token**, else the result
is void. ⚑ Every cell pair is read by a gate, so nothing in the fabric is prunable.

## THE CONTROLS THAT MUST FIRE
1. **CLOSURE:** at tick 10 the state must equal the ten-term closed form, `===`, all 120 cells.
2. **PLANT:** the wrong-order wire must **FAIL** — and I must see it fail, in both modes.
3. **ZERO SOURCE:** stays identically zero.
4. **FRONT:** the causal front from the lowest-index seed is `{0:1,1:12,2:32,3:42,4:32,5:1}`.
⛔ **RUN THE POSITIVE CONTROL BEFORE ANY NEGATIVE LEAVES MY MOUTH** (order). If a failing run
prints what a passing one prints, I have a ritual, not a test.

## NOT
⛔ **NO SILICON.** `xsim` only. ⛔ **STATICS.** No dynamics claim.
