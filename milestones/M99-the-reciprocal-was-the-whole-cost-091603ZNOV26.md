# M99 — THE RECIPROCAL WAS THE WHOLE COST, AND ρ⁻³ WAS NEVER REQUIRED

`091603Z NOV 26` · follows M97 (`47c961b`) and M98 (`d18142c`) · bench rc=0

---

## ⚑⚑⚑ M97'S SPARSITY PROBLEM IS CLOSED — IT WAS AN ARTIFACT OF EXPANDING THE RECIPROCAL

M97 measured that `ρ⁻³` needs **26 of 30** basis vectors at Mercury's eccentricity, and I
wrote: *"too close to a lookup table to call native."* That was the live open item.

**Positive powers of `ρ` are FLAT in eccentricity. Negative powers blow up. The reciprocal
is the entire cost.** Lanes needed, target 1e-8:

| e | ρ¹ | ρ² | ρ³ | ρ⁻¹ | ρ⁻² | ρ⁻³ | ρ⁻⁵ |
|---|---|---|---|---|---|---|---|
| 0.0068 | **5** | **9** | **11** | 11 | 11 | 11 | 12 |
| 0.0167 | **5** | **9** | **11** | 11 | 14 | 15 | 16 |
| 0.0489 | **5** | **9** | **11** | 16 | 17 | 18 | 18 |
| 0.0934 | **5** | **9** | **11** | 18 | 19 | 21 | 23 |
| 0.2056 | **5** | **9** | **11** | 23 | 24 | **26** | 27 |
| 0.5000 | **5** | **9** | **11** | 29 | 30 | **30** | 30 |

**`ρ³` costs 11 lanes at e=0.5 exactly as at e=0.0068.** `ρ` itself is **5 lanes to
1e-14**, flat. Nothing about the carrier was the problem; the reciprocal was.

⛔ **AND MY FIRST PROPOSED FIX DIED ON MEASUREMENT.** I reasoned that since the work order
says arithmetic is *"adds, Fibonacci lane shifts, exponent adds"*, the inversion belongs in
the φ-exponent lane, where `ρ⁻³ = φ^(−3·log_φ ρ)` is a shift and a negate. But
**`log_φ(ρ)` is not sparse either — 15 / 18 / 23 / 29 lanes, as bad as `ρ⁻³` itself.**
Measured, not assumed. The exponent lane does not rescue this.

---

## ⚑⚑⚑ THE REAL FIND: `ρ⁻³` AND `ρ⁻⁵` WERE NEVER REQUIRED

`|rr| = a·ρ` **exactly** — measured `|rr|/(a·ρ) − 1 = 4.441e-16`. So `rr = a·ρ·û`, and the
integrator already multiplies the acceleration by `ρ²`. Substituting:

```
rho^2 * dgrav3(rr,dr)
  = rho^2 * [ -MU dr/(a rho)^3 + 3 MU rr (rr.dr)/(a rho)^5 ]
  = rho^2 * [ -MU dr/(a^3 rho^3) + 3 MU a^2 rho^2 u(u.dr)/(a^5 rho^5) ]
  = (MU/(a^3 rho)) * [ -dr + 3 u (u.dr) ]
```

**Both high powers cancel. The variational RHS needs ONE reciprocal power.**

**Verified to 1.522e-15** over 6 orbits — `a` from 57.9e6 to 778e6 km, `e` from 0.0068 to
0.5, inclination 0° to 53.1° — 60 phases × 4 random `dr` each, **against `tgi.dgrav3` and
`tgi.ref_state` themselves**, not against my reconstruction of them. *(M97's lesson: a
control built from the object under test is not a control.)*

Two controls, both firing:
- coefficient `1` instead of `3` → **9.477e-01**
- `ρ⁻²` instead of `ρ⁻¹` → **1.029e-01**

---

## THE RECIPROCAL AS NEWTON, ON A SPARSE ρ

`y ← y(2 − ρy)`, quadratic, **seeded `y₀ = 1`** because `ρ ∈ [1−e, 1+e]` and `e ≤ 0.21` for
every real planet. Two multiplies and one subtract per step.

| e | ρ⁻¹ dense lanes | ρ sparse lanes | Newton steps to 1e-10 | final rel err |
|---|---|---|---|---|
| 0.0068 | 11 | **5** | 3 | 5.551e-16 |
| 0.0167 | 11 | **5** | 3 | 5.884e-15 |
| 0.0489 | 16 | **5** | 3 | 3.407e-11 |
| 0.0934 | 18 | **5** | 4 | 4.441e-16 |
| 0.2056 | 23 | **5** | 4 | 1.260e-11 |
| 0.5000 | 29 | **5** | 6 | 3.331e-15 |

Controls: `y₀ = 10` (outside the basin) → **inf, fires**; the Newton constant `2` changed
to `3` → **1.450e+00, fires**.

```
e=0.2056, target 1e-10:
  dense rho^-1 : 23 lanes, 76 recurrence registers, 0 multiplies
  sparse rho   :  5 lanes, 16 recurrence registers, + 5 Newton steps
  => 60 FEWER REGISTERS, at the price of 10 runtime multiplies
```

⛔⛔ **A RUNTIME MULTIPLY IS NOT AN ADD-AND-SHIFT. This is a PRICED TRADE, stated for his
call, NOT a nativity win.** M53 measured one 10-bit literal multiply at 410 LUT, so 10
runtime multiplies is not obviously cheaper in silicon than 60 registers — **that
comparison is NOT MEASURED and I am not asserting it.**

---

## END TO END AGAINST DE441 — config F vs config E

| body-epoch | E (`ρ⁻³`,`ρ⁻⁵`) | **F (`ρ⁻¹` only)** | F/E | F vs baseline | F/`a` |
|---|---|---|---|---|---|
| Mercury 2020 | 5,172 km | **5,173 km** | 1.000 | 7.34× | 8.93e-05 |
| Venus 2020 | 13,487 | **13,487** | 1.000 | 6.28× | 1.25e-04 |
| EMB 2020 | 12,858 | **12,858** | 1.000 | 9.03× | 8.59e-05 |
| Mars 2020 | 38,475 | **38,475** | 1.000 | 3.22× | 1.69e-04 |
| Mercury 2010 | 5,303 | **5,302** | 1.000 | 1.97× | 9.16e-05 |
| Venus 2010 | 5,338 | **5,338** | 1.000 | 2.49× | 4.93e-05 |
| EMB 2010 | 15,544 | **15,544** | 1.000 | 3.54× | 1.04e-04 |
| Mars 2010 | 11,546 | **11,546** | 1.000 | 0.74× | 5.07e-05 |

**Worst deviation 0.0003 — 0.03%.** The reduction is not an approximation; it is an
algebraic identity, and the physics is unchanged.

⇒ **The datapath drops from two dense weight sets to one sparse one: 76 registers → 16,
flat in eccentricity, with the eccentricity-dependent blow-up gone entirely.**

---

## ⛔ OPEN

- **The Newton reciprocal's silicon cost is NOT MEASURED.** 10 runtime multiplies vs 60
  registers is an unresolved trade, and runtime multiplies are exactly what M53 priced at
  410 LUT each for a literal. **Do not assume this is cheaper until synthesised.**
- `zharmrec.sv` still emits the `ρ⁻³` form. The RTL has not been regenerated for `ρ⁻¹`.
- The ABM integrator (M98) is **host-only** — it needs 8×6 words of past-force state the
  RTL does not carry.
- Config F is still **2–9× worse than the fine float baseline** on 7 of 8 body-epochs.
- Variational form not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not carried.
  `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
python3 host/horizons/bench_zharmrec.py    # configs A-F, rc=0, all gates + controls
```
