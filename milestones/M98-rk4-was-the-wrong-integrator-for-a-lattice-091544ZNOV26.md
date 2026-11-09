# M98 — RK4 WAS THE WRONG INTEGRATOR FOR A LATTICE

`091544Z NOV 26` · repo `icosian-physics-general` · follows M97 (`47c961b`, `7a16ca4`)

---

## ⚑⚑⚑ THE RESULT

M97 measured that the entire accuracy cost of going native was the **step size**, not the
lattice force model. The step size was forced by the integrator, not by the carrier.

**RK4 evaluates at `λ + h/2`. That point is OFF the 12° carrier.** To keep every stencil
point on a lattice phase, `h` had to be **two** phases — so 15 steps/rev, half the
resolution the carrier actually offers. **An Adams multistep method evaluates only at grid
nodes, so `h = ONE phase` is legal and the order can rise without ever leaving the
carrier.**

| body-epoch | D RK4 `h=2φ` | **E ABM8 `h=1φ`** | E/D | E vs baseline A | E/`a` |
|---|---|---|---|---|---|
| Mercury 2020 | 37,338 km | **5,172 km** | 0.139 | 7.34× | 8.93e-05 |
| Venus 2020 | 38,837 | **13,487** | 0.347 | 6.28× | 1.25e-04 |
| EMB 2020 | 26,101 | **12,858** | 0.493 | 9.03× | 8.59e-05 |
| Mars 2020 | 74,396 | **38,475** | 0.517 | 3.22× | 1.69e-04 |
| Mercury 2010 | 33,494 | **5,303** | 0.158 | 1.97× | 9.16e-05 |
| Venus 2010 | 15,270 | **5,338** | 0.350 | 2.49× | 4.93e-05 |
| EMB 2010 | 31,634 | **15,544** | 0.491 | 3.54× | 1.04e-04 |
| **Mars 2010** | 20,241 | **11,546** | 0.570 | **0.74× — BEATS the 400-step float baseline** | 5.07e-05 |

**Residual/`a`: 4.93e-05 … 1.69e-04**, from RK4's 8.88e-05 … 6.45e-04. Baseline is
9.51e-06 … 6.86e-05.

⚑ **AND M97'S FAILURE IS CLOSED: the native config now beats bare Kepler on all 8
body-epochs, minimum gain 4.55×.** Under RK4 it *lost* on Mercury at 0.89× and 0.72×.

---

## WHY THE GRID WAS NOT THE FREE VARIABLE — measured, not inherited

My memory already asserted "no finer grid exists." I measured it rather than quoting it:

```
element orders in 2I            : {1:1, 2:1, 3:20, 4:30, 5:24, 6:20, 10:24}
max two-sided permutation order : 30   over 900 sampled (g,g') pairs
```

`lcm` over `{1,2,3,4,5,6,10}` caps at 30 (`lcm(5,6)`). **There is no finer angular grid to
reach for.** So the grid is fixed and the integrator was the only free variable — which is
what made the search terminate instead of chasing a sub-tick that cannot exist by rotation.

---

## THE DERIVATION, ON A PROBLEM WITH A CLOSED FORM

`y'' = -y`, exact `y = cos λ`, two revolutions, **equal force evaluations per revolution**:

| method | steps/rev | f evals/rev | on-lattice | max err |
|---|---|---|---|---|
| RK4, `h=2` phases | 15 | 60 | yes | **2.893e-03** |
| ABM order 6, `h=1` phase | 30 | 60 | yes | 1.374e-05 |
| **ABM order 8, `h=1` phase** | **30** | **60** | **yes** | **3.927e-07** |

**7,365× better at identical cost.**

## ⛔⛔ THE SELF-STARTING RAMP WAS THE WHOLE PLATEAU

First measurement: ABM orders 4, 6 and 8 **all read ~1.5e-03** — identical.
*A plateaued convergence curve is a bug, not a result.* The cause was mine: a
self-starting ramp (AB1, AB2, …) runs the first steps at order 1–2 and that error never
leaves, so **I was measuring my startup, not the method.**

| order | ramp start | **BOOTSTRAP** | exact start | boot/exact |
|---|---|---|---|---|
| 4 | 7.454e-04 | 5.492e-04 | 5.354e-04 | 1.03× |
| 5 | 7.883e-04 | 8.559e-05 | 8.556e-05 | 1.00× |
| 6 | 7.974e-04 | 1.267e-05 | 1.236e-05 | 1.02× |
| 7 | 7.905e-04 | 2.036e-06 | 2.034e-06 | 1.00× |
| 8 | 7.885e-04 | **3.535e-07** | 3.465e-07 | 1.02× |

The **bootstrap** solves the first `k` grid nodes *simultaneously* by fixed-point iteration
on the Lagrange integrals `W[i][j] = ∫₀ⁱ L_j`. **It touches only lattice phases** and
recovers the exact start to 1.00–1.03× at every order.

**Measured convergence exponents with the bootstrap start: 3.98 / 5.96 / 7.93 against
expected 4 / 6 / 8.** ⚑ *A scaling exponent is the cheapest honest test of an
interpretation* — and here it is what proves the method is really order-`k`, rather than my
opinion about it.

⛔ **One of my controls was void and I am recording it:** "order 8 at one step per
revolution must be garbage" printed `0.000e+00`, because with 8 exact seeds and `N=2` the
step loop never executed and the error was taken over seed nodes only. **A control that
cannot fail is not a control.** Replaced with one that does: corrupting a single bootstrap
weight (`W[3,2] += 0.05`) moves the error **3.535e-07 → 6.121e-03, a factor of 17,316**.

---

## ⛔ WHAT IS STILL TRUE AND UNFLATTERING

- **Config E is still 2–9× worse than the fine float baseline** on 7 of 8 body-epochs. It
  wins on one (Mars 2010). The lattice costs accuracy; it costs much less than M97 measured.
- **The sparsity problem from M97 is untouched.** At `e ≳ 0.2` the lane selection needs 26
  of 30 basis vectors, and a rank-30 basis on 30 points fits white noise. **That part is
  still too close to a lookup table to call native.**
- **The ABM integrator is host-only.** It is not in RTL, and a multistep method needs
  `order` past force values — 8 × 6 words of state the current RTL does not carry.
- Variational form still not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not
  carried. `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
python3 host/horizons/bench_zharmrec.py    # configs A-E, rc=0, all gates + controls
```
