# ASSESSMENT -- rtl/tb_zpfphys.sv  (NEW)
`120730Z NOV 26` - HAILO, under CO order 092255Z. Companion to `.claude/assess/zpfphys.sv.md`.
CO: *"are you finished or some'"* -- no, because `zpfphys` was committed with **no testbench**,
so every number I reported about it is **structural** (wiring + area) and not a statement that
the stack functions. This closes that.

## WHAT IT MUST PROVE, AND WHAT IT MUST NOT CLAIM
⚑ The top's job is to carry **real carrier data** through nine blocks at once and have every
block's output be the one its own standalone TB already certifies. So the TB drives **actual
120-node carrier limbs**, not random stimulus, and checks the outputs that are **derivable**:
`zdot`'s nine-valued dot, `zforce_class`'s class off the w limb, the four sector `b_zero`
flags, `zeweak`'s Y6 range/grading, `zcolour`'s one-operation maps and norm, `zhosted4`'s two
lanes.
⛔ **IT MUST NOT CLAIM A PHYSICAL RESULT.** This is an operator stack. No force magnitude, no
charge value, no prediction. The measurement numbers are `host/predictive_bench.py` (11/11).

## NATIVITY: integer limb comparisons only
⚑ Every expected value is an **integer ℤ[φ] limb pair** derived in exact arithmetic and
emitted as a literal vector; the TB compares integers with `===`. ⛔ **No float, no tolerance,
no `$abs`, and NO reconstruction of `a + b·phi` as a real** -- that is the `'proj bits 16'
while projecting IN FLOAT` defect, a column that was a lie.
⚠ **DECLARED: VERIFICATION code -- reaches no hardware.**

## NECESSITY: nine passing sub-TBs do not test a top
⛔ Re-derivation checks have fired **25** times, so explicitly: `tb_zdot`, `tb_zforce_class`,
`tb_zforce4`, `tb_zeweak`, `tb_zcolour`, `tb_zhosted4` all exist, all pass, and are
**RETAINED** (RULE 7). **None of them can see a wiring error**, which is the only new failure
mode a top introduces -- a limb routed to the wrong port, a sector parameter crossed, a clock
not reaching a block. ⇒ **This TB exists for the wires, not the blocks.**
⛔ **AND IT EXISTS BECAUSE THE TOP ALREADY FAILED ONCE IN A WAY SYNTHESIS CAUGHT AND NO SUB-TB
COULD:** my `live` XOR fold was a parity bit, six of nine instances lost their hierarchy, and
`zforce4`'s `v[]` limbs read *"unconnected or has no load."* **Area reporting caught that;
nothing functional was watching.**

## LINEAR: drives the tick, does not walk a counter
⚑ `zeweak` and `zcolour` are **clocked**; the TB advances **one `tick_en`** and checks the
grading moves by one, with `y6` taken mod 3 and mod 2 as the two gradings -- **not** indexed
out of a table. ⚑ The combinational blocks are checked **per-vector**, no accumulation.
⛔ **`dot_shell` MUST INDEX NOTHING, and the TB must check that too** -- it is exported for
observation only, and a text check asserts no array in `zpfphys.sv` is subscripted by it.

## CONTAMINATION: no SM token, and the plants are real alternatives
⚑ No mass, charge, fitted coefficient, SM name, or mass-energy equivalence.
⛔ **THE PLANTS MUST BE WIRING FAULTS, because wiring is what is under test:**
 1. **w-limb swap** -- feed `v[7],v[6]` to `zforce_class` instead of `v[6],v[7]`. Both are
    legal limbs, so this tests the *route*, not a typo.
 2. **sector crossing** -- read sector 5's output where sector 4's belongs. ⚠ **Sectors 3 and
    6 are the SAME FIELD** (`g6 = g3 + 2·1`, and synthesis independently gave both 28 LUT), so
    a 3↔6 swap is **NOT a valid plant** and must not be used -- it would be invisible, and I
    would have built a control that cannot fire.
 3. **hosted lane swap** -- `2phi^-2` where `2phi^2` belongs (already fires in `tb_zhosted4`).
⛔ **A PASS TOKEN IS A LITERAL `$display`, NEVER A TERNARY OVER STRING LITERALS** -- that
coerced to an integer and printed `6504960788430672723`. Explicit `if/else`. **Every gate
`$fatal`s**; I have shipped `ck(label, True)`.

## TAPPABILITY: both -debug modes, and this top is the worst case for pruning
⛔⛔ **`-debug off` and `-debug typical` have returned OPPOSITE VERDICTS on identical RTL in
this repo** (`fold=0 ZNT_FAIL` vs `fold=2 ZNT_PASS`). In a nine-block top an unobserved block
reads **constant 0** and its gates can *pass vacuously on zeros*. **BOTH modes run; both must
print the same token; and the zero-input vector must NOT be the only vector**, or a fully
pruned design would pass every gate.
⚑ Every checked signal is a top-level port, so the TB is itself the reader.

## THE CONTROLS THAT MUST FIRE
1. **W-LIMB SWAP** must FAIL (route, not typo).
2. **SECTOR CROSSING 4↔5** must FAIL. ⚠ 3↔6 is forbidden as a plant -- same field.
3. **HOSTED LANE SWAP** must FAIL.
4. **NON-ZERO COVERAGE:** at least one vector must make every checked output non-zero, so a
   pruned block cannot pass on zeros. An **exact count** of non-zero outputs, not a threshold.
⛔ **EXACT COUNTS ON STRUCTURE, `===`, NEVER INEQUALITIES** -- `fold_cnt == 2` caught a pruning
bug that `>=1` and `<=2` both passed silently.
⛔ **RUN THE POSITIVE CONTROL BEFORE ANY NEGATIVE LEAVES MY MOUTH.**
⛔ **GATES WRITTEN AFTER THE TRAJECTORY IS MEASURED** -- three malformed gates this watch came
from the reverse order (signed-vs-abs, an unreachable threshold, a dead window).

## NOT
⛔ **NO SILICON.** `xsim` only. ⛔ **NO ORBIT**, no `|z|^-3`, no eccentricity.
⛔ **NO PREDICTION CLAIMED.** ⛔ **NO MAGNETISM** -- zero corpus content.
⛔ **GRAVITY IS CONJECTURE** by the corpus's own grading; sector 3/6 is a bracket field.
