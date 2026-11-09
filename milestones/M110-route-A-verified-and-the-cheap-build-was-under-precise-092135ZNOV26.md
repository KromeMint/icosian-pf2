# M110 — ROUTE A VERIFIED END TO END, AND THE CHEAP BUILD WAS UNDER-PRECISE

`092135Z NOV 26` · follows M109 `54e1fbf` · **ZRHSA_PASS**, both stages, control 192/192

---

## ⚑ THE TWO M109 ITEMS ARE CLOSED

M109 left: *"`zuvec` IS SYNTHESISED BUT NOT SIMULATED … Route A is NOT verified end to
end"* and *"`zrhs` and `zuvec` are NOT WIRED TOGETHER — two modules, no top."*

`zrhsa.sv` is one top wiring `zuvec` → `zrhsq`, with a testbench that checks **both
stages** against a host model following the RTL's shift order exactly:

```
ZRHSA_STAGE1  u   checks=192  mismatches=0
ZRHSA_STAGE2  acc checks=192  mismatches=0
ZRHSA_CONTROL planted differs on 192 of 192
ZRHSA_PASS
```

| top | `-max_dsp 0` | | DSPs allowed | |
|---|---|---|---|---|
| | CLB LUT | CARRY8 | CLB LUT | DSP |
| `zuvec` | 3,156 | 255 | **0** | 6 |
| `zrhsq` | 19,388 | 1,714 | 884 | 36 |
| **`zrhsa`** | **22,544** | **1,969** | **884** | **42** |

⚑ `zuvec` maps to **6 DSPs and ZERO LUT** when DSPs are allowed — three multiplies, two
DSPs each at this width.

---

## ⛔⛔⛔ AND I HAD TO CORRECT MYSELF WITHIN THE SAME BELL

Seeing 22,544 against M109's 10,840, I wrote: *"my 'one scale decision' cost 2.08×, and
the width² law predicted it exactly — `(26/18)² = 2.09`."* **That reading was wrong.**

The bookkeeping: in `zuvec`, `u = (w·r1) >>> W`, so **`u` carries W = 24 FRACTIONAL bits**;
the 26-bit word merely holds `|u| ≤ 1` (1.0 in Q24 is 2²⁴ and needs 25 signed bits).
M108's `WU=18` word width carried `u` at **18 fractional bits**.

So the two builds are **not the same model at different cost — they are different
precisions**, and the question M56 demands is which one the physics can use.

### THE CONTROLLED SWEEP — SAME DRAWS AT EVERY WIDTH, DENOMINATOR THAT CANNOT VANISH

| fractional bits | 2⁻ᵂᵁ | worst rel err in `3u(u·dr)` | ratio | `\|u_q\|²−1` |
|---|---|---|---|---|
| 12 | 2.441e-04 | 2.583e-04 | — | 3.565e-04 |
| 14 | 6.104e-05 | 6.330e-05 | 4.08× | 9.460e-05 |
| 16 | 1.526e-05 | 1.634e-05 | 3.87× | 2.291e-05 |
| 18 | 3.815e-06 | **4.093e-06** | 3.99× | 5.742e-06 |
| 20 | 9.537e-07 | 1.046e-06 | 3.91× | 1.421e-06 |
| 22 | 2.384e-07 | 2.521e-07 | 4.15× | 3.777e-07 |
| **24** | 5.960e-08 | **5.912e-08** | 4.26× | 8.379e-08 |
| 26 | 1.490e-08 | 1.623e-08 | 3.64× | 2.183e-08 |

**Monotonic, ~4× per 2 bits** — the expected 2⁻ᵂᵁ scaling. Control at 4 bits fires at
6.718e-02.

Against the budget — the RTL datapath already contributes **2.01e-07** of `a`:

```
16 bits  1.634e-05   ABOVE -- would dominate
18 bits  4.093e-06   ABOVE -- would dominate     <- M108's build, 20x over budget
20 bits  1.046e-06   ABOVE -- would dominate
22 bits  2.521e-07   ABOVE -- would dominate
24 bits  5.912e-08   BELOW -- free               <- THE DESIGN POINT
```

⇒ **M108's cheaper 10,840 LUT build was UNDER-PRECISE by 20×, not efficient. 22,544 LUT
is the honest cost of the precision the physics needs.** Same shape as M100's *"the cheap
build was cheap because it was wrong."* ⛔ **A cost comparison between two different
precisions is not a cost comparison.**

## ⛔ AND THE FIRST SWEEP WAS NON-MONOTONIC — TWO FAULTS, BOTH MINE

It read 18 → 1.879e-04 then 20 → **2.618e-04, worse**. *A non-monotonic scaling curve is
a bug, not a result.*

1. **Uncontrolled sampling.** A shared RNG advanced between widths, so each width saw
   *different* draws and I was reading a 400-sample tail statistic, not a width dependence.
2. **A vanishing denominator.** I normalised by `|3u(u·dr)|`, which goes to zero whenever
   `dr ⊥ u`. **M46's trap exactly: the denominator must be the quantity claimed bounded.**
   Replaced with `3|dr|`, which cannot vanish.

Both fixed, and only then did the 4× law appear.

---

## ⛔ A SEPARATE FAILURE MODE I ALMOST FILED AS PRECISION

**Quantising `u` breaks `|u| = 1`,** and the identity
`ρ²·dgrav3 = KMU·ρ⁻¹·(−dr + 3u(u·dr))` is exact **only** for a unit `u`. The norm error
(`8.4e-08` at 24 bits) is the same order as the term error, so it is not an extra budget —
but it is a **different kind** of error, and a renormalisation step would cost a divide.
**NOT BUILT, NOT MEASURED.**

## ⛔ STILL OPEN

- `zrhsa` is **combinational and unpipelined**. **No fmax quoted**, and at 1,969 carry
  chains the critical path is certainly long. This is the largest single block in the stack.
- **The ABM register file (8 force vectors × 6 components) remains unbuilt**, cost NOT MEASURED.
- The DSP choice is **his**: 22,544 LUT / 0 DSP against 884 LUT / 42 DSP.
- `zrhs.sv`/`zrhs2.sv` from M108/M109 remain in the tree as the alternates they are;
  `zrhsa` is the verified one.
- Native build still 2–9× worse than the fine float baseline on 7 of 8 body-epochs.
- Ephemeris gain **28–264× radial** (M107). GR not carried. `zshadow` inert. Ten
  arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
python3 rtl/gen_zrhsa.py --emax 0.21     # widths derived + asserted, TB + planted fault
# xvlog/xelab/xsim tb_zrhsa -> ZRHSA_PASS, both stages, control 192/192
```
