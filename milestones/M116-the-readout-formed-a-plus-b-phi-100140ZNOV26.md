# M116 — THE READOUT WAS FORMING `a + b·φ`, AND 29 LITERALS SHOULD NEVER HAVE EXISTED

`100140Z NOV 26` · branch `z/native-golden` · parent `20bda8c`

Work-order items 1–5 are all closed (`e20a804`, struck, `371181e`, `a8084fe`, `fe0a3e9`).
The first genuinely open item is the one I named myself in M113 and had written off as
"accumulates into a 34-bit binary word" five separate times without reading it properly.

---

## ⛔⛔⛔ WHAT IT ACTUALLY WAS — WORSE THAN I SAID, AND EASIER TO FIX

```
val = MU_DC + sum over 58 terms
```
The **even** terms select ±`MU_n` or ±2·`MU_n` off `ha[n][0]>>>1` (the a-limb).
The **odd** terms select ±`MP_n` or ±2·`MP_n` off `hb[n][0]>>>1` (the φ-limb).

**And `MP_n = round(MU_n · φ)`.** The ratios give it away: 1173/725 = 1.6179,
329307/203523 = 1.6180, 3254/2011 = 1.6181, and `(MU26, MP26) = (21, 34)` are literally
consecutive Fibonacci numbers.

⇒⇒ **Summing the MU terms and the MP terms into one word IS forming `a + b·φ`.** That is
the single thing the work order forbids in one line — *"Hardware keeps limbs integral and
NEVER FORMS `a + b·φ`"* — and M54 is the measurement behind it.

⇒ **And `MP_n` is redundant by construction.** In ℤ[φ] the weight `MU_n` is the pair
`(MU_n, 0)`, and `×φ` is `(a,b) → (b, a+b)`. So `MU_n · φ` is the pair `(0, MU_n)` — **a
relabel, free and exact.** Twenty-nine 34-bit literals existed to pre-round something that
costs nothing and is exact.

### Measured BEFORE touching anything
Lane limbs dumped **read-only** out of the running DUT:
- My model of the readout reproduces the hardware's `val` on **30/30 ticks, 0 mismatches** —
  so the reading above is not my opinion about the source.
- Worst single weight: `MU1 = −1`, `MP1 = −2` vs exact `−1.6180` ⇒ **23.6% on that weight.**
- `Σ |MP_n − MU_n·φ| = 5.9725` — pure rounding, and **identically zero in the pair form.**
- Cost in the output: **1.3968e-07 relative, mean 4.0973e-08** over 30 ticks.

⚑⚑ **That is the same order as the eccentricity quantisation I measured the same watch
(`s` to 1.2e-07 – 3.4e-07, M115).** So it was never a negligible term hiding under a floor
— **it WAS the floor.** An avoidable arithmetic error sitting exactly at the design's limit.

---

## THE CHANGE

```systemverilog
val_a = MU_DC + Σ_n MU_n · (ha[n][0]>>>1)
val_b =         Σ_n MU_n · (hb[n][0]>>>1)     // MU_n, NOT MP_n
```
Two accumulation trees of 29, **never added together**. `MP_n` deleted. The host divides
only to compare, exactly as `zpairform`'s `num` already did. `znative_top` exports
`inv3_a`/`inv3_b`; `tb_znative` and `tb_zharmrec` read **both limbs and never sum them** —
summing in a testbench would reintroduce the defect in the harness, in float.

⛔ **`val` was REMOVED, not kept alongside.** Keeping a deliberately contaminated output
"for compatibility" is how this drift survived in the first place.

### Verification
| check | result |
|---|---|
| RTL `(val_a, val_b)` vs independent host model | **0 mismatches / 30 ticks, integer-exact** |
| planted control, `MU7 +1` | **28 of 60 integers disagree** |
| planted control, `MU18 +1` | **30 of 60 integers disagree** |
| `tb_zharmrec` | ZHR_LANES 3,480 checks / 0 mismatches, fault 0 |
| `tb_znative` | ZNT_PASS, byte-identical under `-debug off` and `-debug typical` |

⚑ The like-for-like accuracy comparison was done on **the same lane state in the same run**,
not across two runs — max rel **1.3968e-07**, mean **4.0973e-08**, matching the prediction.
⛔ A first look at `ZNT_SAMPLE` suggested 4.8e-06 and I chased it: that was a **phase
mismatch** in where the TB prints, not a defect. I resolved it by measuring instead of
explaining it away.

---

## ⛔ THE AREA, AND I SAID IN ADVANCE I WOULD NOT PROMISE A WIN

| | before | after | Δ |
|---|---|---|---|
| `u_harm` LUT | 2,572 | **2,396** | **−176 (−6.8%)** |
| `u_harm` CARRY8 | 63 | **64** | **+1** |
| `znative_top` LUT | 3,934 | **3,793** | −141 (−3.6%) |
| `znative_top` CARRY8 | 153 | **154** | **+1** |
| FF | 967 | 967 | 0 |
| WNS @ 2.000 ns | +0.100 | **+0.070** | −0.030, still **MET** |

**It is a modest win, not a rout.** The add count is unchanged at 58 — I only split the tree
— so the carry chains went **up by one**, and the slack got **0.030 ns worse**. The LUT
saving comes from `MP_n` being ~1 bit wider than `MU_n`.

⇒ **The justification is exactness and nativity, not area**, and I am stating it that way
because I have been wrong on area in both directions this watch: `zseam` "saves 4 LUT" was
actually **+6** once measured in context.

⛔ **NO fmax quoted** — derate 2.49×. **NO PAR, NO BITSTREAM, NO SILICON.**

---

## STILL OPEN

1. **`golden_norm` is still not wired.** The pair is now emitted, which is the precondition
   — the normalise/exponent step is the next change, not this one. `val_a`/`val_b` are still
   fixed-point 34-bit limbs, not `(pair)/2^s` with a tracked exponent.
2. `fib_lane_shift` still carries W binary limbs.
3. `zclock4`'s 5-bit phase counter where the sheet needs 1 bit.
4. `zharmrec`'s five zero-weight lanes (MU0, MU8, MU9, MU16, MU17) still not pruned — and
   note **MU0/MU8/MU9/MU16/MU17 were the lanes whose MP was also 0**, so the pruning case is
   unchanged by this milestone.
5. Inclination and node not in RTL; the inter-body separation not built.

⚑ The assessment gate blocked me twice this watch on files with no assessment on disk
(`zharm3_bad.sv`, then `tb_zharmrec.sv`). **Both were real gaps.**
