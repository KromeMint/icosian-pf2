# M118 — THE SEPARATION IS BUILT, AND THE GEOMETRY IS 1.9% OF IT

`100209Z NOV 26` · branch `z/native-golden` · parent `89eb857`

`zdot`'s consumer, named **"NOT BUILT YET"** in `gen_zdot.py`'s own header since the day
`zdot` was written — and the module I nearly deleted for looking consumerless until the CO
stopped me (*"xdot IS USED... I was here when it was built"*).

---

## THE FORM

`r_i = ρ_i · n_i` with `n_i` a carrier **node** and `ρ_i = (a_i, b_i)/2^{e_i}`:

```
|d|² = ρ1² + ρ2² − 2·ρ1·ρ2·(n1·n2)
     = (ρ1 − ρ2)² + ρ1·ρ2·(4 − dot)/2        ← completing the square
```
The reduction takes **three** runtime products to **two**, exactly.

**MEASURED over all 120×120 = 14,400 ordered node pairs:** the dot `Re(conj(q1)·q2)` takes
exactly nine values, census **120/1440/2400/1440/3600/1440/2400/1440/120**, limbs in
`{0,±2,±4}`, antisymmetric about 0. Normalising by 4 (self-dot `(4,0)` → +1, antipode →
−1), the nine values of `(4−dot)/2` are **all tiny integer pairs**:

| dot | factor | |
|---|---|---|
| (−4, 0) | **(4, 0)** | ANTIPODE: `\|d\|² = (ρ1+ρ2)²` |
| (0, −2) | (2, 1) | |
| (−2, 0) | (3, 0) | |
| (2, −2) | (1, 1) | |
| (0, 0) | (2, 0) | ORTHOGONAL: `\|d\|² = ρ1² + ρ2²` |
| (−2, 2) | (3, −1) | |
| (2, 0) | (1, 0) | |
| (0, 2) | (2, −1) | |
| (4, 0) | **(0, 0)** | COLLINEAR: `\|d\|² = (ρ1−ρ2)²` **exactly** |

Every factor is a sum of at most two shifted copies ⇒ **zero multiplies in the geometry.**

---

## ⚑⚑⚑ THE SPLIT, MEASURED — AND IT SETTLES M112 IN BOTH DIRECTIONS

| | LUT | CARRY8 | share of LUT |
|---|---|---|---|
| `zsep` TOTAL | **8,381** | **679** | — |
| `u_dot` — **the geometry** | **162** | **0** | **1.9%** |
| `u_sq` — `golden_mul` | 3,597 | 318 | 42.9% |
| `u_cr` — `golden_mul` | 3,703 | 318 | 44.2% |
| alignment + `mulsmall` + adds | 919 | 43 | 11.0% |

**The two runtime amplitude products are 87% of the LUT and 94% of the carry chains. The
geometry is 162 LUT and ZERO carry chains.**

⇒ That is `gen_zdot.py`'s sentence turned into a number: *"9-valued dots TIMES AMPLITUDE
PRODUCTS — the geometry is discrete and free, the amplitudes carry the continuum."*

⛔⛔ **AND IT SETTLES M112 BOTH WAYS, WHICH IS WHY I AM REPORTING IT THIS WAY.** In M112 I
wrote *"no lattice trick removes a dot product between two runtime vectors — that is the
physics, not my arithmetic"* and built a 42-DSP binary multiplier array. That was **wrong
about the geometry** (free, 1.9%) and **right about the amplitude** (irreducible, 87%). I am
not going to overcorrect into "it's all free." **Two runtime ℤ[φ] multiplies remain and no
lattice fact removes them.**

---

## VERIFICATION — three closed forms, and the zero control bites

```
[PASS] COLLINEAR  |d|^2 == (rho1-rho2)^2    (29,24)   shell=0
[PASS] ZERO CONTROL  identical body => |d|^2 == (0,0) exactly
       ^ planted control reads (232,204) here -- caught
[PASS] ANTIPODAL  |d|^2 == (rho1+rho2)^2    (97,88)   shell=8
[PASS] ORTHOGONAL |d|^2 == rho1^2 + rho2^2  (63,56)   shell=4
[PASS] EXPONENT   5 + 5 => esep = 10 (an ADD, which is the point)
[PASS] ALIGN      unequal exponents align UP, esep=12
[PASS] OVF        never fired (no odd dot limb, no golden_mul overflow)
ZSEP_CTL  planted control caught on 3 gates (want EXACTLY 3)
ZSEP_PASS (0 failures)
```
Identical under `-debug off` and `-debug typical`, 9 lines compared.

⛔ **The zero control is the one the work order calls the one that matters**, and it bites:
a body separated from **itself** reads `(0,0)` exactly in `zsep`, and the planted control
reads **(232,204)** — it would claim a body is 232 units from itself.

⚑ Every expectation is computed **from the inputs** in the testbench's own ℤ[φ] arithmetic,
not read off the DUT. *A control built from the object under test is not a control.*

---

## ⛔⛔⛔ THE FINDING THAT PRICES AN ARCHITECTURAL RULE

I wrote the nine factors into `zsep.sv`'s header labelled **"shell 0 .. shell 8"** in the
order above. **Measurement showed it is the REVERSE:** `zdot` reports `shell=0` for the
**collinear** pair and `shell=8` for the **antipode**.

⚑⚑ **The mislabel could not cause a bug, because `ga`/`gb` are computed from `ca`/`cb` —
the dot's own limbs — and NOT from a 9-entry table indexed by `shell`.** Had I built that
table, the antipode and collinear rows would have been **swapped in silicon**.

⇒ So I built that mistake as the planted control. **`zsep_bad.sv` is the forbidden table,
indexed by `shell`, filled in my backwards order** — and the closed-form gates catch it on
exactly 3 of 4 (the orthogonal row is its own mirror, so it is correct even when reversed;
the gate count is **exact**, not an inequality).

⇒⇒ **"THE DATUM IS ITS OWN ADDRESS" is now a priced rule rather than a slogan: an index can
carry a labelling error into silicon; a computed value cannot.** The shell numbers are
deliberately *absent* from `zsep`'s literal table now — they are `zdot`'s business.

⛔ The nine literals are **not** the forbidden phase→value table: `shell` is not a counter
and not a name I assigned — it *is* the dot, computed from the limbs in place. A
phase→value table can be wrong for a state the counter never visits; this cannot, because
all 14,400 pairs land in the nine and **`tb_zdot` already gates that** (planted control
fires on 12,960 of 14,400). I removed my own duplicate census claim from `tb_zsep` rather
than double-count a gate I did not write.

---

## ⛔ TWO CORRECTIONS TO NUMBERS I HAVE BEEN QUOTING

1. **`WNS_zsep` came back BLANK — NOT MEASURED, not zero.** `zsep` is purely combinational
   (0 FF), so there are no register-to-register paths to report. Reporting a blank slack as
   a pass would be exactly the suppressed-error-is-not-a-zero failure.
2. **`golden_mul` is NOT 7,351 LUT / 704 CARRY8 unconditionally.** That is the **W=32
   default**. At **W=24** it is **3,703 LUT / 318 CARRY8**. The figure is width-dependent
   and I have been quoting it unqualified across several milestones.

---

## STILL OPEN

1. `zsep` is **not instantiated in `znative_top`** — it needs two bodies' amplitudes, and
   the top currently carries one. That is a top-level structure change, not this one.
2. **Re-price `NORM` now.** M117 measured `golden_norm` at 195 LUT/stage buying nothing
   because nothing accumulated. `zsep` is where amplitudes multiply — the growth
   `golden_norm`'s header warns about ("unnormalized C³⁰ needs 61 bits"). **Not yet
   measured with `zsep` in the loop.**
3. `zharmrec`'s magnitude limbs still fixed-point 34-bit.
4. `fib_lane_shift` still binary, `len` still a counter standing in for an exponent.
5. No divide: `1/|d|` and `1/|d|³` are `zharmrec`'s job, deliberately not smuggled in here.
6. **NO PAR, NO BITSTREAM, NO SILICON.**
