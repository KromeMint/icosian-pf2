# M115 — THE PHYSICAL BENCHMARK, AND THE RTL JOINED TO IT

`100104Z NOV 26` · branch `z/native-golden` · parent `0d806b9`

CO, in writing: *"I want a full benchmark and test on physical data, with results pushed to
the repo, favorable or not."*

This is two **separate** measurements, reported separately on purpose:
1. **HOST vs DE441** — accuracy in km against real withheld Horizons states.
2. **RTL vs HOST** — bit-exactness, integer to integer.

⛔ **They are not multiplied together in prose anywhere below.** Quoting the host's km
figure as "the native top's accuracy" would be the borrowed credential that produced M112.

---

## 1. HOST NATIVE FORM vs JPL HORIZONS (DE441)

One Horizons state in, every later state **withheld**. Nothing fitted. Frame
machine-checked by `hz.load()` (Sun body centre 500@10, Ecliptic J2000.0, ICRF, KM-S, TDB).
`GM_sun` is DE441's own integration constant. **μ = G(M_sun + m_body).**

### Elements recovered from ONE state
| body | a (km) | a err (km) | e | P (d) | P err % |
|---|---|---|---|---|---|
| MERCURY | 57,908,985.6 | −64.4 | 0.2056503 | 87.968910 | −0.0002 |
| VENUS | 108,207,621.1 | −378.9 | 0.0067446 | 224.696626 | −0.0019 |
| EMB (3) | 149,599,477.8 | +1,454.8 | 0.0167573 | 365.262229 | +0.0016 |
| MARS | 227,931,379.7 | −7,986.3 | 0.0935005 | 686.936223 | −0.0064 |
| JUPITER | 778,290,570.1 | −188,429.9 | 0.0487558 | 4332.272142 | −0.0073 |
| CERES | 414,279,781.3 | +589,531.3 | 0.0768747 | 1683.258887 | +0.0969 |
| **Earth(399)\*** | 149,653,795.9 | **+55,772.9** | 0.0171213 | 365.461188 | **+0.0561** |

### 4-year propagation residual
| body | 1st epoch | final | final/a | revs |
|---|---|---|---|---|
| MERCURY | 18.5 km | 32,161 km | **5.554e-04** | 16.60 |
| VENUS | 12.7 km | 89,786 km | **8.298e-04** | 6.50 |
| EMB (3) | 23.2 km | 61,726 km | **4.126e-04** | 4.00 |
| MARS | 30.1 km | 126,161 km | **5.535e-04** | 2.13 |
| JUPITER | 1,068.8 km | 797,360 km | 1.025e-03 | 0.34 |
| CERES | 265.6 km | 4,714,167 km | 1.138e-02 | 0.87 |
| **Earth(399)\*** | **10,063.0 km** | 2,136,414 km | **1.428e-02** | 3.99 |

⚑⚑ **The four inner bodies agree to within 2.01× on residual/a.** That tightness is the
evidence that one common cause is responsible — the omitted perturbations and the Sun's
motion about the barycentre — rather than a bug. M74 measured a pure Kepler arc to
**2.086e-14** (the double-precision floor), so the method contributes nothing at this scale.

### ⛔⛔⛔ TWO TRAPS I HAD WRITTEN DOWN AND FELL INTO ANYWAY

**(a) `test_vs_horizons.py` used the WRONG BODY.** It read `earth_4y.txt` = **Earth (399)**,
the Earth body centre, which wobbles about the EMB because of the Moon. Identical code path,
only the body changed:

| | a err | 1st epoch | 4-yr residual |
|---|---|---|---|
| Earth (399) | +55,773 km | **10,063 km** | 2,136,414 km = 1.428e-02 a |
| EMB (3) | +1,455 km | **23.2 km** | 61,726 km = 4.126e-04 a |

**34.6× worse.** ⇒ **THE TELL WAS THE FIRST EPOCH, NOT THE LAST.** A perturbation *grows*;
a bad initial fit is already wrong at t=0. Earth read 10,063 km at +10 d where Mercury read
18.5 and Mars 30.1 — **300× worse at the first sample cannot be perturbation growth.**
⛔ *"Horizons body 399 ≠ 3, pin the FRAME is not enough, pick the BODY"* has been in my
notes since M91. **Having the note is not the same as consulting it** — the M112 failure in
miniature. The 399 row is **kept in the table as the control**; a benchmark that deletes its
own worst number is not a benchmark.

**(b) μ must be G(M_sun + m_body), not GM_sun.** The two-body period depends on the *total*
mass. Measured period error:

| body | GM_sun | G(M+m) | |
|---|---|---|---|
| MERCURY | −0.0002% | −0.0002% | unchanged (mass negligible) |
| VENUS | −0.0015% | −0.0019% | unchanged |
| EMB | +0.0022% | +0.0016% | |
| MARS | −0.0063% | −0.0064% | unchanged |
| **JUPITER** | **+0.1825%** | **−0.0073%** | **25.0× better** |
| CERES | +0.0969% | +0.0969% | **unchanged ⇒ μ is NOT Ceres' problem** |

⚑⚑ **THE CONTROL ON THAT FIX IS TWO-SIDED, AND IT IS WHY I BELIEVE IT:** a real physics
correction must help where the mass matters **and do nothing where it does not.** Mercury
moves by −2.47e-05 percentage points, i.e. not at all. **A "fix" that improved every body
equally would be a fudge.** Jupiter's residual also improved 1.9× (1.919e-03 → 1.025e-03).

⛔ **CERES IS UNEXPLAINED AND I AM NOT GOING TO INVENT A REASON.** 1.138e-02 of a, 20×
the inner bodies, and μ makes no difference. It covers only 0.87 revs in the window and is
strongly Jupiter-perturbed — both plausible, neither measured. **NOT MEASURED.**

### Gates — all 6 PASS
```
[PASS] every real body's period recovered to 0.1% from ONE state
[PASS] inner-body residual/a agrees within 3x (one common cause)   spread 2.01x
[PASS] the wrong-body control is MEASURABLY worse (>5x)            34.6x
[PASS] ZERO CONTROL: dt=0 returns the input state to < 1 m         6.007e-08 km
[PASS] mu=G(M+m) FIXES Jupiter (>5x better)                        +0.1825% -> -0.0073%
[PASS] mu=G(M+m) does NOT move Mercury (the fudge control)         delta -2.47e-05
```
⚑ The **zero control** is the one the work order calls the one that matters: dt=0 must
return the input state. **6.007e-08 km = 0.06 mm.**

---

## 2. ⚑⚑⚑ THE RTL, AT THE REAL BODIES' ECCENTRICITIES — 1,440 INTEGERS, 0 MISMATCHES

This is the link that has never existed. `zpairform`'s amplitude is
`s = √(1−e²) = (SA + SB·φ)/2^WS`, a **literal ℤ[φ] pair**. So every real eccentricity is a
pair of ten-bit integers:

| body | e | s | (SA, SB)/2^WS | rel err of s |
|---|---|---|---|---|
| MERCURY | 0.2056503 | 0.9786255477 | (692, 811)/2¹¹ | 2.212e-07 |
| VENUS | 0.0067446 | 0.9999772548 | (1019, −610)/2⁵ | 1.654e-07 |
| EMB | 0.0167573 | 0.9998595861 | (642, 236)/2¹⁰ | 1.903e-07 |
| MARS | 0.0935005 | 0.9956192368 | (517, −162)/2⁸ | 1.209e-07 |
| JUPITER | 0.0487558 | 0.9988107311 | (827, 121)/2¹⁰ | 7.436e-08 |
| CERES | 0.0768747 | 0.9970407655 | (576, 906)/2¹¹ | 3.399e-07 |

⚑⚑ **Every eccentricity in the solar system lands to ~1e-7 in TEN BITS per limb, in adds
and shifts.** No DSP, no mantissa, no runtime multiply. That is `density.py`'s 1.859
bits/limb-bit result applied to the actual physical inputs — and it is the concrete form of
the retraction of M75's "field barrier."

### Result
```
       body     SA     SB   WS   checked  mismatch
    MERCURY    692    811   11       240         0
      VENUS   1019   -610    5       240         0
        EMB    642    236   10       240         0
       MARS    517   -162    8       240         0
    JUPITER    827    121   10       240         0
      CERES    576    906   11       240         0
  TOTAL 1440 integer comparisons, 0 mismatches
  ZPHYS_EF 0   (the tick's own exactness, all 6 bodies)
```
- **The comparison is on INTEGERS, so there is no tolerance to tune.** A relative-error
  gate with a vanishing denominator has burned me three times (M46, M110, zharm3); an
  integer identity cannot.
- **The oracle is NOT a second copy of the RTL.** The carrier and tick come from
  `plate/plate.py` (`V`, `TICK`, `CENTER` — built from the 600-cell), and the amplitude uses
  the ℤ[φ] product rule written out directly. *A control built from the object under test is
  not a control.*
- **It never forms `a + b·φ`.** M54: my own print read `0.000e+00` at rung 46 where the true
  value was ~1e-10, because that sum catastrophically cancels in float. Integers throughout.
- ⚑ **PLANTED CONTROL FIRES: perturb each `SA` by +1 ⇒ 648 of 1,440 disagree (45%).** The
  untouched 792 are phases where the arm difference is zero — including the fold at k=0 and
  k=15, where `s` provably cannot matter. So the zero is a **controlled** zero.
- ⚑ **All 1,440 lines byte-identical under `-debug off` and `-debug typical`**, per M113.

### ⛔ What section 2 does NOT say
- It does **not** measure accuracy against DE441. `s` is quantised to ~1e-7 and the oracle
  uses **the same literal**, so that quantisation is **invisible here by construction**. The
  floor is measured on the host and quoted from there — never inferred from a zero.
- `zpairform` emits the orbit in the **plane of its own carrier**; the host's inclination
  and node (`g = tan(i/2)·n̂`) are **not yet in RTL**.
- **NO PAR, NO BITSTREAM, NO SILICON.**

---

## WHERE THIS LEAVES THE CLAIM

**Defensible, as two joined-but-separate facts:** the host native form reproduces real
DE441 states to **4.1e-04 – 8.3e-04 of a over 4 years for the four inner bodies**, from a
single state with nothing fitted; and the RTL reproduces that form's numerator **bit-exactly
at all six real eccentricities**, with the amplitude as a literal ℤ[φ] pair costing **0 LUT**.

**Not yet defensible:** an end-to-end km figure for the silicon. That needs the inclination
and node in RTL, and the readout off the binary word (`golden_norm` imported, **still not
wired**). Named in M113 and unchanged.

**Open and unexplained:** Ceres' 1.138e-02 residual. **NOT MEASURED.**
