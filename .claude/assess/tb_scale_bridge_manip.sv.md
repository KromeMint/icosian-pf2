# ASSESSMENT -- rtl/tb_scale_bridge_manip.sv  (NEW)
`120800Z NOV 26` - HAILO, under CO order 092255Z. Companion to
`.claude/assess/scale_bridge_manip.sv.md`.

## WHAT IT MUST PROVE, AND WHAT IT MUST REFUSE TO IMPLY
The module has exactly **one** claim: **5 hops of the declared edge is one Compton, bit for
bit.** Everything else it does is a multiply by a literal. So the TB gates that identity
exactly and **gates nothing physical**, because a scaled readout is a unit conversion and
carries no information about the framework.
⛔ **THE TB MUST NOT PRINT A "PREDICTION".** If a line of its output could be read as the
framework predicting a length, the TB is lying about what the module is.

## NATIVITY: integer compares, no tolerance, no float
⚑ The mantissa is an **integer**; every gate is `===` on integers. ⛔ **No tolerance, no
`$abs`, no epsilon, and NO float anywhere in the TB** -- not even for a readout, because the
expected values are emitted as exact integers by the generator.
⚠ **DECLARED: VERIFICATION code -- reaches no hardware.**

## NECESSITY: no existing TB touches a dimensional boundary
⛔ Re-derivation checks have fired **25** times. Every TB in `rtl/` drives dimensionless
carrier data; **none of them has a metre in it**, because until now nothing in the repo held a
physical length. So this TB tests a boundary no other TB can reach.

## LINEAR: a handful of hop counts, no sequence
⚑ Combinational DUT, so the TB drives hop counts 0..5 (0..5 spans the carrier, since the
diameter is 5 and exactly one node sits there) and checks each product. No clock, no state, no
accumulation.
⛔ **NO INDEX:** the hop count is an operand, not an address, and the TB must not build a
hop-to-length table to check against -- it computes `hops * MANT` directly.

## CONTAMINATION: the quarantine is itself a gate
⚑ The TB drives **native integers** and reads **scaled** outputs. ⛔ **It must never feed a
scaled value back into a native input** -- that is the contamination path, and the TB is the
one place it would show up as a convenience.
⛔ **THE PLANT IS A WRONG CONSTANT, not a wrong wire:** a perturbed mantissa literal must fail
the 5-hop identity. That tests the **single declared number**, which is the only thing the
module actually asserts.
⛔ **A PASS TOKEN IS A LITERAL `$display`, NEVER A TERNARY OVER STRING LITERALS** -- that
coerced to an integer and printed `6504960788430672723`, so the token a harness greps for did
not exist. Explicit `if/else`. **Every gate `$fatal`s**; I have shipped `ck(label, True)`.

## TAPPABILITY: both -debug modes
⛔⛔ `-debug off` and `-debug typical` have returned **opposite verdicts on identical RTL** in
this repo (`fold=0 ZNT_FAIL` vs `fold=2 ZNT_PASS`): an unread signal is pruned and reads
constant 0. **Both modes run; both must print the same token**, or the run is void.
⚑ Every DUT output is read by a gate, so nothing is prunable. **No liveness fold is added** --
measured this watch, top-level ports are sufficient readers, and a fold would repeat a 445 LUT
mistake I just retracted.

## THE CONTROLS THAT MUST FIRE
1. **HOP IDENTITY:** `hops = 5` gives exactly the Compton mantissa.
2. **ZERO HOPS:** exactly 0.
3. **LINEARITY IN HOPS:** `hops = k` gives exactly `k x MANT` for every k in 0..5 -- an exact
   integer identity, not a trend.
4. **PLANTED CONSTANT:** a perturbed mantissa must **FAIL** gate 1, in both `-debug` modes.
⛔ **EXACT COMPARES, `===`, NEVER INEQUALITIES.**
⛔ **RUN THE POSITIVE CONTROL BEFORE ANY NEGATIVE LEAVES MY MOUTH.**
⛔ **GATES WRITTEN AFTER THE TRAJECTORY IS MEASURED.**

## NOT
⛔ **NO SILICON.** `xsim` only. ⛔ **NO PREDICTION PRINTED.** ⛔ **NO ORBIT, NO MAGNETISM, NO
CHARGE VALUE, NO SECOND SCALAR.**
