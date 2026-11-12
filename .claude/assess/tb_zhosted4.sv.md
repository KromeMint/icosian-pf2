# ASSESSMENT -- rtl/tb_zhosted4.sv  (NEW)
`120656Z NOV 26` - HAILO, under CO order 092255Z. Companion to `.claude/assess/zhosted4.sv.md`.

## WHAT IT MUST PROVE
The module's claim is **exactness**, not accuracy: the hosted retentions are `±phi^n·2^k`, so
every gate is `===` against an **integer limb pair** computed by the generator in exact
`Q(phi)` arithmetic. **No tolerance, no epsilon, no `$abs` anywhere.** If a gate needed a
tolerance the claim would be false and the gate would be concealing it.

## NATIVITY: compares integer limb pairs, never a reconstructed real
⚑ The DUT holds `(a,b)` plus the exponent `s`; the TB compares **`a`, `b` and `s` as
integers**. ⛔ It must **NOT** reconstruct `a + b·phi` as a float to compare -- that is the
`'proj bits 16' while projecting IN FLOAT` defect, a column that was a lie.
⚑ Expected vectors are **emitted by the generator from `pf/`**, so the TB types no constant it
did not derive. ⚠ **DECLARED: VERIFICATION code -- reaches no hardware.**

## NECESSITY: no retained TB can address a hosted lane
⛔ `tb_zresolv9`, `tb_zrelax9`, `tb_zprop9` are **retained** (RULE 7) and all drive **nine
class values** through a matvec; none can address irrep 2 or 2' separately, so none can see a
lane swap. ⛔ And `tb_zprop9` **gated a dead window** (ticks past the point delta hit the 1-LSB
floor), which is why this TB's gates are placed from the **measured** values, not chosen first.

## LINEAR: the gates sit where the structure says
⚑ The identity gate is at **two stages** because `phi · phi^-1 = 1` -- not at a round count.
The product gate is at **4**, because R40 C5 at d=2 gives `d^2/(d^2-d-1) = 4` exactly.
⛔ **EXACT COUNTS ON STRUCTURE, `===`, NEVER INEQUALITIES** (order 092255Z): `fold_cnt == 2`
caught a pruning bug that `>=1` and `<=2` both passed silently.

## CONTAMINATION: no SM token, and the plant is a real alternative
⚑ No mass, charge, fitted coefficient or SM name. ⚑ The planted fault is the **Galois partner
substituted for its own partner** -- `2phi^-2` where `2phi^2` belongs. Both are legal carrier
elements and both are hosted, so the plant tests **the claim** (which lane is which irrep) and
not a typo. A swap that merely produced an illegal value would prove nothing.
⛔ **A PASS TOKEN IS A LITERAL `$display`, NEVER A TERNARY OVER STRING LITERALS** -- that
coerced to an integer and printed `6504960788430672723`, so the token a harness greps for did
not exist. Explicit `if/else`, two separate `$display` calls.
⛔ **AND EVERY GATE `$fatal`s ON FAILURE.** I have shipped `ck(label, True)` -- a gate that
could not fail -- and a harness that printed its own warning and still exited `rc=0`.

## TAPPABILITY: both -debug modes, and an unread signal is a lie
⛔⛔ **`-debug off` and `-debug typical` have returned OPPOSITE VERDICTS on identical RTL in
this repo** (`fold=0 ZNT_FAIL` vs `fold=2 ZNT_PASS`): a signal with **no reader is pruned and
reads constant 0.** **BOTH modes are run and both must print the same token**, else the result
is void. ⚑ Every lane output is read by a gate, so nothing in the datapath is prunable.

## THE CONTROLS THAT MUST FIRE
1. **LANE IDENTITY:** `x phi` then `x phi^-1` returns the input exactly, all vectors.
2. **PLANTED LANE SWAP:** must **FAIL**, and I must watch it fail, in both `-debug` modes.
3. **PRODUCT:** `tau_2 · tau_2' === 4` in integers.
4. **TRANSPARENT LANE:** irrep 5's `tau = 1` path must be bit-identical to its input.
5. **ZERO SOURCE:** stays identically zero, exponent unchanged.
⛔ **RUN THE POSITIVE CONTROL BEFORE A NEGATIVE LEAVES MY MOUTH.** If a failing run prints what
a passing one prints, I have a ritual, not a test.

## NOT
⛔ **NO SILICON.** `xsim` only. ⛔ **STATICS.** ⛔ The partial-operator caveat is reported with
every number: these are **the hosted four**, not the resolvent.
