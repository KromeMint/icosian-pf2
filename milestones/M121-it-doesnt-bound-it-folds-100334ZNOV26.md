# M121 — "IT DOESN'T BOUND IT FOLDS" — M119's BINDING CONSTRAINT RETRACTED

`100334Z NOV 26` · branch `z/native-golden` · parent `17de21f`

CO, one line: *"it doesn't bound it folds...."*

In M119 I measured that upward exponent alignment overflows at a mismatch of 12 and wrote:
**"nothing bounds the exponent spread — this is now the binding constraint on the whole
arithmetic."** That is **retracted**. It was never a constraint.

---

## ⛔⛔⛔ THE MEASUREMENT

`|d|²` in exact integers, computed **in full** versus with the **far body dropped entirely**:

| exponent spread m | relative difference |
|---|---|
| 0 | 5.000e-01 |
| 4 | 3.891e-03 |
| 8 | 1.526e-05 |
| **12** | **5.960e-08** |
| 16 | 2.328e-10 |
| 24 | 3.553e-15 |
| 30 | **0.000e+00 exactly** |

The difference falls as **2^(−2m)**.

⇒⇒ **`zsep` overflows at mismatch 12. At mismatch 12 the far body contributes 5.96e-08 of
the answer. THE TWO COINCIDE.** The term I was overflowing in order to represent is the
term that has already left the result.

⇒ And 5.96e-08 is **below the amplitudes' own quantisation floor** — `s` to 1.2e-07…3.4e-07
(M115), `a` to 3.1e-08…1.5e-07 (M119). **So the fold is not an approximation I chose; it is
under the representation's existing error.**

⇒ **The threshold is therefore not a free parameter.** It is `W/2`, where the two measured
limits meet: overflow begins there and the dropped term passes under the floor there. A
threshold I picked by taste would be a fitted constant; this one is where the physics and
the width agree.

---

## ⛔ TWO WRONG GUESSES BEFORE THIS ONE — recorded so I don't repeat them

1. **"Fold the exponent into the limbs."** `φ^m` **is** exactly `(F(m−1), F(m))`, verified to
   the float floor (rel err 0.0e+00 at m=1 rising only to 2.0e-15 at m=60). But the limbs
   **grow at 0.667 bits/rung**. Not a fold.
2. **"Fold DOWN the conjugate ladder instead of shifting up."** `×φ⁻¹ = (a,b)→(b−a,a)` **is
   exact** — 0 mismatches over 6,561 pairs on the round trip, where a dyadic `>>1` loses a
   bit. **A real and useful fact.** But measured: the limbs grow **identically** in both
   directions. Not a fold either.

⇒ **The fold is not in the arithmetic. It is in the physics: a body far enough away is not
in the answer.** I was looking for it in the number representation three times before
looking at what the number was for.

---

## WHAT WAS BUILT

```
folded  = (|e1 - e2| >= W/2)
```
When folded, the far body is **not aligned at all** — it is fed zero. That is what removes
the overflow: **there is no wide shift left to overflow.** `|d|² → ρ_near²`, and `esep`
tracks the near body's own exponent.

| gate | result |
|---|---|
| folds at **exactly** W/2 = 12 | folded-too-early **0**, failed-to-fold **0** |
| `ovf` from alignment | **never fires** (was k=12) |
| folded value | `\|d\|² == ρ_near² = (58,51)`, `esep=0`, `folded=1` |
| the four original closed forms | all still PASS |
| planted table control | still caught on **exactly 3** gates |

⚑ The gates are **exact counts on both sides of the boundary** — "too early" and "too late"
are counted separately, so a fold at 11 or 13 fails. An inequality would pass both.

### ⛔ TWO CAVEATS I AM STATING RATHER THAN LETTING THE PHRASING IMPLY

1. **"One multiply instead of two" is true of the MATH, not the NETLIST.** Measured: `u_sq`
   3,597 LUT and `u_cr` 3,703 LUT are **unchanged**. The far body is fed zero, so `u_cr`
   multiplies by zero rather than being removed. The fold cost **+82 LUT / +1 CARRY8**
   (8,381 → 8,463, +1.0%). **It buys correctness, not area.**
2. **The fold uses the exponent as a magnitude proxy.** That is only valid if the limb pairs
   are normalised to a comparable range — `golden_norm`'s job. A caller handing in a fine
   exponent with tiny limbs would make the fold keep the **wrong body**. The dependency is
   real and **not enforced** in `zsep`.

⛔ `WNS_zsep` is **blank — NOT MEASURED**, not zero: `zsep` is purely combinational (0 FF),
so there are no register-to-register paths.

---

## STILL OPEN
1. The fold's magnitude-proxy dependency on normalised limbs is **not enforced**.
2. `zsep` is not instantiated in `znative_top` — the top carries one body's amplitude.
3. `fib_lane_shift` still carries W binary limbs; its `len` is a counter.
   ⚑ **But note finding (1) above: `×φ` and `×φ⁻¹` are BOTH one exact add, round-tripping
   0/6,561.** That is the mechanism `fib_lane_shift` already implements, so the "counter
   standing in for an exponent" verdict I wrote in M120 needs re-examining before I act on
   it — I have been wrong about a module's necessity four times this way.
4. `zclock4`'s 5-bit phase counter; `zharmrec`'s five zero-weight lanes.
5. **NO PAR, NO BITSTREAM, NO SILICON.**

Health this watch: both buses clean, with a planted control.
