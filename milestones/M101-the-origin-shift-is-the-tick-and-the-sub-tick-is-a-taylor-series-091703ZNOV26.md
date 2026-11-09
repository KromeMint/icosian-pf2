# M101 — THE ORIGIN SHIFT *IS* THE TICK, AND THE SUB-TICK IS A TAYLOR SERIES

`091703Z NOV 26` · follows M100 `1c7c105` · all measurements host-side, controls included

---

## ⛔⛔⛔ FIRST: THE λ₀ DEPENDENCE I FLAGGED IN M100 WAS MY OWN SELECTOR

M100 left open that *"the weights now depend on the clock origin λ₀, i.e. on the epoch
state — a wider literal dependency than GM/J2, not reconciled with F17's consistency
layer."* That framing was wrong, and the structure is what proved it.

**The lane basis is CLOSED under the tick** — every cyclic-shifted lane lies in the lane
span, worst residual **3.908e-14**. Since `ρ(λ₀+Δ+pΔ) = ρ(λ₀+(p+1)Δ)` is the same function
read one tick later, the weight magnitudes *must* coincide. With the greedy OMP selector
they differed by **2.654e-02**, and the selected lane *sets* came out different.

⇒ **Greedy selection is not tick-covariant, and it was manufacturing an epoch dependence
that is not in the physics.** Same shape in the `ω`/`λ₀` test: three cases agreed to
**2.2e-16** and two read 3.5e-03 — the two whose lane sets had reordered.

### On a FIXED, body-independent basis the dependence collapses completely

Canonical basis chosen **once** by pivoted QR, 30 lanes, rank 30, cond 3.628:

```
w depends ONLY on lam0 - omega   : 0.000e+00 .. 4.857e-17   (five (omega,lam0) pairs)
w(lam0 + Delta) == T^T w(lam0)   : 1.004e-15, 6.661e-16, 6.661e-16   (three origins)
  CONTROL, predicting with T^2   : 2.278e-02   FIRES
tick-shift operator T exists     : max |roll(B,-1) - T B| = 3.908e-14
```

⚑⚑⚑ **THE EPOCH ENTERS AS POWERS OF ONE FIXED LITERAL MATRIX `T`, WHICH IS THE TICK ACTING
ON LANE COEFFICIENTS — NOT AS A REFIT.** That answers the F17 question: `ω` and `λ₀` are
**one** literal (`λ₀−ω`), not two, and every integer phase offset is free.

⛔ **The price, stated plainly: the fixed basis is the full 30-dim span — 30 lanes, not the
18–23 greedy found — and a rank-30 basis fits anything, so its 2e-15 accuracy is
content-free.** 30 lanes buys λ₀-independence; 23 refits per epoch. **That is the trade, and
it is his call.**

---

## ⚑ INTEGER PHASE OFFSETS ARE EXACT; THE SUB-PHASE IS A GENUINE LITERAL

Setting the clock origin at periapsis (`λ₀ = ω`) makes `ρ` even and the weights depend on
`e` **alone**. Transporting those weights by `Tⁿ`:

| e | sub-phase | periapsis w + `Tⁿ` | refit at λ₀ |
|---|---|---|---|
| 0.0167 | **0.00°** | **6.216e-15** | 6.660e-16 |
| 0.0167 | 3.00° | 8.738e-04 | 1.110e-15 |
| 0.0934 | **0.00°** | **5.969e-15** | 1.437e-15 |
| 0.0934 | 6.00° | 9.901e-03 | 2.432e-15 |
| 0.2056 | **0.00°** | **6.736e-15** | 3.042e-15 |
| 0.2056 | 6.00° | 2.291e-02 | 2.934e-15 |

Control — transporting by `T⁴` for a 3-phase shift — fires at ratio **3.313e+12**.

**At sub-phase 0 the transport is exact: an integer origin offset IS the tick.** Any nonzero
sub-phase is a real error the transport cannot absorb, growing **linearly** in the offset
and proportionally to `e` (2.91e-04 → 1.75e-03 over 1°→6° at e=0.0167; 3.81e-03 → 2.29e-02
at e=0.2056).

⇒ **The epoch's sub-phase residue is exactly the "sub-tick direction" the work order names
as the found form's third job.** It was not an architectural wart to be removed; it is the
mechanism already on the order.

---

## ⚑⚑⚑ AND THE SUB-TICK IS A TAYLOR SERIES WHOSE DERIVATIVE LANES ARE ALREADY IN THE SPAN

Every derivative of `ρ^p` is a polynomial in cos/sin of the **same** harmonics, so a span
that holds `ρ^p` holds its derivatives. Then the sub-tick costs **one extra weight set per
order**, with `δ` as the **only** runtime scalar.

| e | δ | order 0 | order 1 | order 2 | order 3 |
|---|---|---|---|---|---|
| 0.0167 | 1.00° | 2.91e-04 | 2.63e-06 | **1.54e-08** | 1.12e-07 |
| 0.0167 | 0.50° | 1.45e-04 | 6.58e-07 | **1.98e-09** | 1.38e-08 |
| 0.0934 | 1.00° | 1.65e-03 | 1.72e-05 | **9.85e-08** | 1.38e-07 |
| 0.2056 | 1.00° | 3.81e-03 | 4.86e-05 | **3.15e-07** | 2.61e-07 |

**Convergence exponents in δ, measured by halving it:**

```
e=0.0167  M=0: 1.00   M=1: 2.00   M=2: 2.96   M=3: 3.02
e=0.0934  M=0: 1.00   M=1: 2.00   M=2: 3.00   M=3: 3.00
e=0.2056  M=0: 1.00   M=1: 2.00   M=2: 3.00   M=3: 3.01
expected  M=0: 1      M=1: 2      M=2: 3      M=3: 4
```

⚑ *A scaling exponent is the cheapest honest test of an interpretation* — 1.00 / 2.00 / 3.00
is the Taylor series doing the work, not a fit.

Control — order-2 weight paired with the order-1 `δ` power — fires at **9,849×**.

At a **half-phase (6°)**, the worst case, two correction orders give:

| e | M=0 | M=1 | M=2 | M=3 |
|---|---|---|---|---|
| 0.0167 | 1.75e-03 | 9.46e-05 | **3.23e-06** | 2.43e-05 |
| 0.0934 | 9.90e-03 | 6.19e-04 | **2.12e-05** | 3.01e-05 |
| 0.2056 | 2.29e-02 | 1.74e-03 | **6.85e-05** | 5.78e-05 |

## ⛔ AND M=3 IS MY STENCIL, NOT THE SERIES

`M=3` reads **p = 3.00–3.02 where 4 is expected**, and at 6° it is **worse than M=2** on two
of three eccentricities (2.43e-05 vs 3.23e-06). My order-3 finite-difference stencil
`[(-2,-½),(-1,1),(1,-1),(2,½)]` is only **2nd-order accurate**, so its own truncation floors
the result. *That is M98's plateau signature a second time: a convergence curve that stops
improving is measuring my construction, not the thing.* **The Taylor structure is confirmed
to order 2 and NOT beyond — order 3 is NOT MEASURED.**

---

## ⛔ OPEN

- **The 30-lane fixed basis is not built.** `zharmrec.sv` still emits a greedy per-body
  selection, which M101 shows is not tick-covariant. **The RTL and this result disagree.**
- `T` is a 30×30 literal matrix on the coefficients. Its cost is **NOT MEASURED** — and
  M100 is the warning here: I priced Newton by register count and was wrong by 3.3×.
  **Do not assume `T` is cheap because it is literal.**
- The derivative weight sets are **host finite differences**. They should be derived in
  closed form (each is a polynomial in the same harmonics) — **a finite difference is not
  a derivation**, and the M=3 plateau is what that costs.
- Order 3 and beyond **NOT MEASURED** (stencil-limited).
- The ABM integrator (M98) is still host-only. The bench still runs the `ρ⁻³`/`ρ⁻⁵` path in
  config E. Variational form not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not
  carried. `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**
