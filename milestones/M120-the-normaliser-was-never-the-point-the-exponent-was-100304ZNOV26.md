# M120 — THE NORMALISER WAS NEVER THE POINT. THE EXPONENT WAS.

`100304Z NOV 26` · branch `z/native-golden` · parent `27d4648`

"Wire `golden_norm` into `zharmrec`'s readout" has sat on my open list in **M113, M116,
M117 and M118**. This watch I asked the question the gate exists to force — *would it ever
fire?* — before building it.

---

## ⛔⛔⛔ THE ANSWER IS NO. NECESSITY FAILS, AND I AM SAYING SO INSTEAD OF BUILDING IT.

Measured on the real magnitude pair, dumped **read-only** from the running DUT over 30 ticks:

| | fires | max successive halvings |
|---|---|---|
| **`zharmrec` magnitude** | **8 of 30 = 26.7%** | **4** |
| pair form (M117, for comparison) | 116 of 180 = 64.4% | 13 |

And `golden_norm` is an **eight-lane** module: feeding it a **two-lane** value wastes six
lanes of mux, at W=34 rather than 18. M117 priced one stage at **195.25 LUT** on 8 lanes at
W=18 — here it would cost **more** and buy **less**.

⇒ **That is decoration, not nativity.** The gate's own closing instruction applies verbatim:
*"If the honest answer to NECESSITY is 'the geometry already has it', the correct action is
NOT to write the file. It is to say so and stop."*

⇒ **Removed from the open list permanently, with the number, so the next watch does not
rebuild it.**

---

## ⚑⚑⚑ BUT THAT REFRAMES THE DEFECT, AND THE REFRAME IS THE RESULT

The magnitude was never contaminated because it was **unnormalised**. It was contaminated
because it was **a mantissa with no exponent** — a bare integer whose scale lived *only in a
comment* (`// rho**power, Q24`). **A NAME standing in for a PLACE**, which is the exact
contamination class the assessment stack exists to catch, hiding in a header I had read
dozens of times.

And the scale was already there. **Verified, not assumed:** tick 0 reads
`(13931883, 1637384)` = 16581226, and

| | |
|---|---|
| / 2²⁰ | 15.813 |
| / 2²² | 3.953 |
| **/ 2²⁴** | **0.988** |
| / 2²⁶ | 0.247 |

`ρ^power` for ρ near 1 must be near 1 ⇒ **Q24, exactly as the header said.**

### Making it explicit is FREE — and that is measured, not argued

| | LUT | CARRY8 | FF | DSP | WNS |
|---|---|---|---|---|---|
| M117, NORM=1 | 3,983 | 160 | 967 | 0 | +0.070 |
| **+ `val_e` / `inv3_e`** | **3,983** | **160** | **967** | **0** | **+0.070** |

**Byte-identical.** *"A constant is free only as a literal in the source"* has cost me
410 LUT, 597 LUT and a retracted recommendation across M50–M53. **Here it finally cuts in
my favour: a literal output is 0 LUT.**

---

## ⇒⇒ THE THING I HAD BEEN GETTING WRONG FOR FIVE MILESTONES

**`s1·s2` is an exponent add because THE EXPONENT EXISTS — not because a normaliser runs.**

I had conflated "the amplitude is an exponent, not a mantissa" with "wire in
`golden_norm`," and so carried a build item through four milestones that measurement now
says is not worth 195 LUT. The normaliser *maintains* the limbs; the **exponent** is what
makes the arithmetic native. Those are different facts and I merged them — the same shape of
error as merging *"not consumed yet"* with *"not needed"* in M112.

⚑ M119 already pointed at this and I did not see it: `golden_norm` converts limb magnitude
into exponent spread, and **the exponent spread is what the real solar system actually
needs 3 bits of.** The exponent is load-bearing. The normaliser is a maintenance device
whose value depends entirely on whether anything accumulates.

---

## VERIFICATION

| check | result |
|---|---|
| `ZNT_SCALE` — exact gate on the literal | `inv3_e = 24`, exact |
| `tb_znative` | **ZNT_PASS**, 10 lines byte-identical under both `-debug` settings |
| `tb_zharmrec` | ZHR_LANES 3,480 checks / 0 mismatches, fault 0 |
| area/timing cost of the change | **0 LUT, 0 CARRY8, 0 FF, 0 ns** |

⚑ The scale is gated with an **exact equality** (`inv3_e !== 24` fails), not a range — if it
ever varies, something has turned a constant into logic, and an inequality would not notice.

⚑ `ZNT_SAMPLE` now prints `inv3=(13931883,1637384)/2^24  znum0=2048,0/2^10` — **both
readouts carry their scale**, so neither is a number whose meaning lives in prose.

---

## STILL OPEN

1. **Nothing bounds the exponent spread** (M119). `zsep` reports it via `ovf`; no caller
   enforces it. This is now the binding constraint on the whole arithmetic.
2. `zsep` is not instantiated in `znative_top` — the top carries one body's amplitude.
3. `fib_lane_shift` still carries W binary limbs, and its `len` **is** a counter standing in
   for an exponent. ⛔ Same defect class as the one just fixed here — but it is a **counter**,
   not a missing literal, so the fix is not the same and I am not assuming it is.
4. `zclock4`'s 5-bit phase counter where the sheet needs 1 bit.
5. `zharmrec`'s five zero-weight lanes (MU0/8/9/16/17) not pruned.
6. **NO PAR, NO BITSTREAM, NO SILICON.**

⛔ **CLOSED, DO NOT REOPEN:** "wire `golden_norm` into `zharmrec`." Measured 26.7% firing,
max 4 halvings, 195+ LUT per stage. The answer is no.

Health this watch: both buses clean, **with a planted control**.
