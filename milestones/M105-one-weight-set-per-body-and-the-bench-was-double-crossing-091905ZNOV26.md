# M105 — ONE WEIGHT SET PER BODY, AND THE BENCH HAD BEEN DOUBLE-CROSS-PAIRING

`091905Z NOV 26` · follows M104 `f90e91b` · `bench_zharmrec.py` rc=0, 11/11 gates

---

## ⚑⚑⚑ THE ARCHITECTURE IS CONFIRMED END TO END AGAINST REAL DE441

**One periapsis-origin weight set per body — a function of `e` alone — carried to an
arbitrary epoch by `Tⁿ` for the whole phases and the Taylor fold for the sub-phase:**

| body-epoch | n phases | sub-phase | E (λ₀-fitted) | **G (periapsis)** | G/E | rep err |
|---|---|---|---|---|---|---|
| Mercury 2020 | 15 | 6.016° | 5,172 km | **5,173 km** | 1.000 | 1.369e-06 |
| Venus 2020 | 19 | 4.903° | 13,487 | **13,487** | 1.000 | 1.180e-07 |
| EMB 2020 | 29 | 8.771° | 12,858 | **12,858** | 1.000 | 1.982e-07 |
| Mars 2020 | 20 | 2.325° | 38,475 | **38,475** | 1.000 | 2.021e-07 |
| Mercury 2010 | 0 | 2.577° | 5,303 | **5,304** | 1.000 | 2.315e-07 |
| Venus 2010 | 11 | 10.599° | 5,338 | **5,338** | 1.000 | 1.609e-07 |
| EMB 2010 | 29 | 9.292° | 15,544 | **15,544** | 1.000 | 2.243e-07 |
| Mars 2010 | 11 | 5.046° | 11,546 | **11,546** | 1.000 | 2.042e-07 |

**Worst deviation 0.01%, across sub-phases 2.3°–10.6° and `n` from 0 to 29.** Residual/`a`
**4.93e-05 … 1.69e-04**, identical to the λ₀-fitted configuration. **rc=0, 11 of 11 gates.**

⇒ **There is no per-epoch refit anywhere in the build.** The epoch decomposes into `Tⁿ`
(free, the tick) and `δ` (free, folded into the literals). The weights depend on the body,
not the launch.

---

## ⛔⛔⛔ AND IT TOOK THREE WRONG DIAGNOSES TO GET THERE — ALL THREE WORTH RECORDING

Config G first read **1.0e+51 km** and representation errors of **6.4e-01**.

### Wrong diagnosis 1 — "the sign convention"
Real, and worth fixing, but **not the cause**. `LaneModel.weights()` uses
`tru = rho ** (-power)`, so `weights(…, 3)` means `ρ⁻³`; my new `weights_periapsis()` used
`rho ** (+power)` with the **same argument name**. *Two methods on one class with opposite
conventions for one parameter* — M97's "two scales in one file" again. Fixed, and a
convention gate added that compares the **targets** the two build, not their outputs,
because a shared bug would cancel. ⛔ **The error barely moved: 6.43e-01 → 7.46e-01, and
the new assert did not fire.** That is what told me the sign was not it.

### Wrong diagnosis 2 — "the fold fails for `ρ⁻³`"
I had verified the fold on `ρ⁻¹` and **assumed** it carried to `ρ⁻³`, whose derivatives
grow like `p(p+1)…`, so I expected a shrinking Taylor radius. **Measured, it does not fail:**

```
e=0.2056, order 4, n=0          rho^-1      rho^-2      rho^-3      rho^-5
  delta 1.000d                1.937e-11   7.248e-11   1.776e-10   6.206e-10
  delta 2.577d                2.209e-09   8.252e-09   2.018e-08   7.068e-08
  delta 6.000d                1.521e-07   5.660e-07   1.379e-06   4.849e-06
```

**`ρ⁻³` at the failing δ reads 2.018e-08, not 0.75.** The power dependence is real but mild
(≈7× per two powers). ⚑ *The useful outcome of a measurement can be that my suspect is
innocent.*

### ⛔⛔⛔ The actual cause — THE BENCH HAD BEEN DOUBLE-CROSS-PAIRING SINCE M100

```
G.lane_table lanes            : 132     (includes CROSS pairs since the M97 fix)
G.lane_matrix rows            : 133
G.canonical_basis indices max : 121
bench LaneModel.D rows        : 1585    <-- 132 lanes x 12 pairs + 1
```

When M97 found that the self-dot is even and the sines must come from cross-dots, I added
the cross pairs **inside `G.lane_table`** — where the bench's `LaneModel` had *already*
been adding them with its own `PAIRS` loop. **The bench cross-paired an already
cross-paired set.** 1,585 rows where 133 is right.

**Nothing caught it for five milestones**, because the bench's own greedy `weights()`
selects over its own `D` and still produces correct physics from a redundant basis. It only
surfaced when `canonical_basis()` indices — built against the 133-row matrix — were applied
to the 1,585-row one: **indices from one matrix used on another.**

⇒ Fixed by making `G.lane_matrix` the **single source of truth**, with
`assert D.shape[0] == len(lanes) + 1`. The RTL-faithfulness check stays: every lane is
re-derived from its seeds by its own ℤ[φ] recurrence, which is what the registers do.

⚑ **THE LESSON: a duplicated construction can be silently harmless until something tries
to index across it.** The redundancy was invisible to every gate I had, because every gate
was internally consistent with whichever matrix it used.

---

## ⛔ OPEN

- The representation errors (1.2e-07 … 1.4e-06) are **in `ρ⁻ᵖ`, not metres.**
- Config G still routes through `integrate_abm`, which consumes `ρ⁻³` **and** `ρ⁻⁵` —
  **M99 proved only `ρ⁻¹` is required.** G and F are both green but they are not the same
  datapath, and **the RTL emits the `ρ⁻¹` form while the bench's canonical config does not.**
  That disagreement is now three milestones old.
- The bench's `PAIRS` list is now **dead code** — left in place rather than deleted this
  watch, so the change is one idea at a time.
- The ABM integrator (M98) is still host-only; 8×6 words of past-force state.
- Variational form not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not carried.
  `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
python3 host/horizons/bench_zharmrec.py     # configs A-G, rc=0, 11 gates
```
