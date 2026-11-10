# M113 — THE NATIVE TOP SIMULATES, AND THE LONG POLE WAS A DIAGNOSTIC

`100043Z NOV 26` · branch `z/native-golden` · parent `985238f`
xck26-sfvc784-2LV-c, out-of-context, `-max_dsp 0`, 2.000 ns constraint

---

## ⛔⛔⛔ LEAD WITH WHAT CONTRADICTS ME: THE NATIVE TOP IS BIGGER AND HAS MORE FLOPS

| | LUT | CARRY8 | FF | WNS @ 2.000 ns |
|---|---|---|---|---|
| `znative_top` (final) | **3,934** | **153** | **967** | **+0.100** |
| `zmanip_top` (the drift) | **2,338** | 140 | 163 | +0.777 |

**1.68× the LUT and 5.9× the flops.** I am not going to dress that up. What makes the
comparison legitimate rather than damning is that the two tops do not do the same work:

- `zmanip_top` takes **`cm[0:9]` as an external input** — the force magnitude arrives from
  outside the force solve, which the CO ruled out in one sentence: *"the force magnitude
  does NOT enter externally its part of the force solve!!"* `znative_top` computes it.
- `znative_top` contains **the pair form**, which `zmanip_top` does not have at all:
  `u_arms` 224 LUT + `u_pair` 796 LUT = **1,020 LUT** of work with no counterpart.

## ⚑⚑ THE ONE CLEAN NATIVE-vs-BINARY DATAPOINT, AND IT IS GENUINELY MIXED

Same job — the force magnitude — two implementations:

| | LUT | CARRY8 | FF | external input? |
|---|---|---|---|---|
| `zharmrec` (ℤ[φ] recurrence) | **2,572** | **63** | 677 | **none** |
| `zharm3n` (binary) | **1,962** | **134** | 0 | **`cm[0:9]`** |

⇒ **carry chains cut 53%, LUTs up 31%, and the external input is gone.**
That is the honest exchange rate between golden arithmetic and binary here. It is not the
rout in either direction I have claimed at various points this watch.

## ⛔ TWO OF MY OWN EARLIER CLAIMS, CORRECTED BY THIS CENSUS

1. **`zseam` does NOT save area.** In context: `u_seam` **26 LUT** vs `u_band` 8 +
   `u_trit` 12 = **20 LUT**. It costs **6 more**. My earlier "26 vs 30, saves 4" was a
   standalone measurement that does not survive integration.
2. **`zseam` does NOT remove the phase counter.** `zparity` still needs it, so `u_clocks`
   is **252 LUT / 117 FF in both tops, identically.**
⇒ **The entire area argument for `zseam` is withdrawn. Only the nativity argument stands:
no phase→value table, no name standing in for a place.** That is still why it goes in —
but I was quoting a saving that does not exist.

## PER-INSTANCE CENSUS — where the native top's cost actually lives

| instance | LUT | CARRY8 | FF |
|---|---|---|---|
| `u_harm` (force magnitude) | **2,572** | **63** | 677 |
| `u_pair` (z via `golden_mul_cp`) | 796 | 84 | 50 |
| `u_clocks` (4 × `ztick8`) | 252 | 0 | 117 |
| `u_arms` (up/down arms) | 224 | 0 | 48 |
| `u_rad` (`fib_lane_shift`) | 91 | 6 | 46 |
| `u_seam` | 26 | 0 | 0 |
| `u_sheet` (`zparity`) | 8 | 0 | 0 |

⛔ **`u_harm` is 65% of the LUT and 41% of the carry chains — and it is the block I had
already named as NOT native (34-bit binary readout).** The native top's cost is dominated
by the one piece that is still unfinished. `golden_norm` is imported and **still not
wired**. The tick itself is 252 LUT for four clocks and **zero carry chains**.

---

## ⛔⛔⛔ THE SIMULATION HAZARD, RESOLVED — AND MY FIRST TWO DIAGNOSES WERE BOTH WRONG

`xelab -debug off` and `-debug typical` gave **opposite verdicts on identical RTL and
testbench**: `fold=0 ZNT_FAIL` vs `fold=2 ZNT_PASS`.

**Diagnosis 1 — signal pruning. WRONG.** I exported the arm limbs `pu/pd/psum/pdif` as
real ports. The disagreement survived. An independent limb-level witness showed the arms
read **correctly in both runs** (`arm diff==0 on 2 phases` either way), so they had never
been pruned.

**Diagnosis 2 — a self-referential `always_comb`** (line 39 read back `diff[k]`, which the
same block writes). Fixed it. **The disagreement survived.**

**Diagnosis 3 — correct.** The probe read `coincide = x`, not 0. **One `always_comb` was
writing two unpacked arrays AND a scalar**; the `-debug off` NonSizing Optimizer produced
correct `sum`/`diff` and literally **X** for `coincide` *from the same block*. Splitting
the scalar into its own block closed it:

```
-debug off      ->  ZNT_PASS
-debug typical  ->  ZNT_PASS     byte-identical verdict blocks
```

⚑⚑ **WHAT CAUGHT IT: the exact-count gate `fold_cnt == 2`.** `if (X)` is false, so an X
output reads exactly like a clean FAIL. **`>=1` or `<=2` would have passed one of those
runs silently.** Exact counts on structure, never inequalities.
⚑ **AND WHAT PROVED DIAGNOSIS 1 WRONG was the independent witness** — the TB computes the
fold from the limbs, not from the DUT's own `coincide` flag. *A control built from the
object under test is not a control.* The flag and the witness disagreed; that disagreement
is the entire finding.
⛔ **Every simulation reported earlier this watch ran `-debug off` and was therefore
suspect. This is the re-run.** `ZSEAM`, `ZHR`, `ZRHS*` still need the same treatment.

### Full verdict, identical under both elaborations
```
ZNT_SEAM    per clock = 4 6 6 14   total = 30   (want 4 6 6 14 = 30)
ZNT_TRIT    above=45 balance=30 below=45        (want 45 30 45 over 120)
ZNT_FOLD    arms coincided on 2 phases          (want EXACTLY 2: k=0 and k=15)
ZNT_WITNESS arm diff==0 on 2 phases (independent of coincide); mismatches=0
ZNT_ANTI    C^15 == antipode of the start on clock 0 : 1
ZNT_HEALTH  exact_fail=0 seam_fault=0 harm_fault=0 pair_exact_fail=0
ZNT_PASS
```

---

## ⚑⚑⚑ THE ARITHMETIC MEETS TIMING. THE LONG POLE WAS A FAULT CHECK.

**All 400 worst paths ended at `u_harm/fault_r_reg/D`** (−0.686 ns, 8 levels). Worst path
*not* in the fault tree: **+0.262 ns.** 937 non-fault D pins examined — the list length is
the control on the query.

⛔⛔ **This is M58's shape but NOT M58's answer, and I nearly applied M58's answer anyway.**
M58's `ovf` was correct to tie off **because it could not fire.** This one **can**:
`ha[n][0] <= na[n][LA-1:0]` **truncates 6 bits to 5**, and `bad[n]` tests `na`/`nb`
*before* that truncation. **The check guards the truncation.** Testing the registered value
would have hidden the exact failure the check exists to catch. ⇒ **Retime, do not remove.**

| step | WNS | levels | LUT | FF |
|---|---|---|---|---|
| as found | −0.686 | 8 | 3,969 | 938 |
| retimed reduction (`bad_r`) | −0.165 | 6 | 3,950 | 967 |
| + exact predicate rewrite | **+0.100** | 5 | **3,934** | 967 |

- **The retime alone did not close it.** Only the reduction moved cycles; `bad[n]` stayed
  exactly where it was. +29 FF, predicted ~30 before measuring.
- **The predicate rewrite is EXACT, not a weakening:** `inside {0,2,-2,4,-4}` **is** "even
  and within [−4,4]" — the even integers of [−4,4] are precisely those five values.
  `inv3` came out **byte-identical (16581226)**, which is the evidence the datapath was
  untouched.

⚑⚑ **POSITIVE CONTROL RUN ON BOTH REWRITES** — a zero from a check I had just rewritten
twice is worth nothing: `add_force` a lane limb odd ⇒ `harm_fault` **0 → 1 → stays 1**.
Still catches it, still sticky.
⛔ `force` is not an xsim command — it is `add_force`. My first attempt hung on that and I
killed it rather than report around it.

⛔ **NO fmax IS QUOTED.** This project's synth→route derate is **2.49×**. WNS at the stated
2.000 ns constraint is the entire claim. **NO PAR, NO BITSTREAM, NO SILICON.**

---

## STILL OPEN — named, not buried

1. `zharmrec`'s readout is still a **34-bit binary word** (63 CARRY8, 65% of the top).
   `golden_norm` imported, **not wired.**
2. `fib_lane_shift` carries **W binary limbs**, not `(ℤ[φ] pair)/2^s`.
3. `zclock4` keeps a **5-bit** phase counter where the sheet needs **1 bit**.
4. `zharmrec`'s five zero-weight lanes (MU0/8/9/16/17) **not pruned**.
5. **The inter-body separation is NOT BUILT** — `zdot`'s real consumer.
6. **No physical-data benchmark yet.** Resources are measured; accuracy against real
   ephemeris on this top is **NOT MEASURED**, and I am not going to imply otherwise.

Health this watch: both buses clean, **with a planted control** (`systemd-run --user
--unit=pc /bin/false` appeared, then reset) — not an uncontrolled zero.
