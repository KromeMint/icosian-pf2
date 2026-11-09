# STATE — read this first after compaction

`091537Z NOV 26` · repo `github.com/KromeMint/icosian-physics-general` (private) · `main`

---

## ⚑⚑⚑ M97 — THE STEP SIZE IS THE WHOLE COST. THE LATTICE FORCE MODEL IS FREE.

`host/horizons/bench_zharmrec.py`, **rc=0**, 8 body-epochs vs withheld DE441, decomposed
so no column blames the model for the integrator:

| cause | range |
|---|---|
| **step size** `B−A` | **+6,662 … +61,959 km — DOMINATES** |
| lane span `C−B` | −2,057 … +3,073 km, **negative on 3 of 8** |
| W=24 quantisation `D−C` | **worst 0.383 km — FREE** |

Native residual/`a` **8.88e-05 … 6.45e-04** vs baseline 9.51e-06 … 6.86e-05 — about one
decade, nearly all of it resolution. **~26× fewer force evaluations.**

⛔⛔ **Mercury LOSES to bare Kepler at this resolution: 0.89× and 0.72×.** Both epochs.

### ⚑⚑⚑ M98 — AND THE STEP SIZE IS FIXED: RK4 WAS THE WRONG INTEGRATOR

**RK4 evaluates at `λ+h/2`, which is OFF the 12° carrier** — that is what forced `h = 2`
phases. **An Adams multistep method evaluates ONLY at grid nodes, so `h = 1 phase` is
legal** and the order rises without leaving the carrier.

⛔ **And the grid was never the free variable: element orders in 2I are `{1,2,3,4,5,6,10}`,
so the max two-sided permutation order is 30 — MEASURED over 900 sampled pairs.** There is
no finer angular grid. The integrator was the only knob.

| body-epoch | RK4 `h=2φ` | **ABM8 `h=1φ`** | vs baseline |
|---|---|---|---|
| Mercury 2020 | 37,338 km | **5,172 km** | 7.34× |
| Venus 2020 | 38,837 | **13,487** | 6.28× |
| EMB 2020 | 26,101 | **12,858** | 9.03× |
| Mars 2020 | 74,396 | **38,475** | 3.22× |
| Mercury 2010 | 33,494 | **5,303** | 1.97× |
| Venus 2010 | 15,270 | **5,338** | 2.49× |
| EMB 2010 | 31,634 | **15,544** | 3.54× |
| **Mars 2010** | 20,241 | **11,546** | **0.74× — BEATS the fine float baseline** |

**Residual/`a` 4.93e-05 … 1.69e-04** (was 8.88e-05 … 6.45e-04). ⚑ **M97's failure is
closed: beats bare Kepler on all 8 body-epochs, min gain 4.55×** (RK4 lost at 0.89×/0.72×).

On `y''=-y` at **equal force evaluations**: RK4 `h=2φ` **2.893e-03** vs ABM8 `h=1φ`
**3.927e-07 — 7,365×**.

⛔⛔ **THE SELF-STARTING RAMP WAS THE WHOLE PLATEAU** — orders 4/6/8 all read ~1.5e-03, so
I was measuring my STARTUP. The **bootstrap** (first `k` nodes solved simultaneously on the
Lagrange integrals, **on-lattice only**) recovers the exact start to **1.00–1.03×**, with
measured convergence exponents **3.98 / 5.96 / 7.93** vs expected 4/6/8.
⛔ One control was void (`0.000e+00` because the step loop never ran); replaced with a
corrupted bootstrap weight, which fires at **17,316×**.

### ⚑⚑⚑ M99 — THE RECIPROCAL WAS THE WHOLE COST. M97'S SPARSITY PROBLEM IS CLOSED.

**Positive powers of `ρ` are FLAT in eccentricity; negative powers blow up.** Lanes at 1e-8:

| e | ρ¹ | ρ² | ρ³ | ρ⁻¹ | ρ⁻³ |
|---|---|---|---|---|---|
| 0.0068 | **5** | **9** | **11** | 11 | 11 |
| 0.0934 | **5** | **9** | **11** | 18 | 21 |
| 0.2056 | **5** | **9** | **11** | 23 | **26** |
| 0.5 | **5** | **9** | **11** | 29 | **30** |

`ρ³` costs 11 lanes at e=0.5 exactly as at e=0.0068; `ρ` itself is **5 lanes to 1e-14**.
**The carrier was never the problem — expanding the RECIPROCAL was.**

⛔ **My first fix died on measurement: `log_φ(ρ)` is NOT sparse either (15/18/23/29 lanes).**
The φ-exponent lane does not rescue this.

⚑⚑⚑ **AND `ρ⁻³`/`ρ⁻⁵` WERE NEVER REQUIRED.** `|rr| = a·ρ` exactly (4.441e-16), so
`rr = a·ρ·û`, and the integrator's own `ρ²` cancels both high powers:

```
rho^2 * dgrav3(rr,dr) == (MU/(a^3 rho)) * [ -dr + 3 u (u.dr) ]
```

**Verified 1.522e-15** over 6 orbits (`a` 57.9e6→778e6 km, `e` 0.0068→0.5, incl 0°→53.1°),
**against `tgi.dgrav3`/`tgi.ref_state` themselves** — M97's lesson applied. Controls fire:
coefficient 1 instead of 3 → 9.477e-01; `ρ⁻²` → 1.029e-01.

**Reciprocal = Newton `y←y(2−ρy)`, `y₀=1`** since `ρ∈[1−e,1+e]`: **3 steps at e≤0.017,
4 at e≤0.21, 6 at e=0.5.** Controls fire (`y₀=10` → inf; constant 3 → 1.450).

⇒ **76 recurrence registers → 16, flat in eccentricity.** End-to-end vs DE441:
**F/E = 1.000 on all 8 body-epochs, worst deviation 0.03%** — an identity, not an
approximation.

⛔⛔ **PRICE: ~10 runtime multiplies. A RUNTIME MULTIPLY IS NOT AN ADD-AND-SHIFT.** M53
priced one 10-bit literal multiply at 410 LUT, so 10 multiplies vs 60 registers is **NOT
MEASURED** and I am not asserting which wins.

### ⛔⛔⛔ M100 — SYNTHESIS REVERSED M99, AND THE CHEAP BUILD WAS CHEAP BECAUSE IT WAS WRONG

**M99's Newton recommendation is WITHDRAWN.** Measured, OOC, `-max_dsp 0`:

| build | CLB LUT | FF | CARRY8 |
|---|---|---|---|
| **A dense `ρ⁻¹` (23 lanes/76 reg)** | **2,465** | 593 | **62** |
| B sparse `ρ` (5 lanes/16 reg) | 601 | 129 | 12 |
| `zrecip` NSTEP=3/4/5/6 | 5,056 / 7,571 / 10,086 / 12,601 | 0 | 421/629/837/1,045 |
| **B + Newton(4), ONE synth unit** | **8,160** | 129 | **640** |

**A wins 3.3× LUT, 10.3× CARRY8.** ⇒ **I optimised the wrong resource** — 76 vs 16
registers is 593 vs 129 FF, nearly free, while multiplies cost **~2,515 LUT per Newton
step, dead linear.** Combined synth 8,160 vs my arithmetic 8,172 ⇒ **no cross-boundary
sharing**; I measured the combination, not a sum.

⚑⚑⚑ **THE REAL RESULT: THE LATTICE'S "WASTEFUL" 23-LANE RECIPROCAL IS 3.3× CHEAPER IN
SILICON THAN TEXTBOOK NEWTON DIVISION.** Dense lanes are adds and shifts. **I spent M97 and
M99 trying to fix the 23-lane density; it was already right, and sparsity was the wrong
objective function.** ⚑ `zrecip` at NSTEP=5 is **0 DSP / 10,086 LUT — finder72 exactly**,
which is why 0 DSP is not a nativity test.

⛔⛔ **AND THE COMMITTED RTL HAD CARRIED NEITHER M97'S NOR M99'S FIX** — the generator still
used the periapsis origin and `ρ⁻³` through two pushes. **A fix that lives only in the host
is not a fix to the build.** Now regenerated on the cross-dot basis with real `(k,h,λ₀)`
and `--power`.

`run_zharmrec.sh` rc=0, planted control firing every run:

| e | lanes | regs | CLB LUT | FF | CARRY8 | sim | planted |
|---|---|---|---|---|---|---|---|
| 0.0167 | 11 | 36 | 1,270 | 289 | 27 | 1,200, 0 mism | 88 |
| 0.0934 | 18 | 58 | **1,920** | 449 | 46 | 2,040, 0 mism | 88 |
| 0.2056 | 23 | 76 | **2,465** | 593 | 62 | 2,640, 0 mism | 88 |

⛔ **M97 reported Mars at 1,154 LUT; the CORRECT build is 1,920 — 1.7× more.** The 1,154
was a periapsis-origin fit needing 10 lanes, valid only when `λ₀ = ω`. **DO NOT QUOTE
M97'S TABLE WITHOUT THIS.**

### ⚑⚑⚑ M101 — THE ORIGIN SHIFT *IS* THE TICK, AND THE SUB-TICK IS A TAYLOR SERIES

⛔⛔ **M100's "λ₀ is a wider literal dependency" was MY SELECTOR, not the physics.** The lane
basis is **closed under the tick** (shifted lanes in span, worst **3.908e-14**), so weight
magnitudes MUST coincide under a one-phase shift. Greedy OMP gave 2.654e-02 and different
lane *sets* ⇒ **greedy selection is not tick-covariant and was manufacturing the dependence.**

On a **fixed, body-independent** basis (pivoted QR, 30 lanes, cond 3.628):
```
w depends ONLY on lam0 - omega : 0.000e+00 .. 4.857e-17
w(lam0+Delta) == T^T w(lam0)   : 1.004e-15   (3 origins)
  CONTROL with T^2             : 2.278e-02   FIRES
```
⚑⚑⚑ **THE EPOCH ENTERS AS POWERS OF ONE LITERAL MATRIX `T` = THE TICK ON LANE
COEFFICIENTS.** `ω` and `λ₀` are **one** literal (`λ₀−ω`), not two. ⛔ **Price: 30 lanes
(the full span) instead of 23 — and a rank-30 basis fits anything, so its 2e-15 is
content-free. 30 lanes buys λ₀-independence; 23 refits per epoch. HIS CALL.**

⚑ **Integer phase offsets are EXACT** (periapsis weights + `Tⁿ` → **6.0e-15**); control
(`T⁴` for a 3-phase shift) fires at **3.313e+12**. The **sub-phase** residue is real,
linear in the offset and ∝ `e` (2.29e-02 at 6°, e=0.2056) ⇒ **it is exactly the "sub-tick
direction" the work order already names — a mechanism on the order, not a wart.**

⚑⚑⚑ **AND THE SUB-TICK IS A TAYLOR SERIES WHOSE DERIVATIVE LANES ARE ALREADY IN THE SPAN**
(each derivative of `ρ^p` is the same harmonics). One extra weight set per order, **δ the
only runtime scalar.** Exponents in δ **1.00 / 2.00 / 3.00** vs expected 1/2/3; control
(order-2 weight, order-1 δ power) fires at **9,849×**. At a half-phase, two orders give
**2.29e-02 → 6.85e-05** (Mercury).

⛔ **M=3 reads p=3.00 where 4 is expected and is WORSE than M=2 at 6° — that is MY STENCIL**
(order-3 FD only 2nd-order accurate). M98's plateau signature again. **Confirmed to order 2;
order 3 NOT MEASURED.**

### ⚑⚑⚑ M102 — THE FIXED BASIS IS THE BUILD, AND λ₀-INDEPENDENCE COSTS 3.4%

| build | CLB LUT | FF | CARRY8 |
|---|---|---|---|
| GREEDY Mercury, 23 lanes (M100) | 2,465 | 593 | 62 |
| **FIXED Mercury, 30 lanes** | **2,549** | 677 | **63** |
| FIXED Mars / EMB / Venus | 2,257 / 1,954 / 1,795 | 677 | 47 / 28 / 23 |

⇒ **+3.4% LUT and ONE carry chain buys the epoch out of the build entirely.**
⚑⚑ **ONE NETLIST SOURCE, ALL BODIES**: lanes/recurrences/registers identical (**FF constant
677**); only the ARITHMETIC prunes as weights round to zero. Nonzero literals **10/11/16/22/28**
(Venus→e=0.5), LUT tracking **1,795→2,549**. TB is **3,480 checks at every e** (was 1,200/
2,040/2,640). `run_zharmrec.sh` rc=0, 0 mismatches, planted control 96 every run.

⚑ **`T` IS A HOST-SIDE TRANSPORT, NOT SILICON — M101's "measure T's cost" was the wrong
question.** The weights are elaboration literals; `T` only says the host gets one origin's
weights from another by a matrix power (`w(λ₀+Δ)=Tᵀw(λ₀)`, 1.004e-15). **It costs 0 LUT
because it is not instantiated.** It enters silicon only if a build must retarget its epoch
ON-CHIP — M57's open architectural question, **his call.**

⛔ **The debug-tap worry did NOT apply, and I checked rather than assumed:** 1,806 vs 1,795
(Venus), and at **Mars the no-debug build was LARGER** (2,251 vs 2,222). Below tool variance
⇒ **no "debug cost" to quote.** M58's effect is real but not here.

### ⚑⚑⚑ M103 — THE SUB-TICK IS CLOSED FORM AND IT IS FREE

**The derivatives of `ρ` CLOSE on `{1, ρ, ρ'}`:** `ρ'' = 1 − ρ` **exactly — no new
function** — and `ρ'² = e² − (1−ρ)²` is **algebraic in ρ**. So every derivative of `ρ^p` is
`A(ρ) + B(ρ)ρ'` with `A,B` Laurent polynomials, by the exact recursion
`(A,B) → (B'(e²−(1−ρ)²) + B(1−ρ), A')`. **That is why the span holding `ρ^p` holds all its
derivatives.**

⚑ **Witness = the convergence exponent, NOT agreement with my own stencil:**
**1.00 / 2.00 / 3.00 / 4.00** at e = 0.0167 / 0.0934 / 0.2056 — **M101's M=3 plateau at
3.00 is GONE.** Mars at δ=1°: **1.38e-07 → 7.08e-10, 195×.** Control fires at 7,811×.

⛔⛔ **And my FD comparison read EXACTLY 2.000 at m=3 — a relative difference of exactly 2
means the two are NEGATIVES, a pure SIGN error. It was my stencil:** on `f=x³`
(`f'''=6`) my coefficients gave **−6.000**. m=0/1/2 had already matched at 1e-17/1e-12/1e-9.
**The clean number was the diagnostic.** ⛔ My gate was also mis-thresholded (3.27e-05 vs a
1e-6 bar, when an m=3 FD at h=1e-3 has a ~1e-7 roundoff FLOOR) — M99's fault class again.

⚑⚑⚑ **THE WHOLE TAYLOR SERIES FOLDS INTO ONE WEIGHT VECTOR, MEASURED EXACT TO 0.000e+00.**
`δ` is the epoch sub-phase, fixed per mission ⇒ **one literal per lane, ZERO extra
hardware.** Synthesised:
```
delta=0d  LUT=2549 FF=677 C8=63   delta=1d  LUT=2522 C8=63   delta=6d  LUT=2460 C8=61
```
⛔ **The 3.5% DROP is literal-value luck, NOT a saving — honest statement: no cost, within
tool variance.** ⚑ **ZERO CONTROL PASSES: δ=0 reproduces the unshifted case at 1.437e-15.**
Control with half δ fires at 5,407×. rc=0, 3,480 checks, 0 mismatches, planted 96.

### ⛔⛔⛔ M104 — M103's TWO CLAIMS ARE WITHDRAWN. THE SUB-TICK IS LOAD-BEARING.

**1. "Absorbed and invisible for δ ≲ 2°" — WRONG AND BACKWARDS.** That was measured where
`δ = 0` BY CONSTRUCTION (the ABM integrator steps whole phases from λ₀ and the weights are
fitted AT λ₀), so nothing could show. In the case that uses it — **one periapsis weight set,
`e` alone, every epoch via `Tⁿ`** — at 6° sub-phase: **uncorrected 2.291e-02, folded
4.070e-06, control 5,630×.** ⇒ **2.291e-02 is 460× the native DE441 residual (4.93e-05 of
`a`). WITHOUT THE FOLD THE ONE-WEIGHT-SET ARCHITECTURE DOES NOT WORK.**
⛔ **A format bug hid it a whole bell:** I printed `{4.93e-05/2.29e-02:.0f}x` → **"0x"** and
read 0× as negligible. **A number formatted to zero digits is not a measurement.**

**2. "The floor is quantisation" — WRONG. IT IS TAYLOR TRUNCATION.** The number barely moved
W=20→W=32 (4.1e-06) — *a quantity that will not respond to the knob I am turning is not
controlled by that knob.* At e=0.2056, 6°:
```
          order 1     order 2     order 3     order 4     order 5     order 6
W=24    1.744e-03   6.856e-05   3.982e-06   3.383e-07   1.688e-07   1.995e-07
W=40    1.744e-03   6.849e-05   4.070e-06   1.521e-07   8.619e-09   3.490e-10
```
**Unquantised order 3 → 6 is 11,697×.** ⚑ The floors CROSS: at W=24 **order 6 is WORSE than
order 5**, so W and Taylor order are now COUPLED.

⚑ **DESIGN POINT, measured against the physics and not a round number: order 0/1/2 are ALL
ABOVE the 4.93e-05 floor; order 3 is the MINIMUM that clears it (12× below); ORDER 4 AT
W=24 IS THE POINT (3.383e-07, 146× below).** Default moved 3 → 4 — one more Laurent term,
**zero silicon** (the fold is still one literal per lane). rc=0, 3,480 checks, 0 mismatches,
planted 96, **2,549 LUT / 677 FF / 63 CARRY8 / 0 DSP unchanged.**
⚑ **This is M56 INVERTED:** M56 warned against paying for precision the physics can't use;
here the first three orders were BENEATH what the physics needs — stopping at 2 would have
been UNDER-building.

### ⚑⚑⚑ M105 — ONE WEIGHT SET PER BODY, CONFIRMED END TO END vs DE441

**Config G: one PERIAPSIS weight set (a function of `e` ALONE) carried to any epoch by
`Tⁿ` + the Taylor fold. `G/E = 1.000` on all 8 body-epochs, worst deviation 0.01%**, across
sub-phases 2.3°–10.6° and `n` = 0…29. Residual/`a` **4.93e-05 … 1.69e-04**, identical to
the λ₀-fitted config. **rc=0, 11 of 11 gates.**
⇒ **NO PER-EPOCH REFIT ANYWHERE. The weights depend on the BODY, not the launch.**

⛔⛔⛔ **IT TOOK THREE WRONG DIAGNOSES, AND THE THIRD HAD BEEN LIVE SINCE M100:**
1. **Sign convention** — real (`weights()` means `ρ^(−power)`; my new method used
   `ρ^(+power)` with the SAME argument name — M97's two-scales fault again) but **NOT the
   cause: 6.43e-01 → 7.46e-01 and the new assert did not fire.**
2. **"The fold fails for `ρ⁻³`"** — I had verified it on `ρ⁻¹` and ASSUMED. **Measured, my
   suspect was innocent:** `ρ⁻³` at the failing δ reads **2.018e-08**, not 0.75. Power
   dependence is real but mild (~7× per two powers).
3. ⛔⛔⛔ **THE BENCH HAD BEEN DOUBLE-CROSS-PAIRING.** `G.lane_matrix` = **133** rows;
   bench `LaneModel.D` = **1,585** (132 lanes × 12 pairs). When M97 found the sines need
   cross-dots I added them INSIDE `G.lane_table` — where the bench was already adding them
   with its own `PAIRS` loop. **Nothing caught it for five milestones**, because the bench's
   greedy `weights()` selects over its own `D` and still gives correct physics from a
   redundant basis. It surfaced only when `canonical_basis` indices (max 121, built on the
   133-row matrix) hit the 1,585-row one — **indices from one matrix used on another.**
   ⇒ `G.lane_matrix` is now the SINGLE SOURCE OF TRUTH, with
   `assert D.shape[0] == len(lanes)+1`.
   ⚑ **A duplicated construction can be silently harmless until something indexes across
   it — every gate I had was internally consistent with whichever matrix it used.**

### ⚑⚑⚑ M106 — THE CANONICAL BUILD. BENCH AND RTL FINALLY AGREE.

**Config H = every result since M97 in ONE configuration:** M98's ABM order 8 on the
carrier (`h` = 1 phase, bootstrap) · M99's reduced RHS (`ρ⁻¹` ONLY, verified 1.522e-15) ·
M100's dense lanes not Newton (2,465 LUT/62 C8 vs 8,160/640) · M101/M102's fixed
tick-covariant basis (+3.4% LUT) · M103/M104's closed-form sub-phase fold, order 4, **zero
hardware** · M105's **one periapsis weight set per body**, carried by `Tⁿ`.

| body-epoch | baseline | **H canonical** | H/E | H/A | H/`a` |
|---|---|---|---|---|---|
| Mercury 2020 | 705 km | **5,172 km** | 1.000 | 7.34 | 8.93e-05 |
| Venus 2020 | 2,148 | **13,487** | 1.000 | 6.28 | 1.25e-04 |
| EMB 2020 | 1,423 | **12,858** | 1.000 | 9.03 | 8.59e-05 |
| Mars 2020 | 11,965 | **38,475** | 1.000 | 3.22 | 1.69e-04 |
| Mercury 2010 | 2,696 | **5,302** | 1.000 | 1.97 | 9.16e-05 |
| Venus 2010 | 2,146 | **5,338** | 1.000 | 2.49 | 4.93e-05 |
| EMB 2010 | 4,393 | **15,544** | 1.000 | 3.54 | 1.04e-04 |
| **Mars 2010** | 15,636 | **11,546** | 1.000 | **0.74 — BEATS the baseline** | 5.07e-05 |

**`H/E = 1.000` everywhere, worst 0.0003. rc=0, 13 of 13 gates.** Beats bare Kepler on all
8, min gain 4.55×. ⇒ **THE OLDEST OPEN ITEM IN THIS FILE IS CLOSED: the bench's canonical
config and the RTL compute the same thing.**

**THE NATIVE BUILD, END TO END:** state = 600-cell label + ℤ[φ] limbs, lanes never leaving
the nine shells (`{0,±2,±4}`, **exact forever**) · advance = the tick, 74 adds, **0
multipliers**, every coefficient a wire/shift/Fibonacci lane shift · epoch = `Tⁿ` + a
literal, **no refit** · clock E, no transcendental solve · **2,549 LUT / 677 FF / 63 CARRY8
/ 0 DSP**, ONE netlist source for every body, 3,480 integer checks 0 mismatches, planted
control firing 96.

### ⛔⛔⛔ M107 — "UNIT GAIN" IS WRONG BY UP TO 264×, AND I WROTE IT SIX TIMES

**Measured** by perturbing `r₀`/`v₀` and re-propagating:

| body | `r₀ +1 km` radial | at +100 km | along-track pos | `v₀` along-track |
|---|---|---|---|---|
| Mars | **28.48** | 28.48 | 0.58 | 2.35 |
| EMB | **75.82** | 75.83 | 0.63 | 3.05 |
| **Mercury** | **263.55** | 257.53 | 3.15 | 2.98 |

**Linear across two decades** ⇒ a real amplification, not a nonlinearity. ⚑ **Mechanism
stated BEFORE the run** (radial error → `a` → period → along-track drift growing LINEARLY),
which is why along-track position barely amplifies and radial amplifies by hundreds — **the
asymmetry is the signature.** Zero control **0.000e+00, exact.**

⚑ **BUDGET NOW CLOSES, but only because the gain was measured.** Input error that would
explain ALL of config H's residual: **Mercury 20.1 km · EMB 169.6 km · Mars 1,350.9 km.**
DE441's inner-planet uncertainties are orders below 20 km ⇒ **the input is NOT dominant;
the residual really is the method.** ⛔ **But carry the gain wherever the residual is
quoted: below ~5,000 km at Mercury, anyone improving the method must bound the input to
better than 20 km or be optimising against noise.**

⛔ **LIMITS: measured on the BARE KEPLER arc (corrected-arc gain NOT MEASURED) · Venus NOT
MEASURED · cross-track NOT MEASURED · DE441's error vs REALITY still NOT MEASURED and no
self-consistency test can reach it.** ⚑ The file's printed precision IS measured and is
negligible: 16 significant digits ⇒ ~1e-7 km = 0.1 mm.

### ⚑⚑⚑ M108 — THE RHS IS IN RTL, AND IT IS WHERE THE BILL LANDS

`zrhs.sv` builds M99's reduced form `rho2acc_i = KMU·rinv·(−dr_i + 3u_i(u·dr))`.
**Sim ZRHS_PASS: 192 checks, 0 mismatches, planted control differs 192/192.**

| | CLB LUT | CARRY8 | DSP |
|---|---|---|---|
| **`-max_dsp 0`** | **7,726** | **633** | 0 |
| **DSPs allowed** | **238** | **18** | **12** |

**32× fewer LUT with DSPs**, and 7,726 is **3.0× the whole harmonic source** (2,549).
⇒ **THE SPLIT IS NOW MEASURED: the lattice part is adds and shifts (74 adds, 0 multipliers,
63 C8); the RHS contraction is NOT.** Nine runtime×runtime products from two vector
contractions — **no lattice trick removes a dot product between two runtime vectors.**
⚑ First block in the stack that genuinely wants DSPs, and the order's point lands here:
*0 DSP is not a nativity test.* **It did not stay in adds and shifts, and that is the
physics, not my arithmetic.** ⛔ I refused the shortcut: `u_i` as 90 per-phase literals is
a PHASE→VALUE TABLE. `u` stays a lane sum.

⛔⛔⛔ **THE FAULT CLASS THAT COST THE BUILD — A QN VALUE REACHING 1 NEEDS MORE THAN N
SIGNED BITS** (max is `2^(N−1)−1`, so `1.0` = `2^N` wraps NEGATIVE). **Three times in one
module:** `u_i` ±1 → `−245220` became **`+16924`** · `KMU` = `1<<(W−1)` → **most-negative**
· `rinv` ∈[0.83,1.26] → `13,490,247` became **`−3,286,969`**. And **W+1 was still short**
for `rinv` (1.3 in Q24 = 21,810,380 > 2²⁴) — needs **W+2**. ⚑ **My own fit assert caught
that on its FIRST run and the generator refused to emit.**

⛔ **FOUR WRONG DIAGNOSES BEFORE PROBING:** the `automatic` initialiser (fixed —
**byte-identical output**, which ruled it out) · the sign-extension replication idiom
(removed wholesale — still byte-identical) · `KMU` overflow (**true and fixed**, still not
the cause) · then the probe pinned it in ONE run. ⚑⚑ **THE TELL WAS A CONSTANT RATIO:
`acc` wrong by exactly −4.104 on all three components, and a constant ratio means a SHARED
SCALAR, not structure.** `rinv` is the only scalar shared by all three; I had that number
for two rounds. ⛔ My own order says *probe before a negative leaves my mouth* — **the rule
is probe FIRST, not probe when stuck.**

### ⛔⛔⛔ M109 — THE MULTIPLY COUNT DOES NOT PREDICT THE COST

**`û` is now PRODUCED, not assumed.** `û = ρ⁻¹w`, `w = M·r_plane/a`, and **`w`'s components
are 5 lanes FLAT at every eccentricity** (DC + harmonic 1, like `ρ`; rep err 2.1e-14).
Identity `ρ²dgrav3 = (MU/a³)[−ρ⁻¹dr + 3ρ⁻³w(w·dr)]` verified **2.309e-15**, control 1.299e-01.
**Both routes cost 12 runtime products** — normalising only moves the ρ power between the
vector and the scalar. I built route B on that basis. **The cost contradicted the count:**

```
ROUTE A  zrhs 7,726 + zuvec 3,114 = 10,840 LUT /  873 C8   <- WINS 1.40x / 1.50x
ROUTE B  zrhs2                      15,212 LUT / 1,309 C8   (e_max 0.21)
```

⛔ **Wrong explanation 1 — "A's figure excluded `û`."** TRUE, and I built `zuvec` rather
than argue it (3,114 LUT). Correcting it did **not** flip the verdict.
⛔ **Wrong explanation 2 — "B pays for e=0.5 headroom."** MEASURED FALSE: the whole
headroom is **4.7%** (15,212→15,920 across e_max 0.21/0.30/0.50). ⚑ My suspect was
innocent, and I only know because I swept the knob instead of asserting it.
⚑⚑ **WHAT COSTS IS OPERAND WIDTH, NOT COUNT.** B's context is 60 bits vs A's 52;
multiplier area goes as width², `(60/52)² = 1.33`, times 12-vs-9 in-module = 1.78 predicted
against 1.40 measured. ⇒ **Same shape as M100 INVERTED: there I counted registers and was
wrong by 3.3× because multiplies cost; here I counted multiplies and was wrong because
width costs. BOTH TIMES I COUNTED THE QUANTITY THAT WAS EASIEST TO COUNT.**

⛔ **`zuvec` IS SYNTHESISED BUT NOT SIMULATED** — no TB, no planted control, no host
comparison. Its cost is real; its **correctness is NOT MEASURED**, and M108's width faults
were found by simulation, not synthesis. **Route A is NOT verified end to end.** `zrhs2`
is (192/192). ⛔ `tri` is a reserved net type — my first emission used it as a signal name
and both tools refused; rc branching correctly said NOT MEASURED, not a fake zero.

### ⚑ M110 — ROUTE A VERIFIED END TO END, AND THE CHEAP BUILD WAS UNDER-PRECISE

`zrhsa.sv` wires `zuvec` → `zrhsq` in ONE top with a TB checking **both stages**:
```
ZRHSA_STAGE1 u   checks=192 mismatches=0
ZRHSA_STAGE2 acc checks=192 mismatches=0
ZRHSA_CONTROL planted differs 192/192     ZRHSA_PASS
```
| top | `-max_dsp 0` LUT / C8 | DSPs allowed |
|---|---|---|
| `zuvec` | 3,156 / 255 | **0 LUT, 6 DSP** |
| `zrhsq` | 19,388 / 1,714 | 884 LUT, 36 DSP |
| **`zrhsa`** | **22,544 / 1,969** | **884 LUT, 42 DSP** |

⛔⛔⛔ **AND I CORRECTED MYSELF INSIDE THE SAME BELL.** Seeing 22,544 vs M109's 10,840 I
wrote *"my scale decision cost 2.08×, `(26/18)²=2.09` predicted it."* **WRONG.** In `zuvec`
`u = (w·r1) >>> W`, so **`u` carries 24 FRACTIONAL bits**; the 26-bit word only holds
`|u| ≤ 1`. M108's `WU=18` carried **18 fractional bits**. ⇒ **The two builds are different
PRECISIONS, not one model at two costs.**

**Controlled sweep** (same draws every width; denominator `3|dr|`, which cannot vanish):
monotonic at **~4× per 2 bits**, control at 4 bits fires 6.718e-02.
```
16 bits 1.634e-05 ABOVE | 18 bits 4.093e-06 ABOVE  <- M108, 20x OVER BUDGET
20 bits 1.046e-06 ABOVE | 22 bits 2.521e-07 ABOVE
24 bits 5.912e-08 BELOW the 2.01e-07 datapath  <- THE DESIGN POINT
```
⇒ **M108's 10,840 LUT build was UNDER-PRECISE BY 20×, not efficient. 22,544 LUT is the
honest cost.** M100's shape again: *the cheap build was cheap because it was wrong.*
⛔ **A cost comparison between two different precisions is not a cost comparison.**

⛔ **The FIRST sweep was NON-MONOTONIC (18→1.879e-04, 20→2.618e-04) — two faults, mine:**
a shared RNG so each width saw DIFFERENT draws (a tail statistic, not a dependence), and
**a denominator `|3u(u·dr)|` that VANISHES when `dr ⊥ u`** — M46's trap exactly. Only after
both fixes did the 4× law appear.

⛔ **SEPARATE FAILURE MODE: quantising `u` breaks `|u|=1`**, and the identity is exact ONLY
for a unit `u`. Norm error 8.4e-08 at 24 bits — same order, but a different KIND of error.
A renormalise would cost a divide. **NOT BUILT, NOT MEASURED.**

### ⚑⚑⚑ M111 — THE CRITICAL PATH IS THE DEPENDENCY CHAIN, NOT THE WIDTH

**First timing number `zrhsa` has ever had** (registered wrapper; its FFs are not datapath):
```
-max_dsp 0  WNS@10ns -8.790 | @20ns +1.143 | @40ns +20.442   22,547 LUT  0 DSP  70-75 levels
DSPs ok     WNS@10ns -6.419 | @20ns +3.466 | @40ns +23.466       884 LUT 42 DSP  49 levels
```
**Post-synth path ≈ 18.9 ns (LUT) / 16.5 ns (DSP) = 53 / 61 MHz.** ⛔ **NOT quoted as
achieved** — at this project's 2.49× derate (M51, measured on a DIFFERENT block) that is
~21 / ~24 MHz, and **no route has been run.**

⚑⚑ **DSPs buy 25× THE AREA AND ONLY 13% OF THE TIMING** (22,547→884 LUT; 18.86→16.53 ns),
still 49 logic levels with every multiply in a hard block ⇒ the five dependent multiplies
`w·r1 → u·dr → u_i(u·dr) → ×ρ⁻¹ → ×KMU` are the path.

**PREDICTION STATED BEFORE THE RUN** — *"if the chain is the limit, 1-deep should be ~1/5
of 5-deep"*:
| depth | mode | path | LUT | DSP | levels |
|---|---|---|---|---|---|
| 1 mult | `-max_dsp 0` | **4.56 ns** | 3,156 | 0 | 17 |
| 1 mult | DSPs ok | **3.01 ns** | **0** | 6 | 6 |
| 5 mult | `-max_dsp 0` | **18.86 ns** | 22,547 | 0 | 71 |
| 5 mult | DSPs ok | **16.53 ns** | 884 | 42 | 49 |

**Measured 4.14× / 5.49× against ~5× predicted.** ⇒ **THE CHAIN IS THE LIMIT.** ⚑ A
prediction made before the run is what makes this evidence rather than a story fitted
after — same discipline as M66's J2² and M98's convergence exponents.
⇒ Pipelining 5 deep projects **~4.6 ns (219 MHz post-synth, ~88 MHz derated)** in LUTs or
**~3.0 ns (332 / ~133 MHz)** with DSPs — **a PROJECTION, NOT MEASURED.**
⚑ `zuvec` with DSPs is **0 LUT, 6 DSP, 3.01 ns** — the cleanest block in the stack.

⛔ `create_clock` BEFORE `synth_design` fails ("No open design") — it must come via
`read_xdc`. All six cells reported **NOT MEASURED, not a fake zero.**

⇒ **NEXT: (a) THE PIPELINED MODULE IS NOT BUILT — the 4–5× projection rests on the 1-deep
measurement and nothing else. (b) NO PAR anywhere; the 2.49× derate is borrowed from
another block and has never been measured on `zrhsa`. (c) The ABM register file (8 force
vectors × 6 components) is now the ONLY major unbuilt datapath piece.**

### `zharmrec` — `cm[0:9]` IS CLOSED. The harmonics are a ℤ[φ] recurrence.

- Tick eigen-angles measured `{±84,±156}` = `7×12`, `13×12` (det +1, orthogonal 5.6e-17).
- `d_k = Re(conj(q)Cᵏq) = A cos(84k) + B cos(156k)` exact, **4.94e-15 over all 120 seeds**.
- **`A` takes only FOUR values, 30 seeds each — a CLOCK LABEL**, ordered by latitude, swap
  pairs reproducing the derived coset map `[3,2,1,0]`. Not in ℤ[φ]/2 (M75 holding).
- A **stride-`s`** clock carries harmonics `7s`,`13s` mod 30; `7·13 ≡ 1`, so `s = 13m mod 30`
  reaches every `m`. **`cos(mE)` is READ OFF A CO-RUNNING CLOCK, never computed.**
- ⚑⚑⚑ **`2cos(12h)` is degree 4 and NOT in ℤ[φ] — but the PRODUCT polynomial's
  coefficients ARE, 11/11 strides.** Every coefficient is `±φ`, `1`, `2`, `±φ⁻¹` ⇒ a wire,
  a shift, or **one Fibonacci lane shift**. Lanes obey their recurrence to **8.882e-16 over
  70 ticks**, wrong-recurrence control fires at 6.47. **74 adds, 46 regs, 0 multipliers.**
- Lane values are **the nine shells, limbs `{0,±2,±4}` forever** ⇒ exact in ℤ[φ]; the only
  approximation in the block is the W-bit literals.
- ⚑ **ONE SOURCE, MANY WEIGHT SETS**: `dgrav3` needs `ρ⁻³` *and* `ρ⁻⁵`; same lanes, same
  registers, different literals. **The second power is free.**

| e | lanes | regs | CLB LUT | FF | CARRY8 | DSP |
|---|---|---|---|---|---|---|
| 0.0167 | 6 | 5 | **698** | 145 | 12 | 0 |
| 0.0934 | 10 | 9 | **1,154** | 233 | 27 | 0 |
| 0.2056 | 12 | 11 | **1,390** | 297 | 34 | 0 |
| 0.5 | 16 | 15 | **1,835** | 341 | 53 | 0 |

vs `zharm3n` 1,962 LUT / 134 CARRY8 **with `cm` off-chip**: 41% fewer LUT, 80% fewer carry
chains, input closed. All sims 0 mismatches; planted-fault control fires every run.

### ⛔⛔⛔ THE TWO THINGS THAT COST ME TWO RUNS — WRITE THESE DOWN

1. **`⟨q,Cᵏq⟩` IS EXACTLY EVEN IN `k`** (measured `0.000e+00`, all four clock seeds) —
   symmetric inner product, orthogonal `C`. **The self-dot lanes span only the 16-dim EVEN
   subspace: cosines, no sines.** `ρ = 1 − e cos(λ−ω)` is even **only about periapsis**; I
   fitted there and read at `λ₀`. **Mercury read 6.8e+80 km.**
   ⇒ **THE SINES COME FROM CROSS-DOTS `⟨V[a],C^{sk}V[b]⟩`, `a≠b`** (not even: 1.618,
   1.000) **and they obey the IDENTICAL recurrence** — same coefficients, new seeds only,
   worst 4.441e-16. The order-4 polynomial annihilates `sin` too, so **the sines cost no
   new structure.**
2. ⛔ **MY DEFINING-IDENTITY GATE PASSED AT 1.398e-13 WHILE MERCURY READ 6.8e+80 km**,
   because I built `rr` from the same periapsis origin as the weights. **A control
   constructed from the object under test is not a control.** It now witnesses against
   `tgi.plane_rho`/`tgi.dgrav3` themselves, four `λ₀`, with a wrong-origin control that fires.

### ⛔⛔ AND MY NOISE CONTROL VOIDED THE SPAN CLAIM — SPARSITY IS THE ONLY CONTENT

With cross-dots the basis is **rank 30 of 30** on 30 phases and fits **white noise to
8.571e-15**. *A rank-30 basis on 30 points IS the phase→value table the order forbids.*
Lanes needed at 1e-8 vs theory `1+2H`: **0.0068→11 (7) · 0.0167→15 (9) · 0.0934→21 (15) ·
0.2056→26 (19) · 0.5→30 (35, exceeds 30 so the carrier cannot hold it)**. Noise needs all
30 (**fires**), sawtooth 28. ⛔ **At `e ≳ 0.2`, 26-of-30 is close enough to a table that I
will not call it native.**

---

## WHERE THE PHYSICS STANDS

One JPL Horizons state in, four years out, against **withheld** DE441. `rc=0`.

| body | orbit radius | 4-yr error | per day | per year | as time | vs Kepler |
|---|---|---|---|---|---|---|
| Mercury | 59.1M km | **705 km** | 0.48 km | 176 km | 14.9 s | 47.2× |
| Venus | 108.2M km | **2,148 km** | 1.47 km | 537 km | 1.0 min | 42.9× |
| EMB | 149.6M km | **1,423 km** | 0.97 km | 356 km | 47.8 s | 51.4× |
| Mars | 229.0M km | **11,965 km** | 8.20 km | 2,993 km | 8.3 min | 17.2× |

2010–2014 epoch runs 2–4× worse (Mercury 2,696; Mars 15,636). Residual
**9.51e-06 … 6.86e-05 of `a`** across all 8 body-epochs.

**vs conventional:** native full stack **741 ms → 15,636 km**; RK4 N-body at 512,000 steps
and **359,518 ms is still at 21,620 km** — 485× the cost and it has not caught up. The
native arc is closed form, **36.1 µs/state regardless of horizon** (clock E, not M).

⛔ **The limit is FIRST-ORDER TRUNCATION in the variational derivation**, converged under
16× refinement. The RTL datapath adds only 2.01e-07 of `a` (Mercury 11.6 km, Mars 45.8 km)
— **arithmetic is not the limit.** GR uncarried (~480 km of Mercury's, a HYPOTHESIS never
propagated). Input ephemeris error NOT MEASURED; **GAIN MEASURED 28×/76×/264× RADIAL (M107), NOT unity**.

---

## THE RTL — `zmanip_top` = **2,331 CLB LUT / 163 FF / 140 CARRY8 / 0 DSP**

| block | what | LUT | CARRY8 | verification |
|---|---|---|---|---|
| `zharm3` | ⌐z⌐⁻³ by carrier harmonics | 3,585 | 517 | 0/200 ×3 ecc |
| **`zharm3n`** | **same, as NAF shift-adds** | **1,962** | **134** | 0/200 vs binary + host |
| `zclock4` | 4 clocks + elaboration conjoin | 270 | 0 | 4 gates, exact closure |
| `fib_lane_shift` | the φ-ladder | 91 | 6 | Fibonacci oracle + width control |
| `zdot` | the dot, nine shells | 162 | 0 | **14,400/14,400 exhaustive** |
| `zshadow` | orthogonal shadow, top pair | 356 | 0 | knob, **measured inert** |
| `zband` | the seam scheduler | 14 | 0 | 4 gates incl. period-15 |
| `zparity` | ⛔ binary half — INCOMPLETE | 13 | 0 | 5 gates; cannot express balance |
| **`ztrit`** | **the φ state-sign, TERNARY** | **16** | 0 | 4 gates: 45/30/45, fault 0, swap 0, sum 0 |
| `zconjoin` | the measured structure | **0** | 0 | constants, asserted |

**`zharm3n` IS now in `zmanip_top`** (3,946 → 2,323 LUT, CARRY8 523 → 140). `ztrit` too
(+8 LUT). Both verified.

---

## THE STRUCTURE, ALL MEASURED

**Four clocks** — the tick's 120 nodes in 4 disjoint 30-cycles, seeded at nodes 0,2,4,18:

| clock | name | max⌐w⌐ | path | band crossings |
|---|---|---|---|---|
| 0 | MERIDIONAL | 1.00000 | 33.89 | 4 (pierces always) |
| 1 | GRAND OBLIQUE | 0.80902 | 27.42 | 6 |
| 2 | MINOR OBLIQUE | 0.80902 | 22.18 | 6 (never pierces) |
| 3 | EQUATORIAL | 0.50000 | 12.94 | 14 |

**Coupling matrix** (shadow slots of 900): every clock sends **120 to itself, 420 to its
coset partner, 180 to each other**. `partner = [3,2,1,0]`, derived. SVD spectra pair
`{0,3}` and `{1,2}` exactly as the cosets do.

**The seam** — the 4 clocks partition the w=0 band **exactly: 4+6+6+14 = 30**. Rendezvous
counts: **MERID–GRAND 0 (never)**, MERID–MINOR 2, MERID–EQUAT 2, GRAND–MINOR 4,
GRAND–EQUAT 4, MINOR–EQUAT 4. **Period 15**, visit word `EMGEEEMMEGMEGME`.
⚑ The band resolves a degeneracy the coupling cannot: both partner pairs couple at 420,
but axis partners meet **2×** and oblique partners **4×**.

**Every shadow is 5 × (K₆ minus a perfect matching) = 5 octahedra**, 6 vertices, degree 4,
3 antipodal axes each — uniform across **all 120** nodes. The removed matching IS the
antipodes (`q·(−q) = −1`, shell 8). **30 orthogonals = 5 octahedra = 15 axes.**
Shared shadow: oblique pair **10 = 5 axes**, axis pair **6 = 3 axes = one octahedron**.
`(H5,H6)` is a **unique address** — 120 coordinates, 120 nodes, 24×20 grid 25% occupied.

**The dot is nine values** — `Re(conj(q₁)q₂)` is a class function; census
`120/1440/2400/1440/3600/1440/2400/1440/120`; every value has limbs in `{0,±2,±4}`;
**φ/2 IS the pair (0,2)**.

---

## ⚑⚑⚑ THE STATE IS TERNARY — AND THE CORPUS PREDATES IT

CO, `091430Z`: *"the physics corpus is at a state of research that precedes and doesn't
inherit the work with the ternary phi sign state."*
⇒ **The corpus's `{I,C,P,T} ≅ V₄` is BINARY. Do not force the trit into it.**

The sign state is **{φ−1, φ, φ+1} = {(−1,1), (0,1), (1,1)}** — one limb pair differing
only in the a-limb, so **the trit IS the a-limb**: it rides in the integer lane while φ
carries the state, costing nothing extra.
- `(φ−1)(φ+1) = φ` **exactly in the limbs** — outer × outer = middle, and **no other pair
  of the three does it** (control fires).
- `(φ−1)+(φ+1) = 2φ` — evenly spaced, step 1 in the a-limb.
- `N(φ−1) = −1, N(φ) = −1, N(φ+1) = +1` — **units**, exactly invertible, no division.
- ⚑ **Balance is φ, a UNIT — not an absence that annihilates.** *"There is no 0 in this
  machine; 0 defines a state of BALANCE"* becomes arithmetic, not convention.

**Each ternary state is TWO BINARY SIGNS — the up and down plates:**
`p=1,m=0 → φ+1 above` · `p=0,m=1 → φ−1 below` · `p=0,m=0 → φ, BALANCE` ·
`p=1,m=1 → IMPOSSIBLE` (`fault` asserts; 0 of 120 measured).
**Negation is the p↔m SWAP**, so `C¹⁵ = −q` is a wire crossing — verified every phase,
every clock. Same signed-digit encoding NAF uses in `zharm3n`: **the sign state and the
arithmetic now share one representation.**

⚑ **Census 45 above / 30 BALANCE / 45 below.** The binary 60/60 was averaging the seam
into the halves. **The 30 balance phases ARE the seam** — the same 4+6+6+14 the band
walks. The trit is 15-ANTI-periodic where the band is 15-periodic: **the band sees |·|,
the trit sees the sign.**

⚑ The ternary may map onto the 120-cell's three phases — up, down, shadow (CO's
observation, NOT yet tested).

---

## ⚑⚑ THE CORPUS CONNECTION — `NewFindings/The_Hunt_Codex.docx.md` §3–5, graded THEOREM

| symmetry | map on ℍ | signature |
|---|---|---|
| **C (charge)** | `x ↦ x̄` conjugation | det −1 on Imℍ, a reflection |
| **P (parity)** | `x ↦ −x̄` signed conjugation | det +1, a rotation |
| **T (time)** | backward screw, fixed handedness | reverses the arrow, shift 0 |

**`CPT = I` exact on all 120 vertices. `{I,C,P,T} ≅ V₄`. CP=T, CT=P, PT=C.**
*"CPT is native."*

⚑ **"The four H30 clocks admit TEN arrangements — five per colour orbit × two
charge-conjugate families."** C and P **SWAP** the families A↔B; T **FIXES** each and
reverses its arrow. **"The seam carries the symmetries."**
⇒ This explains why my within-one-clock arm-sum tests found nothing: **C and P act
BETWEEN arrangements**, T acts on the **traversal**.
⇒ **`C` is the conjugate — which `zshadow` already computes as its down arm and
`ztick8_inv` as the free inverse. The charge operation IS the down plate.**
⚑ The free ℤ₂: total arbiter lean over the four clocks is **−93**, "the arbiter chose
BELOW." Set once at the first tick; no internal operation flips it.

**NEXT BUILD:** the ten arrangements (5 colour × 2 charge), and C/P/T as RTL involutions.

---

## ⛔ OPEN, AND THE TRAPS THAT KEEP CATCHING ME

- ✅ `zharm3`'s `cm[0:9]` **CLOSED by `zharmrec` (M97)** — see above. The old claim that
  cos(mE) comes from the up/down arm sum stays **WRONG AS STATED** (arm-sum ratio
  seed-dependent, stdev 5.77e-01); the real source is a **stride clock's dot**, and the
  arms' two planes at 84°/156° are exactly why the self-dot is a *pair* of cosines.
- ⛔ **NEW TOP OPEN ITEM: the STEP SIZE.** RK4's midpoints force `h = 2` carrier phases,
  so 15 steps/rev is the finest on-lattice stencil, and that resolution — not the force
  model — is the entire accuracy cost (B−A up to 61,959 km vs C−B at most 3,073). The
  work order's found form already names the fix: **"sub-tick direction"**.
- ⛔ **Sparsity degrades with eccentricity** (26 of 30 lanes at Mercury). Beyond
  `e ≈ 0.35` the theoretical Fourier dimension exceeds 30, so the carrier genuinely
  cannot represent `ρ⁻ᵖ` — the model saturates, which is correct, but it is a hard limit.
- `zshadow` is **inert** against the current residual at both scales (arc means all land
  in shell 4; per-sample pooled corr −0.1007 over 1,168 points, signs flipping between
  epochs). The residual tracks **distance** (corr with `a` = +0.866).
- ⛔ **THE NULL:** with 8 body-epochs, pure noise beats the `a`-correlation **0.54%** of
  the time. The "72 of 10,000" was a **tail count** (72,50,46,52,53,61,49,51; theory
  53.9). **The residual is 76% Mars.** More knobs is the wrong move; derive, then test cold.
- `zcasc3`/`zrad3`/`zinv3` live on branches `z/*` as measured dead ends — **`z/zrad3` and
  `z/zcascade` carry NOT_REPRODUCIBLE.md** (emitted from heredocs, no generator).

**Recurring faults, in the order they keep happening:**
1. **Width assumptions carried across representations** — `znbody` 142,907 LUT from one
   `W` for two physical quantities; `zharm3z` 5,697 from a binary assumption in a ℤ[φ] build.
2. **Product width in a self-determined context** — truncates before the shift. Hit
   `zrad3` (220/220 mismatches) *after* I wrote the warning in `gen_zinv3.py`.
3. **Testbench off-by-one** — sampled after the edge. Uniform counts (120 = 4×30) mean
   off-by-one; drift scatters. **Fixed in one TB and not carried to the next.**
4. **A constant is collected at ELABORATION or not at all** — latching made it worse.
5. **Gates that assert the shape I expect instead of the property I need**, including
   tautologies printing `0.000e+00`.
6. **Stale snapshots after a failed compile** return byte-identical results. Branch on rc.
7. **A CONTROL BUILT FROM THE OBJECT UNDER TEST** — M97's identity gate passed at
   1.398e-13 while the physics was wrong by 6.8e+80 km, because gate and model shared a
   phase convention. **Witness against the real function, not my reconstruction of it.**
8. **An assumption written only in prose is not a constraint** — M97's "the stencil is
   on-lattice" was a docstring, never a gate, and `int()` truncation broke it silently.
9. **A gate threshold that contradicts the design** measures my arithmetic, not the model
   (asserted 1e-9 against a basis selected to 1e-8).
10. **A complete basis is not a model.** Rank 30 on 30 points fits noise. Report SPARSITY.

---

## REPRODUCE

```bash
python3 host/horizons/validate_stack.py       # 3 gates, rc=0, the 8 body-epochs
python3 host/horizons/bench_zharmrec.py       # M97: the decomposed physical benchmark
python3 rtl/gen_zharmrec.py --selftest        # the harmonic recurrence, host gates
./rtl/run_zharmrec.sh 0.0167 0.0934 0.2056 0.5  # gen -> sim (+planted fault) -> synth
python3 host/horizons/inv3_modes.py 2010-2014 # does the mantissa matter
python3 rtl/gen_zdot.py --selftest            # host gates, no Vivado
python3 rtl/gen_zharm3.py --selftest
./rtl/run_zharm3.sh 0.0167 0.0934 0.2056      # generate -> sim -> synth, rc=0
```
Vivado: `source /tools/Xilinx/2026.1/Vivado/settings64.sh`, part `xck26-sfvc784-2LV-c`,
OOC, `-max_dsp 0`, `VIVADO_MAXTHREADS=1`, `LIBRARY_PATH=/usr/lib/x86_64-linux-gnu`.
**Synth→route derate on this project: 2.49×. NO PAR, NO BITSTREAM, NO SILICON.**
