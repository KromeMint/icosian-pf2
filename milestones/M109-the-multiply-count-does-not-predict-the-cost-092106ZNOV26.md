# M109 — THE MULTIPLY COUNT DOES NOT PREDICT THE COST

`092106Z NOV 26` · follows M108 `450b842` · `ZRHS2_PASS` 192/192, `zuvec` synthesised

---

## ⚑ THE HALF-DONE ITEM IS CLOSED: `û` IS NOW PRODUCED, NOT ASSUMED

M108 left `STATE.md` reading *"`u` is an INPUT to zrhs, not produced by it — generating
`û` from the lanes is unbuilt, so the `û(û·dr)` product is HALF done."*

`û = ρ⁻¹·w` with `w = M·r_plane/a`, and **`w`'s components are 5 lanes FLAT at every
eccentricity** — DC + harmonic 1 by construction, exactly like `ρ` — with representation
error 2.1e-14. One component of EMB reads 1 lane because its inclination is zero.

| body | e | `w₀` | `w₁` | `w₂` | `ρ⁻¹` | `ρ⁻³` |
|---|---|---|---|---|---|---|
| Mercury | 0.2056 | **5** | **5** | **5** | 25 | 26 |
| Venus | 0.0068 | **5** | **5** | **5** | 12 | 15 |
| EMB | 0.0167 | **5** | **5** | **1** | 15 | 16 |
| Mars | 0.0934 | **5** | **5** | **5** | 22 | 23 |
| e=0.5 | 0.5 | **5** | **5** | **5** | 28 | 28 |

So two routes exist, and substituting `û = ρ⁻¹w` into the RHS gives an identity verified
to **2.309e-15** against `tgi.dgrav3`/`tgi.ref_state` over 3 orbits × 30 phases × 3 `dr`,
with the `ρ⁻²`-for-`ρ⁻³` control firing at **1.299e-01**:

```
rho^2 dgrav3(rr,dr) == (MU/a^3) [ -rho^-1 dr + 3 rho^-3 w (w.dr) ]
```

**Route A** (`u` an input): `u.dr` 3 + `3u_i(u.dr)` 3 + `*rinv` 3 = 9, **plus** `u = ρ⁻¹w` = 3 ⇒ **12**
**Route B** (no normalisation): `w.dr` 3 + `w_i(w.dr)` 3 + `*ρ⁻³` 3 + `ρ⁻¹dr` 3 ⇒ **12**

⇒ **The counts are identical. Normalising does not remove work; it moves the ρ power
between the vector and the scalar.** I built Route B on that basis.

---

## ⛔⛔⛔ AND THE COST CONTRADICTED THE COUNT. TWO OF MY EXPLANATIONS WERE WRONG.

```
ROUTE A   zrhs 7,726 + zuvec 3,114  =  10,840 LUT /  873 CARRY8
ROUTE B   zrhs2                        15,212 LUT / 1,309 CARRY8   (e_max 0.21)
```

**Route A wins 1.40× in LUT and 1.50× in carry chains at the identical multiply count.**

### Wrong explanation 1 — "Route A's figure excluded `û`, so the comparison was unfair"
**True, and I fixed it rather than argue it**: `zuvec` is now built and synthesised at
3,114 LUT / 240 CARRY8, so the 10,840 above is the whole of Route A. *Quoting 7,726
against 15,920 was comparing a part to a whole, and that was mine.* But correcting it did
not flip the verdict — Route A still wins.

### Wrong explanation 2 — "Route B pays for `e_max = 0.5` headroom it does not need"
**Measured and false.** Sweeping `e_max`:

```
e_max 0.21   WW=26 WR1=26 WR3=27   LUT=15212  C8=1309
e_max 0.30   WW=26 WR1=26 WR3=27   LUT=15212  C8=1309
e_max 0.50   WW=26 WR1=26 WR3=28   LUT=15920  C8=1435
```

**The entire e=0.5 headroom costs 4.7%.** It is not the difference. ⚑ *The useful outcome
of this check was that my suspect was innocent — and I only know that because I swept the
knob instead of asserting it.*

### ⚑⚑ WHAT ACTUALLY COSTS: OPERAND WIDTH, NOT OPERAND COUNT
Route B's arithmetic context is **60 bits** (`W + WR3 + 8`) against Route A's **52**.
**Multiplier area scales as width², so (60/52)² = 1.33**, and Route B also carries 12
products in-module where Route A carries 9. `1.33 × 1.33 = 1.78`, against 1.40 measured
once `zuvec` is included.

⇒ **THE MULTIPLY COUNT IS NOT THE COST MODEL. WIDTH IS.** This is the same shape as M100,
where I counted registers and was wrong by 3.3× because multiplies are what cost — only
inverted: here I counted multiplies and was wrong because *width* is what costs. **Both
times the quantity I chose to count was the one that happened to be easy to count.**

---

## ⛔ WHAT IS NOT VERIFIED, STATED PLAINLY

- **`zuvec` is SYNTHESISED BUT NOT SIMULATED.** No testbench, no planted-fault control, no
  host comparison. Its 3,114 LUT is a real cost measurement; its *correctness* is
  **NOT MEASURED**, and the M108 width faults were found by simulation, not synthesis.
  **I am not calling Route A verified end to end.**
- `zrhs2` *is* verified: **192 checks, 0 mismatches, planted control 192/192.**
- ⛔ `tri` is a reserved SystemVerilog net type; my first emission used it as a signal name
  and both `xvlog` and `synth` refused the file. The rc branching correctly reported
  **NOT MEASURED** rather than a fake zero.
- Neither RHS module is pipelined. **No fmax quoted**, and at 873–1,309 carry chains the
  critical path is long.
- Route A's `zrhs` and `zuvec` are **not wired together** — two modules, no top.
- **The ABM register file (8 force vectors × 6 components) remains unbuilt**, cost NOT MEASURED.
- Native build still 2–9× worse than the fine float baseline on 7 of 8 body-epochs.
- Ephemeris gain **28–264× radial** (M107). GR not carried. `zshadow` inert. Ten
  arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
python3 rtl/gen_zrhs2.py --emax 0.21     # route B, widths derived + asserted
python3 rtl/gen_zrhs.py                  # route A's RHS (M108)
```
