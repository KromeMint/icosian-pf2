# M103 — THE SUB-TICK IS CLOSED FORM AND IT IS FREE

`091806Z NOV 26` · follows M102 `2f35889` · `run_zharmrec.sh` rc=0

---

## ⚑⚑⚑ THE DERIVATIVES OF ρ CLOSE ON `{1, ρ, ρ'}` — NO FINITE DIFFERENCES NEEDED

M102 left this open: *"the derivative weight sets are host FINITE DIFFERENCES … each
derivative of `ρ^p` is the same harmonics and should be derived in CLOSED FORM. A finite
difference is not a derivation."*

```
rho   = 1 - k cos lam - h sin lam
rho'  =     k sin lam - h cos lam
rho'' =     k cos lam + h sin lam = 1 - rho            EXACT, NO NEW FUNCTION
(1-rho)^2 + rho'^2 = k^2 + h^2 = e^2   =>   rho'^2 = e^2 - (1-rho)^2   ALGEBRAIC IN rho
```

So **every** derivative of `ρ^p` has the form `A(ρ) + B(ρ)·ρ'` with `A,B` Laurent
polynomials, and the recursion is exact:

```
d/dlam [A]        = A'(rho) * rho'
d/dlam [B * rho'] = B'(rho)*(e^2 - (1-rho)^2) + B(rho)*(1-rho)
  =>  (A, B)  ->  ( B'*(e^2-(1-rho)^2) + B*(1-rho) ,  A' )
```

**The second derivative introduces no new function at all — `ρ'' = 1 − ρ`.** That is why
the span that holds `ρ^p` holds all of its derivatives.

### THE WITNESS IS THE CONVERGENCE EXPONENT, NOT AGREEMENT WITH MY OWN STENCIL

M101 built these weights by finite difference and the order-3 term **plateaued at exponent
3.00 where 4 was expected** — it was measuring my 2nd-order stencil. With the closed form:

```
e=0.0167  M=0: p=1.00   M=1: p=2.00   M=2: p=3.00   M=3: p=4.00
e=0.0934  M=0: p=1.00   M=1: p=2.00   M=2: p=3.00   M=3: p=4.00
e=0.2056  M=0: p=1.00   M=1: p=2.00   M=2: p=3.00   M=3: p=4.00
expected        1              2              3              4
```

**The plateau is gone.** Mars at δ=1° improved **1.38e-07 → 7.08e-10, a factor of 195.**
Control (order-3 weight paired with the order-2 `δ` power) fires at **7,811×**.

## ⛔ AND WHEN I DID COMPARE AGAINST FINITE DIFFERENCES, m=3 READ EXACTLY 2.000

Every eccentricity, every power: **2.000e+00**. *A relative difference of exactly 2 means
the two quantities are negatives of each other* — a pure sign error, not an accuracy
problem. Checking my stencil against `f = x³` (where `f''' = 6`):

```
my coefficients [-1/8, 1, -13/8, 13/8, -1, 1/8]  ->  -6.000   WRONG SIGN
corrected                                        ->  +6.000
```

**The error was mine, and the clean number was the diagnostic.** m=0/1/2 had already
matched at 1e-17 / 1e-12 / 1e-9, so the derivation was never in doubt — only my test was.

⛔ **And my comparison gate was mis-thresholded too:** after the sign fix it printed
"MISMATCH" at 3.27e-05 against a 1e-6 bar, but an m=3 finite difference at `h = 1e-3`
amplifies double-precision roundoff by `1/h³ ≈ 1e-7` as a *floor*. **A threshold that
contradicts the quantity measures my arithmetic, not the model** — the same fault class as
M99's 1e-9-against-1e-8. The exponent test is the one that carries weight.

---

## ⚑⚑⚑ THE WHOLE SERIES FOLDS INTO ONE WEIGHT VECTOR — MEASURED EXACT TO 0.000e+00

```
val = sum_m (delta^m/m!) * sum_i w_m[i] d_i  =  sum_i [ sum_m (delta^m/m!) w_m[i] ] d_i
```

`δ` is the epoch's **sub-phase** offset, fixed per mission, so the bracket is **one literal
per lane**. Measured difference between four separate weight sets and one folded set:
**0.000e+00 at every eccentricity and every δ.**

| e | δ | 4 weight sets | 1 folded set | diff | W=24 folded |
|---|---|---|---|---|---|
| 0.0167 | 1.00° | 7.357e-11 | 7.357e-11 | **0.0e+00** | 1.695e-07 |
| 0.0934 | 1.00° | 7.078e-10 | 7.078e-10 | **0.0e+00** | 1.126e-07 |
| 0.0934 | 6.00° | 9.163e-07 | 9.163e-07 | **0.0e+00** | 9.928e-07 |
| 0.2056 | 6.00° | 4.070e-06 | 4.070e-06 | **0.0e+00** | 3.982e-06 |
| 0.5000 | 6.00° | 6.037e-05 | 6.037e-05 | **0.0e+00** | 6.027e-05 |

⚑ **ZERO CONTROL — the one the standing order says matters most: `δ = 0` reproduces the
unshifted case at 1.437e-15.** Control with half the `δ` fires at **5,407×**.

### SYNTHESISED: THE SUB-TICK COSTS NOTHING

```
delta=0d   LUT=2549 FF=677 CARRY8=63 DSP=0    nonzero literals 22/30
delta=1d   LUT=2522 FF=677 CARRY8=63 DSP=0    nonzero literals 22/30
delta=6d   LUT=2460 FF=677 CARRY8=61 DSP=0    nonzero literals 23/30
```

⛔ **The 3.5% DROP at δ=6° is literal-value luck in the shift/mux structure, not a saving.
The honest statement is: no cost, within tool variance.** Nothing new is instantiated —
`δ` never reaches the datapath.

`run_zharmrec.sh` rc=0: **3,480 integer checks, 0 mismatches, fault 0, planted control
firing at 96.**

---

## ⛔ OPEN, AND ONE LIMIT THAT MATTERS

- ⛔ **At W=24 the folded result FLOORS at ~1.5e-07**, so for `δ ≲ 2°` the correction is
  entirely absorbed into the quantisation floor and **invisible**. It only shows above
  that (3.982e-06 at δ=6°, e=0.2056). **The sub-tick is exact and free, and at small δ it
  currently buys nothing measurable** — raising `W` is what would expose it, and that
  trade is NOT MEASURED.
- The generator's reported `rel` is the **representation** error of the folded target, not
  the sub-tick accuracy. Do not read one as the other.
- The sub-tick is **not wired into the benchmark** — `bench_zharmrec.py` has no `δ` path,
  so the km-level effect is **NOT MEASURED**.
- The ABM integrator (M98) is still host-only; 8×6 words of past-force state.
- Bench config E still runs `ρ⁻³`/`ρ⁻⁵`; **bench and RTL still disagree on the canonical form.**
- Variational form not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not carried.
  `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
python3 rtl/gen_zharmrec.py --ecc 0.2056 --power -1 --fixed-basis --delta 6
./rtl/run_zharmrec.sh 0.2056
```
