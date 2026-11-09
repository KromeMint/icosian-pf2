# STATE — read this first after compaction

`091427Z NOV 26` · repo `github.com/KromeMint/icosian-physics-general` (private) · `main`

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
propagated). Input ephemeris error **NEVER MEASURED**, adds at unit gain.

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

- `zharm3`'s `cm[0:9]` is an **EXPOSED INPUT**. My claim that cos(mE) comes from the
  up/down arm sum is **WRONG AS STATED** — the arm-sum ratio is **seed-dependent**
  (stdev to 5.77e-01), so it is not a scalar cosine. The arms mix two rotation planes
  (84° and 156°). **Unresolved.**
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

---

## REPRODUCE

```bash
python3 host/horizons/validate_stack.py      # 3 gates, rc=0, the 8 body-epochs
python3 host/horizons/inv3_modes.py 2010-2014 # does the mantissa matter
python3 rtl/gen_zdot.py --selftest            # host gates, no Vivado
python3 rtl/gen_zharm3.py --selftest
./rtl/run_zharm3.sh 0.0167 0.0934 0.2056      # generate -> sim -> synth, rc=0
```
Vivado: `source /tools/Xilinx/2026.1/Vivado/settings64.sh`, part `xck26-sfvc784-2LV-c`,
OOC, `-max_dsp 0`, `VIVADO_MAXTHREADS=1`, `LIBRARY_PATH=/usr/lib/x86_64-linux-gnu`.
**Synth→route derate on this project: 2.49×. NO PAR, NO BITSTREAM, NO SILICON.**
