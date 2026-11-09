# M104 — THE FLOOR WAS TRUNCATION, AND THE SUB-TICK IS LOAD-BEARING

`091832Z NOV 26` · follows M103 `1d586bd` · `run_zharmrec.sh` rc=0

---

## ⛔⛔⛔ TWO OF MY OWN CLAIMS FROM M103 ARE WITHDRAWN

### 1. "The sub-tick is absorbed and invisible for δ ≲ 2°" — WRONG, AND BACKWARDS

M103 said the correction sits under the W=24 quantisation floor and buys nothing
measurable. **That was measured in the case where `δ = 0` by construction.** The ABM
integrator steps exactly one carrier phase from `λ₀`, and the weights are fitted *at* `λ₀`,
so every evaluation point is `λ₀ + nΔ` and no sub-phase exists. **Nothing could have shown.**

In the case that actually uses it — **one periapsis-origin weight set, a function of `e`
alone, serving every epoch via `Tⁿ`** — at a 6° sub-phase:

```
uncorrected          2.291e-02
with the fold        4.070e-06
control ratio        5,630x   FIRES
```

**2.291e-02 is 460× the measured native residual against DE441 (4.93e-05 of `a`).**
⇒ **THE SUB-TICK IS LOAD-BEARING. Without it the one-weight-set-per-body architecture does
not work at all.**

⛔ **And a format bug hid this from me for a bell:** I printed the ratio as
`f"{4.93e-05/2.29e-02:.0f}x"`, which rounds 0.0022 to **"0x"**, and I read "0×" as the
signal being negligible. *A number formatted to zero digits is not a measurement.*

### 2. "The floor is quantisation" — WRONG. IT IS TAYLOR TRUNCATION.

I reported a quantisation floor that **barely moved from W=20 to W=32** (4.1e-06).
*A quantity that does not respond to the knob I am turning is not controlled by that knob.*
Turning both knobs independently, at e=0.2056, 6° sub-phase:

| W | order 1 | order 2 | order 3 | order 4 | order 5 | order 6 |
|---|---|---|---|---|---|---|
| 16 | 1.746e-03 | 8.460e-05 | 5.234e-05 | 5.234e-05 | 5.234e-05 | 5.234e-05 |
| 20 | 1.745e-03 | 6.718e-05 | 4.132e-06 | 2.758e-06 | 2.758e-06 | 2.758e-06 |
| **24** | 1.744e-03 | 6.856e-05 | 3.982e-06 | **3.383e-07** | 1.688e-07 | 1.995e-07 |
| 28 | 1.744e-03 | 6.849e-05 | 4.073e-06 | 1.539e-07 | 1.849e-08 | 1.382e-08 |
| 32 | 1.744e-03 | 6.849e-05 | 4.069e-06 | 1.523e-07 | 8.256e-09 | 1.313e-09 |
| 40 | 1.744e-03 | 6.849e-05 | 4.070e-06 | 1.521e-07 | 8.619e-09 | 3.490e-10 |

**Unquantised: order 3 → 4.070e-06, order 6 → 3.479e-10 — a factor of 11,697.** Down a
column (raising W) buys almost nothing at fixed order. Across a row (raising order) buys
everything. ⚑ *The two floors cross visibly: at W=24, order 6 is **worse** than order 5
(1.995e-07 vs 1.688e-07), because W becomes the binding constraint there.*

---

## ⚑ THE DESIGN POINT, AGAINST THE PHYSICS AND NOT AGAINST A ROUND NUMBER

Measured native residual vs DE441: **4.93e-05 … 1.69e-04 of `a`** (M98/M102).

| correction | error at W=24 | vs the physics floor |
|---|---|---|
| none | 2.291e-02 | **460× ABOVE — matters** |
| order 1 | 1.744e-03 | **ABOVE** |
| order 2 | 6.856e-05 | **ABOVE** |
| order 3 | 3.982e-06 | 12× below |
| **order 4** | **3.383e-07** | **146× below ← DEFAULT** |
| order 5 | 1.688e-07 | 292× below |
| order 6 | 1.995e-07 | worse than 5 — W=24 binds |

⇒ **Order 3 is the MINIMUM that clears the physics floor. Order 4 is the W=24 design
point.** The generator default moves 3 → 4; it is one more Laurent term in a host-side
recursion and **costs nothing in silicon**, since the whole series still folds into one
literal per lane.

⚑ **This is M56's rule applied in the opposite direction:** M56 was about not paying for
precision the physics cannot use. Here the first three orders are **beneath** what the
physics needs, so stopping at order 2 would have been under-building. **The floor to measure
against is the physics residual, not a round number I like.**

`run_zharmrec.sh` rc=0 after the change: **3,480 integer checks, 0 mismatches, fault 0,
planted control firing at 96, 2,549 LUT / 677 FF / 63 CARRY8 / 0 DSP** — unchanged, as
expected, because `δ` and the Taylor order never reach the datapath.

---

## ⛔ OPEN

- **The km-level effect of the sub-tick is still NOT MEASURED, and now I know why the
  question was ill-posed:** the benchmark fits weights at `λ₀`, so `δ = 0` by construction.
  To measure it the bench must switch to **periapsis-origin weights + `Tⁿ` + fold** — the
  configuration the sub-tick exists to serve. **That path is not built.**
- The 4.070e-06 / 3.383e-07 figures are **representation errors in `ρ⁻¹`**, not metres.
  Converting needs propagation through the integration. **NOT DONE.**
- At W=24 the order-5/6 crossover means **W and Taylor order are now coupled** — raising
  one without the other is wasted. That interaction is measured only at e=0.2056 and 6°;
  **the full surface is NOT MEASURED.**
- The ABM integrator (M98) is still host-only; 8×6 words of past-force state.
- Bench config E still runs `ρ⁻³`/`ρ⁻⁵`; **bench and RTL still disagree on the canonical form.**
- Variational form not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not carried.
  `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**
