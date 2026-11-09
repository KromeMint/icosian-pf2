# icosian-physics-general

A native orbit / telemetry / guidance model on the icosian lattice — the 600-cell carrier,
ℤ[φ] arithmetic, and the tick `C(q) = g₅ q g₆`.

**The rule this repo is built to:** *accurate **and** native. Both, or it is useless.*
Native means the state is a 600-cell label with ℤ[φ] limbs (not `a,e,i,Ω,ω,M`), advancing
is the tick, arithmetic is adds / Fibonacci lane shifts / exponent adds, the datum is its
own address, and a constant is free only as a literal.

⛔ **0 DSP is not a nativity test.** The question is whether a block **stayed in adds and
shifts** — so every cost below reports **CARRY8**, which is where binary multipliers hide.

---

## What is measured, against real data

`host/horizons/validate_stack.py` — one JPL Horizons state in, four years out, compared
against the **withheld** later states. Two independent epochs, four bodies, rc=0.

```
2020-2024  Mercury 33,304 ->   705 km | Venus 92,152 -> 2,148 | EMB 73,163 -> 1,423 | Mars 205,304 -> 11,965
2010-2014  Mercury 24,133 -> 2,696 km | Venus 38,462 -> 2,146 | EMB 85,096 -> 4,393 | Mars  72,952 -> 15,636
```
**Corrected residual 9.51e-06 … 6.86e-05 of the semi-major axis across all 8 body-epochs,
spread 7.2×.**

Against a conventional propagator, same accuracy target, Mars 4 years (both Python+numpy,
so the ratio is algorithmic):

| method | wall | residual |
|---|---|---|
| **native full stack** | **741 ms** | **15,636 km** |
| RK4 N-body, 64,000 steps | 44,720 ms | 65,622 km |
| RK4 N-body, 512,000 steps | 359,518 ms | 21,620 km |

**At 485× the cost RK4 still has not reached it.** The native arc is closed form — 36.1 µs
per state regardless of how far ahead you ask — because the clock is **E, not M**, so
there is no transcendental solve to iterate.

⛔ **The remaining residual is FIRST-ORDER TRUNCATION in the variational derivation**, not
precision: 16× refinement moves Mars 0.16%, converged. More width, more limbs, more tops
do not touch it. ⛔ GR is not carried (~480 km of Mercury's, **a hypothesis** — the vector
correction has never been propagated and compared). ⛔ The input state's own ephemeris
error is **NEVER MEASURED** and adds at unit gain.

---

## The RTL, on `xck26-sfvc784-2LV-c`, OOC, `-max_dsp 0`

| module | what it is | verification | CLB LUT | CARRY8 |
|---|---|---|---|---|
| `zdot` | the carrier dot as **structure** | **14,400/14,400 exhaustive** | **162** | **0** |
| `fib_lane_shift` | the φ-ladder radial lane | Fibonacci oracle, 5 gates + width control | **152** | 6 |
| `zharm3` | `\|z\|⁻³` by harmonics of the carrier | 0/200 × 3 eccentricities | 1,825–3,585 | 260–517 |
| `ztick8` | the tick | sim + synth | 55 | 0 |

**The two structural blocks total 314 LUT and 6 CARRY8.**

⛔ **NO PAR, NO BITSTREAM, NO SILICON.** This project's synth→route derate is **2.49×**.

### `zdot` — the dot is nine values, not a multiplier
`⟨q₁,q₂⟩ = Re(conj(q₁)·q₂)` and the trace is conjugation-invariant, so **Re is a class
function**. Over all 14,400 ordered carrier pairs the dot takes **exactly nine values**,
census `120/1440/2400/1440/3600/1440/2400/1440/120`, determined by the relative element's
label alone. Every value has limbs in `{0,±2,±4}` — **φ/2 IS the pair (0,2)**. The lattice
holds them; no arithmetic produces them.
```
|d|² = s1² + s2² − 2·s1·s2·c      c one of nine literals, selected BY THE DATUM
```
with `s² = φ^(2m)` a **shift** (because `φ² = φ+1` folds the basis) and `s1·s2 = φ^(m1+m2)`
an **add** — zero integer multipliers for the whole norm.

### `fib_lane_shift` — the ladder is one add each way
`×φ = (a,b)→(b,a+b)` and `×φ⁻¹ = (a,b)→(b−a,a)`, **both exact integer maps**
(14,641/14,641 each way), so the ladder needs no stored history. `NC=30` is the tick's own
period.

### The cascade — `ζ`, and why the coefficients are triangular
Field eqs 285: `ζ⁽ʳ⁾ := Σ (φ/2)^{rn} = 1/(1 − (φ/2)ʳ)` — *"the closed form of every nested
geometric tower in the corpus"* — **with variants `ζ_X^(r)` for other decays.** The powers
are one object: `ζ` → ones, `ζ²` → naturals, **`ζ³` → triangulars 1,3,6,10,15,21,28,36**.
An inverse-**cube** force asks for the **third** power of a tower, and the cube is not a
choice: `Λ = 2π/3` is the metric sector (R12), `g₆` has rotation-order 3, and the unique
order-3 class *"carries both colour and metric gravity"* (field eqs 247).
⇒ `zharm3` is **the same cascade read on the carrier's own phases** rather than evaluated
term by term. Same mathematics, read natively. See branches `z/zrad3` and `z/zcascade`
for the term-by-term forms and what they cost.

### `zharm3` — powers become harmonics
`xⁿ = eⁿcosⁿE`, and `cosⁿE` expands into multiple angles — which are **other phases of the
same tick, 0 LUT**. The runtime power chain disappears; the coefficients are per-body
literals. The carrier's 30 phases give Nyquist `m ≤ 15`, and **0.0000% of the energy lies
above it** — the phase count is *sufficient*, not a compromise. Area scales with
eccentricity: a rounder orbit costs less silicon.

---

## Branches — alternates kept, not endorsed

`main` carries the native path. Each alternate form lives on its own branch so it is
preserved and reproducible without reading as the recommendation:

| branch | what it holds | why it is not on `main` |
|---|---|---|
| `z/znbody` | general-quaternion 2-body interaction | **correct and architecturally wrong** — 116 integer multipliers, 51,055 LUT / 5,205 CARRY8, for a product that is a *permutation* and a dot that is *nine values* |
| `z/zinv3` | `\|d\|⁻³` by a fitted polynomial | the coefficients are **`np.polyfit` output** — *a fit is not a method* |
| `z/zrad3` | `\|z\|⁻³` by a derived triangular series | derived, but a 12-deep chain of **runtime×runtime** multiplies, 9,932 LUT |
| `z/zcascade` | the φ/2 survival-cascade forms | 5,990 LUT table-indexed / 54,859 unrolled — *0 DSP and 54,859 LUT is finder72 again* |

---

## Reproduce

```bash
# host physics, against real DE441 (cached Horizons files included)
python3 host/horizons/validate_stack.py          # 3 gates, rc=0
python3 host/horizons/inv3_modes.py 2010-2014    # does the mantissa matter? 8 body-epochs

# RTL: generate -> simulate -> synthesise, branching on every return code
python3 rtl/gen_zdot.py --selftest               # host gates, no Vivado
python3 rtl/gen_zharm3.py --selftest
./rtl/run_zharm3.sh 0.0167 0.0934 0.2056         # rc=0 iff every stage passes
```

Every generator emits its module, its vectors **and its testbench** from one source, so a
testbench cannot drift from the device under test.

⛔ **Stderr is never discarded anywhere in this repo.** A suppressed error is not a zero;
if a measurement could not be taken it says **NOT MEASURED**.

---

## What is open, stated plainly

- `zdot` is **not wired into** the norm assembly; `zharm3` is **not wired into** the force
  path. Both are verified blocks, not a connected datapath.
- `zdot` takes **carrier elements**. A real body sits at an amplitude-weighted combination
  (the pair form), so a full separation is these 9-valued dots **times amplitude
  products** — the geometry discrete and free, the amplitudes carrying the continuum.
  **Not built.**
- The variational form itself is **not in RTL**.
- The accuracy floor is first-order truncation; second-order secular rates are a different
  build.
