# M117 — `golden_norm` IS WIRED: THE AMPLITUDE IS AN EXPONENT. AND IT COSTS 195 LUT A STAGE.

`100157Z NOV 26` · branch `z/native-golden` · parent `396e064`

CO: *"get my golden in there dammit lol, its the key to making all general mathematics
translatable and doable in the golden arithmetic we built on."*

---

## ⛔⛔⛔ LEAD WITH WHAT CONTRADICTS THE ENTHUSIASM: TODAY IT BUYS NOTHING MEASURABLE

| NORM | top LUT | top CARRY8 | `u_pair` LUT | `u_pair` C8 | FF | WNS @ 2.000 ns |
|---|---|---|---|---|---|---|
| **0** (M116) | 3,793 | 154 | 796 | 84 | 967 | +0.070 |
| **1** ← default | **3,983** | **160** | 986 | 90 | 967 | **+0.070** |
| 2 | 4,174 | 166 | 1,177 | 96 | 967 | +0.070 |
| 4 | 4,560 | 180 | 1,563 | 110 | 967 | +0.070 |
| 8 | 5,346 | 208 | 2,349 | 138 | 967 | +0.070 |
| 13 | 6,326 | 243 | 3,329 | 173 | 967 | +0.070 |

**Dead linear: 195.25 LUT and 6.9 CARRY8 per stage.** Timing is *completely flat* — the
critical path is in `u_harm`, not here, so the chain is free in time and purely an area
spend.

**Why it buys nothing yet, stated plainly:** the raw numerator is computed at full `W=18`
**before** normalising, so reclaiming headroom afterwards does not let `W` shrink, and
**no module downstream reads the reclaimed range.** Paying 767 LUT for NORM=4 would be
buying headroom nothing consumes — **the same error class as paying for precision the
physics cannot use (M56), which cost me four milestones on the wrong axis.**

⇒ **DEFAULT SET TO NORM=1, NOT 4.** One stage is the *minimum that makes the exponent
live*: at NORM=0, `nscale` is a constant, i.e. **a label and not an exponent**. The sweep
table is in the source so the next watch re-prices instead of re-measuring.

⇒ **RE-PRICE WHEN THE SEPARATION LANDS.** That is where amplitudes *multiply* and where
`golden_norm`'s own header earns itself: *"C^n stays in W=32; unnormalized C^30 needs 61
bits."* Today there is no accumulation, so there is no growth to control.

---

## ⚑⚑⚑ WHAT IT DOES CHANGE: THE AMPLITUDE IS NOW AN EXPONENT, NOT A MANTISSA

`zpairform` emitted a numerator over a **fixed** `2^(WS+1)`. It now emits
**`(num[0:7], nscale)`** — the value is `num / 2^nscale`, with the scale **tracked**.

`golden_norm` is the CO's module, instantiated **unmodified**: if all eight lanes are even
and not all zero, shift each lane right and decrement `s`. **The value is unchanged.**

⇒ That is the architecture I had described to him and not built: **`s1·s2` is an exponent
ADD, `s²` a shift, `1/s` a negate.** A pair with an exponent, never a mantissa.

⛔ **`nscale` is not optional metadata — it is half the number.** Emitting the limbs without
it would make the value unrecoverable, i.e. strictly *worse* than the fixed scale. Both are
exported, both are read, and the oracle refuses a log line that lacks it.

⚑ **`nscale` is a genuine exponent, not a counter standing in for one** — which is exactly
the contamination `fib_lane_shift`'s `len` still has, and I am naming the contrast rather
than claiming the whole stack is clean.

---

## MEASURED BEFORE BUILDING — the question "would it ever fire?"

Run on the **1,440 real `num` integers** from M115's six-body run, on the host, before any
RTL changed:

| body | phases | fires | max successive halvings available |
|---|---|---|---|
| MERCURY | 30 | 14 | 13 |
| VENUS | 30 | 14 | 7 |
| EMB | 30 | **30** | 12 |
| MARS | 30 | 14 | 10 |
| JUPITER | 30 | 14 | 12 |
| CERES | 30 | **30** | 13 |
| **TOTAL** | 180 | **116 (64.4%)** | |

**The 18-bit numerator was carrying up to 13 bits of pure padding.** EMB and Ceres fire at
*every* phase.

⚑⚑⚑ **AND THE RTL THEN REPRODUCED THAT PREDICTION EXACTLY:**
```
ZPHYS_NORM fired per body: 14 14 30 14 14 30   (host predicted 14 14 30 14 14 30)
```
A per-body count predicted on the host before the hardware existed, matched exactly in the
hardware. That is a real gate, not a restatement.

## VERIFICATION

The check is **value invariance**, which is `golden_norm`'s own promise turned into an
integer identity with **no tolerance to tune**:
```
raw == num << ((WS+1) - nscale)      exactly
```

| check | result |
|---|---|
| value invariance, 6 bodies × 30 phases × 8 limbs | **1,440 comparisons, 0 mismatches** |
| planted control (`SA + 1` per body) | **648 of 1,440 disagree** |
| `ZPHYS_EF` (tick exactness, all 6 bodies) | 0 |
| `tb_znative` | **ZNT_PASS**, byte-identical under `-debug off` and `-debug typical` |
| exponent actually moves | `znum0` 4096→2048, `nscale` 11→10, value 2 either way |
| at NORM=4 the chain saturates | `znum0` 4096→256, `nscale` 11→7, value 2 either way |

⛔ **A bug I introduced and caught before running:** the new parse returns `(nscale, limbs)`
and I named the local `limbs` — **shadowing the module-level `limbs()` function that
`expected()` calls on the next body's iteration.** It would have `TypeError`d on body 2.
Renamed to `lb`. Found by reading the diff, not by the test.

---

## STILL OPEN — named, not buried

1. **`zharmrec`'s pair limbs are still fixed-point 34-bit.** `golden_norm` is on the pair
   form, **not** on the magnitude. Different readout, separate change.
2. `fib_lane_shift` still carries W binary limbs, and its `len` **is** a counter standing in
   for an exponent.
3. `zclock4`'s 5-bit phase counter where the sheet needs 1 bit.
4. `zharmrec`'s five zero-weight lanes (MU0/8/9/16/17) not pruned.
5. **The inter-body separation is NOT BUILT** — `|d|² = s1² + s2² − 2·s1·s2·c` with `s` on
   the exponent lane. **This is now the load-bearing next item: it is both `zdot`'s missing
   consumer and the only thing that makes the NORM spend pay.**
6. Inclination and node not in RTL.

⛔ **NO fmax quoted** — derate 2.49×. **NO PAR, NO BITSTREAM, NO SILICON.**
