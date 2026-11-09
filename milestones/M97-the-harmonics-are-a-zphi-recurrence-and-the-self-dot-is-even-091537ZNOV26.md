# M97 — THE HARMONICS ARE A ℤ[φ] RECURRENCE, AND THE SELF-DOT IS EVEN

`091537Z NOV 26` · repo `icosian-physics-general` · head at start `d87298e` · `4d663c4` pushed

---

## ⚑⚑⚑ THE HEADLINE, AND THE ONE THAT CONTRADICTS ME FIRST

**The entire cost of running the force model on the lattice is the STEP SIZE. The
lattice force model itself is free.** Measured against withheld DE441, 8 body-epochs,
decomposed so each column isolates one cause:

| cause | range over 8 body-epochs |
|---|---|
| **step size** (`B−A`) | **+6,662 … +61,959 km — dominates** |
| **lane span** (`C−B`) | **−2,057 … +3,073 km**, negative on 3 of 8 |
| **W=24 quantisation** (`D−C`) | **worst 0.383 km — free** |

⛔⛔ **AND THE UNFAVOURABLE PART: at 2 phases per RK4 step the native config LOSES to
bare Kepler on Mercury in BOTH epochs — 0.89× and 0.72×.** The variational correction
is net-harmful there at this resolution. That is the step size, not the model.

⛔⛔⛔ **AND THE RESULT THAT KILLED MY FIRST TWO RUNS: `⟨q, Cᵏq⟩` IS EXACTLY EVEN IN `k`.**
Measured `0.000e+00` at all four clock seeds. The inner product is symmetric and `C` is
orthogonal, so `⟨q,Cᵏq⟩ = ⟨C⁻ᵏq,q⟩ = ⟨q,C⁻ᵏq⟩`. **The self-dot lanes therefore span only
the 16-dimensional EVEN subspace — all cosines, no sines.**

---

## WHAT THIS CLOSED

`zharm3`/`zharm3n` took `cm[0:9] = cos(mE)` as an **exposed input**. The stack was not a
closed datapath; the harmonics arrived from off-chip. `STATE.md` already recorded that my
claim *"cos(mE) comes from the up/down arm sum"* was **wrong as stated** — the arm-sum
ratio is seed-dependent to stdev `5.77e-01`.

---

## THE DERIVATION

### 1. The tick's plane angles, measured not assumed

Built the real 4×4 matrix of `C` on the limbs and took its eigenvalues:

```
MEASURED eigen-angles of C (deg): [-156.0, -84.0, 84.0, 156.0]
det = +1.000000000000    |M^T M - I| = 5.55e-17
⇒ two planes at 84 and 156 deg = 7x12 and 13x12
```

### 2. The dot is two cosines, and the weight split is a CLOCK LABEL

`d_k := Re(conj(q) Cᵏ q) = A cos(84k) + B cos(156k)` **exactly**, max residual
**4.940e-15 over all 120 seeds**. Wrong-angle control `(72,120)` fires at **2.000e+00**.

`A + B = d₀ = 2` for every seed, and `A` takes **only four values, 30 seeds each**:

```
MERIDIONAL  A=0.205345528  B=1.794654472
GRAND OBL   A=0.812407526  B=1.187592474
MINOR OBL   A=1.187592474  B=0.812407526   <- GRAND's swap
EQUATORIAL  A=1.794654472  B=0.205345528   <- MERIDIONAL's swap
```

⚑ It orders by latitude, and the swap pairs reproduce the **independently derived coset
map `[3,2,1,0]`**. ⛔ `A` is **not** in ℤ[φ]/2 (nearest misses by 3.4e-03) — M75's rule
holding: the invariant planes are degree 4, so the irrationals land in the readout.

### 3. Harmonics come from STRIDES, not from multiplies

A stride-`s` clock (state advancing by `Cˢ`, generator `(g₅ˢ,g₆ˢ)` — a **literal** pair)
carries harmonics `7s` and `13s` mod 30. Measured 7/7 against each stride matrix's own
eigen-angles. Since `7·13 = 91 ≡ 1 mod 30`, every harmonic is reachable at `s = 13m mod 30`.

⇒ **`cos(mE)` is READ OFF A CO-RUNNING CLOCK, never computed. No index — each lane holds
its own datum.**

⛔ My first stride set missed `m=9`: `s=9` gives `m=3`, and the stride for 9 is `s=3`.
The derived minimal set is `{1,2,3,4,5,6,7,9,10,12,15}`. Strides where `7s ≡ ±13s` are
**degenerate** — both planes turn at one rate, so the dot is a pure cosine needing one
lane and one literal, no separation.

### 4. ⚑⚑⚑ THE PART THAT MAKES IT FREE — the recurrence stays in ℤ[φ]

`d_k` is a sum of two cosines, so it obeys a linear recurrence with characteristic
polynomial `∏ₕ (x² − 2cos(12h)x + 1)`. **`2cos(12h)` is degree 4 and NOT in ℤ[φ] — but
the PRODUCT's coefficients ARE, for 11 of 11 strides.**

```
stride  1   x^4 + phi x^3 + phi x^2 + phi x + 1       coeffs (0,1)(0,1)(0,1)(1,0)
stride  7   x^4 + (1-phi)(x^3+x^2+x) + 1              coeffs (1,-1)x3 (1,0)
stride 15   (x+1)^2                                   coeffs (2,0)(1,0)
```

Every coefficient is `(0,±1)=±φ`, `(1,0)=1`, `(2,0)=2`, `(−1,1)=φ⁻¹`, `(1,−1)=−φ⁻¹`
⇒ **a wire, a shift, or ONE Fibonacci lane shift**, since `×φ = (a,b)→(b,a+b)` and
`×φ⁻¹ = (a,b)→(b−a,a)`, both one add.

**Measured: every lane obeys its own recurrence to 8.882e-16 over 70 ticks, 0 failures.
Wrong-recurrence control fires at 6.472e+00.**

⇒ **74 adds, 46 registers, ZERO INTEGER MULTIPLIERS for all 16 lanes.**

### 5. The lane values never leave the lattice

The 360 lane samples take **exactly 9 distinct ℤ[φ] values — the nine shells — with limbs
in `{0,±2,±4}`**. So the recurrence is **exact in ℤ[φ] forever** and never quantises. And
since `d = (a+bφ)/2` with `a,b` even, `a>>>1` and `b>>>1` land in `{0,±1,±2}`: each lane's
contribution is `0, ±X, ±(X<<1)` for a literal `X`. **The only approximation in the whole
block is the W-bit weight literals.**

### 6. ⛔⛔⛔ THE SELF-DOT IS EVEN — AND THE SINES ARE FREE ANYWAY

`ρ(λ) = plane_rho(k,h,λ) = 1 − (k cos λ + h sin λ) = 1 − e·cos(λ−ω)` is even **only about
periapsis**. I fitted the weights at a periapsis origin and read them at phases measured
from `λ₀`, dropping the offset `ω−λ₀`. **Mercury read 6.8e+80 km.**

The fix is structural and costs no new coefficients: the order-4 polynomial annihilates
`sin` as well as `cos`, so

```
<V[a], C^{sk} V[b]>, a != b   NOT even: 1.618e+00, 1.000e+00  (control)
same recurrence, new seeds only: worst 4.441e-16, 0 failures
```

⇒ **THE SINES COME FROM CROSS-DOTS. Same recurrence, different initial conditions.**

### 7. ⛔⛔ AND THEN MY OWN NOISE CONTROL VOIDED THE SPAN CLAIM

With cross-dots the candidate set reaches **rank 30 of 30** on 30 phases — and then fits
**white noise to 8.571e-15**. *A rank-30 basis on 30 points is a 30-point interpolator,
which is the phase→value table the work order forbids.* **So the span claim has no
content; only SPARSITY does.** Measured, target 1e-8, against the theoretical Fourier
dimension `1+2H`:

| e | lanes needed | theory `1+2H` | reading |
|---|---|---|---|
| 0.0068 Venus | **11** | 7 | sparse |
| 0.0167 EMB | **15** | 9 | sparse |
| 0.0489 | 18 | 11 | sparse |
| 0.0934 Mars | **21** | 15 | 1.4× theory |
| 0.2056 Mercury | **26** | 19 | nearly the full basis |
| 0.5 | **30** | **35** | theory exceeds 30 — the carrier cannot hold it |

Controls: **white noise needs all 30 (fires)**; sawtooth 28. So the sparsity is real.
⚑ Where theory needs more than 30 dims the model **saturates rather than pretending** —
the same shape as M67, where a law failing exactly where its own factor vanishes is
confirmed by that failure. ⛔ **But at Mercury's eccentricity 26-of-30 is close enough to
a table that I will not call it native.**

---

## THE RTL — `rtl/zharmrec.sv`, generated by `rtl/gen_zharmrec.py`

`xck26-sfvc784-2LV-c`, OOC, `-max_dsp 0`. Every run: **0 mismatches on the integer lane
checks, with a planted-fault control that FIRES.**

| e | lanes | regs | CLB LUT | FF | CARRY8 | DSP | sim checks | planted |
|---|---|---|---|---|---|---|---|---|
| 0.0167 | 6 | 5 | **698** | 145 | 12 | 0 | 600, 0 mism | 100 mism |
| 0.0934 | 10 | 9 | **1,154** | 233 | 27 | 0 | 1,080, 0 mism | 91 mism |
| 0.2056 | 12 | 11 | **1,390** | 297 | 34 | 0 | 1,320, 0 mism | 96 mism |
| 0.5 | 16 | 15 | **1,835** | 341 | 53 | 0 | 1,800, 0 mism | 96 mism |

vs `zharm3n`'s **1,962 LUT / 134 CARRY8**, which needed `cm[0:9]` off-chip: at Mars this
is **41% fewer LUT, 80% fewer carry chains, and the input is closed.**

⛔ **NO PAR, NO BITSTREAM, NO SILICON.** Synth→route derate on this project is 2.49×.

---

## FOUR ERRORS THIS WATCH, ALL CAUGHT BY GATES — AND ONE GATE THAT WAS A TAUTOLOGY

1. **I evaluated the recurrence COEFFICIENTS with `fnum()`, which divides by 2.** Lane
   *values* are numerators over 2; coefficients are plain ring elements. The assert read
   `1.000e+00`. **Two scales in one file, and conflating them cost a run.**
2. **`grep -q "ZHR_QUERY_BROKEN"` matched Vivado ECHOING MY OWN TCL COMMENT** and reported
   a broken query on a synth that had succeeded. Same fault class as
   `git show --stat | grep delete` matching the word in my own commit text. Anchored to `^`.
3. **`LA=8 / AW=24` declared BY REFLEX** for limbs that never leave `{0,±2,±4}`. The
   recurrence alone synthesised 1,252 LUT / 83 CARRY8. Widths are now **derived from the
   measured maximum** (`LA=5`) and asserted: Mars **1,767 → 1,154 LUT, CARRY8 109 → 27**.
   *Recurring fault #1 on my own list, hit again.*
4. **I wrote in the docstring that the RK4 stencil lands on 12° phases and never gated
   it.** `N = int(15*nrev)` truncates, so the step was not 24°, and `int(round(...))`
   snapped each off-lattice point silently. **An assumption written only in prose is not a
   constraint** — M58, third time. Now `hh = 2·STEP` exactly, with the off-lattice
   distance recorded and gated: **worst 1.137e-13 phases.**

⛔⛔⛔ **AND THE ONE THAT MATTERS MOST: MY DEFINING-IDENTITY GATE PASSED AT 1.398e-13
WHILE MERCURY WAS READING 6.8e+80 km — because I built `rr` from the same periapsis phase
origin as the weights.** *A control constructed from the object under test is not a
control.* The gate now witnesses against `tgi.plane_rho` and `tgi.dgrav3` themselves, with
real `(k,h,λ₀)`, four `λ₀` values, and a **wrong-phase-origin control that fires**.

⛔ **And one gate threshold was simply wrong:** I asserted the identity to `1e-9` against a
basis selected to `1e-8`, and it "failed" at `2.874e-08` — which is the design point.
*A gate whose threshold contradicts the design measures my arithmetic, not the model.*

---

## THE PHYSICAL BENCHMARK — `host/horizons/bench_zharmrec.py`, rc=0

Four configurations so no column blames the model for the integrator (M47):
**A** float/400 steps · **B** float/same step count as C,D · **C** lane, exact weights ·
**D** lane, W=24.

| body-epoch | A float/400 | B float/coarse | C lane | D lane W24 | km/day | km/yr | as time | frac of a |
|---|---|---|---|---|---|---|---|---|
| Mercury 2020 | 705 | 37,826 | 37,338 | **37,338** | 25.6 | 9,341 | 780 s | 6.45e-04 |
| Venus 2020 | 2,148 | 35,764 | 38,838 | **38,837** | 26.6 | 9,716 | 1,109 s | 3.59e-04 |
| EMB 2020 | 1,423 | 24,470 | 26,101 | **26,101** | 17.9 | 6,530 | 876 s | 1.74e-04 |
| Mars 2020 | 11,965 | 73,924 | 74,396 | **74,396** | 51.0 | 18,612 | 3,083 s | 3.26e-04 |
| Mercury 2010 | 2,696 | 33,663 | 33,494 | **33,494** | 22.9 | 8,379 | 700 s | 5.78e-04 |
| Venus 2010 | 2,146 | 15,196 | 15,270 | **15,270** | 10.5 | 3,820 | 436 s | 1.41e-04 |
| EMB 2010 | 4,393 | 30,406 | 31,634 | **31,634** | 21.7 | 7,914 | 1,062 s | 2.11e-04 |
| Mars 2010 | 15,636 | 22,298 | 20,241 | **20,241** | 13.9 | 5,064 | 839 s | 8.88e-05 |

Native residual/`a`: **8.88e-05 … 6.45e-04, spread 7.3×**. Baseline: 9.51e-06 … 6.86e-05.
⇒ **going to the lattice costs about one decade of accuracy, and essentially all of it is
the step size.** Wall clock: the native config does **~26× fewer force evaluations**.

⚑ **One source, many weight sets:** `dgrav3` needs both `ρ⁻³` and `ρ⁻⁵`, and they share
every lane and every register — only the literals differ. **The second power is free.**

---

## ⛔ WHAT IS OPEN, AND THE IDENTIFIED NEXT STEP

- **The step size is now the whole problem, and the work order already names the fix.**
  RK4's midpoints force `h = 2` phases, so 15 steps/rev is the finest on-lattice stencil.
  Going finer needs the **sub-tick** — and the found form's third job is literally
  *"sub-tick direction"*. That is the next item, on the order, not invented.
- **Mercury loses to bare Kepler at this resolution (0.89×, 0.72×).** Not hidden, not
  explained away.
- At `e ≳ 0.2` the lane selection approaches the full 30-dim basis. **Sparsity, which is
  the only thing separating this from a lookup table, degrades with eccentricity.**
- The variational form itself is **still not in RTL** — only the inverse powers are.
- Input **ephemeris error NOT MEASURED**; adds at unit gain. **GR not carried** (~480 km
  of Mercury's).
- `zshadow` still measured inert. The ten arrangements and C/P/T involutions unbuilt.
  Corpus thermodynamics unread.

## REPRODUCE

```bash
python3 rtl/gen_zharmrec.py --selftest          # host gates + controls, no Vivado
./rtl/run_zharmrec.sh 0.0167 0.0934 0.2056 0.5  # generate -> sim (+planted fault) -> synth
python3 host/horizons/bench_zharmrec.py          # the physical benchmark, rc=0
```
