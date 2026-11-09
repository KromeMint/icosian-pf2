# M106 — THE CANONICAL BUILD: BENCH AND RTL FINALLY AGREE

`091931Z NOV 26` · follows M105 `7281060` · `bench_zharmrec.py` rc=0, **13 of 13 gates**

---

## ⚑⚑⚑ EVERY RESULT SINCE M97, ASSEMBLED INTO ONE CONFIGURATION, MEASURED TOGETHER

For three milestones the bench's canonical path consumed `ρ⁻³` and `ρ⁻⁵` while M99 had
already proved only `ρ⁻¹` is required and the RTL emitted that form. **Config H closes
that gap.** It is, in one build:

| from | what it contributes |
|---|---|
| **M98** | ABM order 8 on the carrier, `h = ONE phase`, bootstrap start — RK4's midpoints are off the 12° lattice and cost half the resolution |
| **M99** | the reduced RHS: `ρ²·dgrav3 = (MU/(a³ρ))·[−dr + 3û(û·dr)]`, verified **1.522e-15** — one reciprocal power |
| **M100** | `ρ⁻¹` as **dense lanes**, not Newton: 2,465 LUT / 62 CARRY8 vs 8,160 / 640 |
| **M101/M102** | the fixed tick-covariant basis — weights depend only on `λ₀−ω`, origin shift is `Tᵀ`, costs 3.4% LUT |
| **M103/M104** | the sub-phase folded in **closed form** (`ρ'' = 1 − ρ` exactly), order 4 at W=24, **zero extra hardware** |
| **M105** | **one periapsis weight set per body**, carried by `Tⁿ` — no per-epoch refit |

### AGAINST WITHHELD DE441

| body-epoch | baseline A | E (`ρ⁻³`,`ρ⁻⁵`) | **H canonical** | H/E | H/A | H/`a` | rep err |
|---|---|---|---|---|---|---|---|
| Mercury 2020 | 705 km | 5,172 | **5,172 km** | 1.000 | 7.34 | 8.93e-05 | 3.05e-07 |
| Venus 2020 | 2,148 | 13,487 | **13,487** | 1.000 | 6.28 | 1.25e-04 | 1.68e-07 |
| EMB 2020 | 1,423 | 12,858 | **12,858** | 1.000 | 9.03 | 8.59e-05 | 1.03e-07 |
| Mars 2020 | 11,965 | 38,475 | **38,475** | 1.000 | 3.22 | 1.69e-04 | 1.74e-07 |
| Mercury 2010 | 2,696 | 5,303 | **5,302** | 1.000 | 1.97 | 9.16e-05 | 2.34e-07 |
| Venus 2010 | 2,146 | 5,338 | **5,338** | 1.000 | 2.49 | 4.93e-05 | 1.84e-07 |
| EMB 2010 | 4,393 | 15,544 | **15,544** | 1.000 | 3.54 | 1.04e-04 | 1.45e-07 |
| **Mars 2010** | 15,636 | 11,546 | **11,546** | 1.000 | **0.74** | 5.07e-05 | 2.35e-07 |

**`H/E = 1.000` everywhere, worst deviation 0.0003.** Residual/`a` **4.93e-05 … 1.69e-04**.
Beats bare Kepler on all 8, minimum gain **4.55×**. Mars 2010 **beats the 400-step float
baseline** at 0.74×.

⇒ **The bench's canonical configuration and the RTL now compute the same thing.** That was
the oldest open item in `STATE.md`.

---

## WHAT THE NATIVE BUILD NOW IS, END TO END

- **State**: a 600-cell label with ℤ[φ] limbs. Lane values never leave the nine shells,
  limbs in `{0,±2,±4}`, **exact in ℤ[φ] forever**.
- **Advance**: the tick. The harmonic source is a ℤ[φ] recurrence whose coefficients are
  all `±φ`, `1`, `2`, `±φ⁻¹` — **a wire, a shift, or one Fibonacci lane shift.**
  **74 adds, 0 multipliers.**
- **Epoch**: `Tⁿ` (the tick, free) + `δ` folded into literals (free). **No per-epoch refit.**
- **Clock**: E, not M. No transcendental solve.
- **Arithmetic**: the only approximation in the block is the W-bit weight literals.
- **Cost**: `2,549 CLB LUT / 677 FF / 63 CARRY8 / 0 DSP` at Mercury's eccentricity, one
  netlist source for every body, verified by **3,480 integer checks, 0 mismatches**, with a
  planted-fault control firing at 96 on every run.

---

## ⛔ WHAT IS STILL WRONG OR UNMEASURED — THE LIST HAS NOT SHORTENED MUCH

- **The native build is still 2–9× worse than the fine float baseline** on 7 of 8
  body-epochs. It wins on one. The lattice costs accuracy; M98 showed most of that was the
  integrator, and what remains is the 15-vs-400 step resolution.
- **The variational form itself is NOT in RTL.** Only the inverse power of the radius is.
  The RHS assembly, the `û(û·dr)` product and the ABM state are all host-side.
- **The ABM integrator needs 8×6 words of past-force state the RTL does not carry.** That
  is the largest unbuilt piece and it is not small.
- **Input ephemeris error NOT MEASURED** and adds at unit gain — this could dominate
  everything above and I have never bounded it.
- **GR not carried** (~480 km of Mercury's).
- The bench's `PAIRS` list is dead code (M105), left in place deliberately.
- `zshadow` measured inert. Ten arrangements and C/P/T involutions unbuilt. Corpus
  thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.** Synth→route derate on this project is 2.49×, so
  every LUT figure above is pre-route.

## REPRODUCE

```bash
python3 host/horizons/bench_zharmrec.py        # configs A-H, rc=0, 13 gates
./rtl/run_zharmrec.sh 0.0167 0.0934 0.2056     # gen -> sim (+plant) -> synth
python3 rtl/gen_zharmrec.py --selftest
```
