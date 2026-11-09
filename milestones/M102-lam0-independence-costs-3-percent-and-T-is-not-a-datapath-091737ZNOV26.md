# M102 — λ₀-INDEPENDENCE COSTS 3.4%, AND `T` IS NOT A DATAPATH ELEMENT

`091737Z NOV 26` · follows M101 `5d65f8e` · `run_zharmrec.sh` rc=0, all stages

---

## ⚑⚑⚑ THE FIXED TICK-COVARIANT BASIS IS NOW THE BUILD, AND IT IS ALMOST FREE

M101 found that the greedy per-body lane selection is **not tick-covariant** and was
manufacturing an epoch dependence absent from the physics, and that a fixed basis removes
it — at the stated price of 30 lanes instead of 18–23. **That price is now measured** on
`xck26-sfvc784-2LV-c`, OOC, `-max_dsp 0`:

| build | CLB LUT | FF | CARRY8 | DSP |
|---|---|---|---|---|
| GREEDY Mercury, 23 lanes (M100) | 2,465 | 593 | 62 | 0 |
| **FIXED Mercury, 30 lanes** | **2,549** | 677 | **63** | 0 |
| FIXED Mars | 2,257 | 677 | 47 | 0 |
| FIXED EMB | 1,954 | 677 | 28 | 0 |
| FIXED Venus | 1,795 | 677 | 23 | 0 |

⇒ **λ₀-independence costs 3.4% in LUT and ONE carry chain.** For that, the epoch stops
being a literal of the build entirely.

⚑⚑ **AND ONE NETLIST SOURCE SERVES EVERY BODY.** The lane count, the recurrences and the
registers are identical at every eccentricity — **FF is constant at 677** — while the
*arithmetic* prunes itself as weights round to zero at W=24. Nonzero literals measured
**10 / 11 / 16 / 22 / 28** for Venus / EMB / Mars / Mercury / e=0.5, and the LUT count
tracks that: **1,795 → 2,549**. The structure is universal; the body only decides how much
of it survives elaboration.

⚑ The testbench shows the same property: **3,480 integer checks at every eccentricity**
(29 lanes × 60 ticks × 2 limbs), where the greedy builds gave 1,200 / 2,040 / 2,640.

```
e = 0.0167   SIM 3,480 checks, 0 mismatches   planted 96   SYNTH 1,954 LUT / 28 C8
e = 0.0934   SIM 3,480 checks, 0 mismatches   planted 96   SYNTH 2,257 LUT / 47 C8
e = 0.2056   SIM 3,480 checks, 0 mismatches   planted 96   SYNTH 2,549 LUT / 63 C8
rc = 0, every stage, every eccentricity. Fault never fires. Plant always does.
```

---

## ⚑ `T` IS A HOST-SIDE TRANSPORT, NOT SILICON — SO ITS "COST" WAS THE WRONG QUESTION

M101 listed *"`T`'s cost is NOT MEASURED, and M100 is the warning — do not assume `T` is
cheap because it is literal."* Correct caution, wrong target.

**The weights are elaboration literals.** `T` only states that the host can obtain one
origin's weight vector from another's by a matrix power instead of refitting:
`w(λ₀+Δ) = Tᵀ w(λ₀)` to **1.004e-15**. Nothing in the datapath multiplies by `T`.

⇒ **`T` appears in silicon ONLY if a build must retarget its epoch ON-CHIP** — which is
M57's open architectural question (*"seeded wins only if the seed is scaled at LOAD TIME;
if it must retarget on-chip, separate wins — architectural, stated not decided"*).
**His call, not mine to assume.** Until then `T` costs 0 LUT because it is not instantiated.

---

## ⛔ AND THE DEBUG-OUTPUT WORRY DID NOT APPLY — I CHECKED RATHER THAN ASSUMED

`lane_a`/`lane_b` exist only for the testbench, and M58 is the standing warning that a
debug tap can be 45% of a block's area. Measured both ways, with the taps tied off in a
wrapper:

```
Venus    1,806 (dbg)  vs  1,795 (none)
EMB      1,949         vs  1,913
Mars     2,222         vs  2,251   <- NO-DEBUG IS LARGER
Mercury  2,549         vs  2,526
```

**Mars came out bigger without the taps.** These differences are **below the tool's own
run-to-run variance**, so there is no "debug cost" to quote. ⚑ *The useful outcome of a
check can be that the effect is not there* — but only if the check is run. M58 was found
by a timing report, not by inference, and this was settled the same way.

---

## ⛔ OPEN

- **The derivative weight sets for the sub-tick are still host FINITE DIFFERENCES.** M101
  measured the Taylor exponents at 1.00 / 2.00 / 3.00 and then **M=3 plateaued at 3.00
  because my stencil is 2nd-order accurate**. Each derivative of `ρ^p` is a polynomial in
  the same harmonics and should be derived in closed form. **A finite difference is not a
  derivation.** Order 3 and beyond remain NOT MEASURED.
- **The sub-tick is not in RTL at all** — no derivative lanes, no `δ` input.
- The ABM integrator (M98) is still **host-only**; it needs 8×6 words of past-force state.
- The bench still runs the `ρ⁻³`/`ρ⁻⁵` path in config E, so **bench and RTL still disagree
  about which form is canonical** — config F matches to 0.03% but is not the default.
- A rank-30 basis fits anything (noise to 8.6e-15), so **the fixed basis's own residual is
  content-free**; what it buys is tick-covariance and one netlist, not accuracy.
- Variational form not in RTL. Ephemeris error **NOT MEASURED**, unit gain. GR not carried.
  `zshadow` inert. Ten arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
./rtl/run_zharmrec.sh 0.0167 0.0934 0.2056      # fixed basis by default now
python3 rtl/gen_zharmrec.py --selftest
python3 rtl/gen_zharmrec.py --power -1 --fixed-basis --ecc 0.2056
```
