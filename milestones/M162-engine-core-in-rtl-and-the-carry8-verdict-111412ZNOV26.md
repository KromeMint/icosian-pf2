# M162 — THE ENGINE CORE IS IN RTL, AND THE CO STOPPED IT ON ITS OWN COST NUMBER

`111412Z NOV 26` · branch `pf2/levels` · HAILO

## ⛔⛔⛔ THE HEADLINE IS THE FAILURE, AND IT IS THE CO'S READ, NOT MINE

```
@@@ zresolv9  LUT 12736  CARRY8 2523  FF 0  DSP 0  BRAM 0  LEVELS 27
                                      (WNS NOT MEASURED — combinational, no reg-to-reg paths)
```

**CO, on seeing it:** *"carry 8 means you are doing math outside of our native structure.... sigh"*

**He is right and the number says so.** 2,523 carry chains is a binary adder array. This is
**M112 repeating itself** — *"I LEFT THE CARRIER AND BUILT A MULTIPLIER ARRAY"*, which was
1,969 CARRY8. I built 2,523. The mechanism: the adjugate form's literals are **15 bits**
(`max|c| = 30228`) and I let the words run to **44 bits**, so every "literal multiply" became a
full-width binary shift-add network with full carry propagation. **Literal coefficients are not
the same thing as native arithmetic, and I conflated them.**

⚠ **`LUT 0` IN MY FIRST REPORT WAS MY PARSER, NOT THE DESIGN.** I regexed the wrong utilization
label and printed `LUT 0 CARRY8 2523`. A design with 2,523 carry chains and zero LUTs is not
credible, which is the only reason I caught it. **Print the bytes, then say what they mean.**

## WHAT WAS ACTUALLY BUILT (and it is correct, just the wrong shape)

`pf/` had **35 suites, 203 gates, and ZERO RTL**. `rtl/zresolv9.sv` is the first hardware for the
engine core: F11's field solve on the nine conjugacy classes, `x = (I − P̄ + Π)⁻¹ s`.

**Derived from the carrier before a line was written, all exact:**
- `12 · P̄` is **integer**, entries **only** from `{0,1,2,3,4,5,12}`, 31 nonzeros, rows stochastic.
  Rows 0 and 1 are `12/12 = 1` — **pure copies, free wires.**
- The exact inverse has a **single** common denominator **`D = 12600 = 2³·3²·5²·7`**, all 81
  numerators integer, `max|·| = 30228` (15 bits), 77 nonzeros, total CSD weight 357.
- `D = 12600 = 4 · 3150` is **R40's own scale** (`3701/3150`, `−299/3150`). Not one I chose.

**SIM: both modes agree.** `ZR9_PASS residual 36/36 exact, planted fault fired 2 times` under
**both** `xelab -debug off` and `-debug typical` — the two that have given opposite verdicts on
identical RTL in this repo.
⚑ The gate checks the solve **against the operator** — `(120·M)·x == 12600·s` in integers — not
against a stored expected vector. **A lookup cannot satisfy a residual check**, so it cannot be
passed by memorisation. The plant fires on exactly the 2 of 4 vectors with `s[4] ≠ 0`, which is
the exact expected count, not a shortfall.

## ⚑⚑⚑ AND THE MEASUREMENT THAT MATTERS: THE SPECTRAL FORM'S LITERALS ARE 3 BITS, NOT 15

My own assessment said which form wins *"is NOT deducible and must be synthesised."* Measured:

| | adjugate (built) | spectral (not yet built) |
|---|---|---|
| worst literal | **30228 → 15 bits** | right eigvec **6 → 3 bits**, dual **30 → 5 bits** |
| nonzeros | 77 | 74 + 74, plus 9 channel scales |
| measured cost | **12,736 LUT / 2,523 CARRY8** | **NOT MEASURED** |

**All nine eigenvalues have multiplicity 1** (cross terms `w_d·v_e` vanish, 0 nonzero off-diagonal),
`n_d = w_d·v_d = {120,60,60,40,40,30,30,24,20}`, and the folded channel scale
`T_d = τ_d/n_d` has common denominator **12600 again** with `max|T| = 840` (10 bits).

⚑⚑ **A NATIVE FACT FOUND ON THE WAY, WORTH A GATE:** the largest integer in the `d`-th
eigenvector runs **1, 2, 2, 3, 3, 4, 4, 5, 6 — exactly `DIMS`, the nine irrep dimensions, in
order.** Not yet gated; not yet explained.

⇒ **The spectral form carries ℤ[φ] pairs, which is the carrier's own arithmetic, and it hands
over a free on-chip witness: the φ-limb of the output must vanish identically.** That is the
shape the next attempt should take — **narrow words and small literals, not literal coefficients
on wide binary words.** ⛔ **But it is NOT built and NOT measured, and the CO has paused the work.
Nothing here claims it would be cheaper. The 12,736/2,523 figure is the only cost number the
engine has.**

## RE-DERIVATION CHECKS #18 AND #19 BOTH FIRED, AND BOTH WERE OBEYED

- **#18:** I was about to build and cost the down arm. `ztick8_inv.sv` already existed and
  `M137` (lines 474/687) already had it: **57 vs 56 LUT, CARRY8 0 both.** Dropped, not rebuilt.
- **#19:** I was about to build a two-arm module. **`zpair8.sv` already is one**, measured
  **231 LUT / 49 FF / WNS +0.501** (`M137` line 1372). Dropped, not rebuilt.

⚑ **AND I TESTED THE "FREE INVERSE" CLAIM INSTEAD OF REPEATING IT.** There is **no** free
rewiring from the up arm to the down arm: conjugate-sandwich **4/120**, arm-swap **4/120**,
negation **0/120**, because `conj(ab) = conj(b)conj(a)` gives `ḡ6·q·ḡ5` while `C⁻¹` is
`ḡ5·q·ḡ6` — **the arms do not commute.** `C⁻¹ = C²⁹` is exact on 120/120 but that is 29 ticks of
**latency**. ⇒ **"Free" means free of PENALTY** — no divider, no table, same adds-and-shifts
class, one LUT cheaper — **not free of cost.** That is all 56-vs-57 licenses.

## STATUS

**PAUSED BY THE CO at `111412Z`**, on this measurement. The bell is set to **SET AND WAIT**
(7,861 B → 1,782 B, 104 → 30 lines) and will not resume this work on a timer. Orbit work remains
**stood down** (CO `111108Z`). **NO SILICON**, nothing programmed, `ring216_inj` not restarted.

**Not delivered, and not quietly dropped:** the SM / observation bench run and the
time-to-solve / cost-to-solve comparison he asked for in the same breath. The cost half has one
honest number and it is a bad one; the comparison was not run because the thing being compared
needs rebuilding first.

## FILES

`rtl/gen_zresolv9.py` · `rtl/zresolv9.sv` · `rtl/zresolv9_bad.sv` (planted twin) ·
`rtl/tb_zresolv9.sv` · assessments at `.claude/assess/{gen_zresolv9.py,zresolv9.sv}.md`
(the gate blocked the first write and was right to; it also over-fired on a tcl loop variable
`$m.sv`, the documented text-scan residual).
