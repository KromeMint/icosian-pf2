# M119 — ONE HEADROOM BUDGET, TWO CLAIMANTS — AND W=24 HAS 4× MARGIN ON THE REAL SOLAR SYSTEM

`100232Z NOV 26` · branch `z/native-golden` · parent `5e5c155`

M118 left "re-price `NORM` with `zsep` in the loop" as the named next item. This is that
measurement, and it produced a cleaner answer than I expected plus one finding against me.

---

## ⛔⛔ FIRST, AGAINST MYSELF: M118's "OVF never fired" WAS A WEAK ZERO

That PASS was taken with toy amplitudes — `(7,3) × (2,1)`. `golden_mul`'s `ovf` is a real
2W→W sign-extension check, so a product of two W-bit amplitudes **must** overflow somewhere.
I had reported a zero without establishing it could be anything else. Measured now:

| stimulus | `ovf` first fires at |
|---|---|
| raw limbs = 2^k on both bodies | **k = 12** (W = 24) |
| **same VALUES, magnitude moved into the exponent** | **never, across the whole width** |
| exponent **mismatch** of k, unit limbs | **k = 12** |

⇒ The zero is now controlled: `ovf` **can** fire, and the earlier pass stands only because
the inputs were small.

---

## ⚑⚑⚑ THE RESULT: ONE BUDGET, TWO CLAIMANTS

**W=24 buys exactly 12 bits of headroom, and it is spent on EITHER limb magnitude OR
exponent spread — never both.**

- **Claimant 1, limb magnitude.** `golden_norm` removes it *entirely*: the same values with
  the magnitude in the exponent **never overflow at any width tested.** That is
  `golden_norm`'s keep, measured rather than asserted — and it is the answer M117 could not
  give, because nothing accumulated there.
- **Claimant 2, exponent spread.** `golden_norm` does **nothing** for this, and worse:
  **normalising two bodies independently can INCREASE the spread**, because each lands on
  its own exponent.

⛔⛔ **AND THAT IS A HAZARD IN MY OWN DESIGN, WHICH I HAD WRITTEN A COMMENT ABOUT INSTEAD OF
MEASURING.** `zsep` aligns exponents **upward** (`ecommon = max`, shift the coarser up) and I
justified it in the source with *"shifting the finer one DOWN would throw away exactly the
bits golden_norm just worked to expose. Align upward or not at all."* That presented upward
alignment as free. **It is not free — it overflows at a mismatch of 12 with unit limbs.** It
trades precision loss for overflow; neither is free, and the comment hid that.

⇒ It is **not** a failure, because `zsep` *reports* it through `ovf` rather than silently
wrapping — **but the caller must bound the exponent spread and nothing in the stack does
that yet.** Recorded as a limit, not papered over.

---

## ⚑⚑⚑ AND THE PHYSICS ONLY WANTS 3 BITS OF IT

Each real semi-major axis as the best **10-bit** ℤ[φ] pair over `2^WS`, so `WS` *is* the
exponent:

| body | a (km) | (SA, SB) | WS | rel err |
|---|---|---|---|---|
| MERCURY | 57,908,985.6 | (633, 701) | **35** | 9.476e-08 |
| VENUS | 108,207,621.1 | (546, 683) | 36 | 3.051e-08 |
| EMB | 149,599,477.8 | (33, 685) | 37 | 1.365e-07 |
| MARS | 227,931,379.7 | (108, 1008) | 37 | 9.273e-08 |
| JUPITER | 778,290,570.1 | (−858, 989) | **38** | 1.516e-07 |
| CERES | 414,279,781.3 | (−69, 531) | 37 | 9.314e-08 |

- **Exponent spread across the six bodies = 3 bits** (WS 35 … 38).
- **`zsep` overflow threshold at W=24 = 12 bits.**
- ⇒ **4.0× headroom, measured.**
- Raw a-ratio Jupiter/Mercury = 13.44 = **3.75 bits**, consistent with the 3-bit WS spread.

⚑ And every one of Mercury-through-Jupiter — a 13.44× range of orbital radius — lands to
**3.1e-08 … 1.5e-07 relative in TEN BITS per limb.**

⇒⇒ **W=24 IS VALIDATED AS THE DESIGN POINT FOR THE SOLAR SYSTEM, WITH 4× MARGIN, AND
WIDENING IT WOULD BE PAYING FOR HEADROOM THE PHYSICS CANNOT USE** — the M56 error class,
which has already cost me four milestones on the wrong axis.

---

## WHAT THIS SETTLES ABOUT `NORM`

**`NORM = 1` stays the right default.** The re-price does not change it:
- `golden_norm` earns its keep by converting claimant 1 into claimant 2, and claimant 1 is
  the unbounded one. One stage is what makes the exponent live.
- Deeper chains reclaim more *limb* bits, but limb bits were never the binding constraint
  once the exponent exists — and at **195.25 LUT/stage** (M117) they are not cheap.
- The binding constraint is now **exponent spread**, which no amount of `NORM` depth fixes.
  The fix for that is a **common-exponent alignment across bodies**, which is a top-level
  structural decision and is **not built**.

## STILL OPEN
1. **Nothing bounds the exponent spread.** `zsep` reports it via `ovf`; no caller enforces it.
2. `zsep` is not instantiated in `znative_top` (the top carries one body's amplitude).
3. `zharmrec`'s magnitude limbs still fixed-point 34-bit.
4. `fib_lane_shift` still binary, `len` still a counter standing in for an exponent.
5. **NO PAR, NO BITSTREAM, NO SILICON.**

Health this watch: both buses clean, **with a planted control** — not an uncontrolled zero.
