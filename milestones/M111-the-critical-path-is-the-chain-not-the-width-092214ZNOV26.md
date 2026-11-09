# M111 — THE CRITICAL PATH IS THE DEPENDENCY CHAIN, NOT THE ARITHMETIC WIDTH

`092214Z NOV 26` · follows M110 `c955049` · first timing number `zrhsa` has ever had

---

## ⚑ `zrhsa` NOW HAS A TIMING NUMBER, AND IT IS QUOTED WITH ITS DERATE

`STATE.md` carried: *"`zrhsa` is COMBINATIONAL AND UNPIPELINED — NO fmax, 1,969 carry
chains, the largest block in the stack."* A combinational module has no start or end point,
so `zrhsa_reg.sv` registers every input and output to make the path measurable. **Those
wrapper registers are in the FF total and are not part of the datapath** — stated so the
number is attributable.

```
mode         period   WNS(ns)     LUT      DSP   levels  endpoint
-max_dsp 0   10.0     -8.790      22547      0      70   acc_r_reg[0][29]/D
-max_dsp 0   20.0     +1.143      22547      0      71
-max_dsp 0   40.0    +20.442      22544      0      75
DSPs ok      10.0     -6.419        884     42      49   DSP_OUTPUT_INST/ALU_OUT[0]
DSPs ok      20.0     +3.466        884     42      49
DSPs ok      40.0    +23.466        884     42      49
```

**Post-synthesis path ≈ 18.9 ns (LUT) and 16.5 ns (DSP) — 53 MHz and 61 MHz.**

⛔ **I am not quoting those as achieved.** M51: *"WNS +0.797 ns at 2.000 ns and NO fmax
quoted — this project's synth→route derate is 2.49×."* At that derate the honest
expectation is **~21 MHz and ~24 MHz**, and **no route has been run**, so even those are
projections from a ratio measured on a different block.

---

## ⚑⚑⚑ DSPs BUY 25× THE AREA AND ONLY 13% OF THE TIMING — SO WIDTH IS NOT THE PATH

22,547 LUT → 884 LUT is a **25× area reduction**, and the path moves only
**18.86 → 16.53 ns, 13%**. With every multiply in a hard block the design still shows
**49 logic levels.** That pointed at the serial chain — five dependent multiplies:

```
w*r1  ->  u.dr  ->  u_i*(u.dr)  ->  *rho^-1  ->  *KMU
```

### THE PREDICTION, STATED BEFORE THE RUN, AND THE MEASUREMENT

*"If the serial chain is the limit, 1-deep should be roughly 1/5 of 5-deep."*

| design | mode | WNS@20ns | path | LUT | DSP | levels |
|---|---|---|---|---|---|---|
| 1 multiply deep | `-max_dsp 0` | 15.436 | **4.56 ns** | 3,156 | 0 | 17 |
| 1 multiply deep | DSPs ok | 16.986 | **3.01 ns** | **0** | 6 | 6 |
| 5 multiply deep | `-max_dsp 0` | 1.143 | **18.86 ns** | 22,547 | 0 | 71 |
| 5 multiply deep | DSPs ok | 3.466 | **16.53 ns** | 884 | 42 | 49 |

**Ratios: 4.14× (LUT) and 5.49× (DSP) against a predicted ~5×.** Logic levels scale too:
17 → 71 and 6 → 49.

⇒ **THE CRITICAL PATH IS THE DEPENDENCY CHAIN.** ⚑ *A prediction made before the run is
what makes this evidence rather than an explanation fitted afterwards* — and it is the
same discipline that made M66's J2² scaling and M98's convergence exponents mean something.

⇒ **Pipelining 5 deep should reach ~4.6 ns (219 MHz post-synth, ~88 MHz derated) in LUTs,
or ~3.0 ns (332 MHz, ~133 MHz derated) with DSPs.** That is a projection from the 1-deep
measurement, **NOT MEASURED** — the pipelined module is not built.

⚑ `zuvec` with DSPs is **0 LUT, 6 DSP, 3.01 ns** — three multiplies, two DSPs each, and
nothing else. That is the cleanest block in the stack.

---

## ⛔ WHAT WENT WRONG ON THE WAY, AND WHAT CAUGHT IT

`create_clock` issued **before** `synth_design` fails with *"No open design"* — the
constraint has to arrive via `read_xdc` before synthesis. **All six cells reported
NOT MEASURED rather than a fake zero**, which is the rc-branching doing its job; a
suppressed error would have printed six blanks and I would have had nothing.

---

## ⛔ STILL OPEN

- **The pipelined module is NOT BUILT.** The 4–5× projection above rests on the 1-deep
  measurement and nothing more.
- **No PAR.** Every number here is post-synthesis; the 2.49× derate is borrowed from a
  different block (M51) and has never been measured on `zrhsa`.
- **The ABM register file (8 force vectors × 6 components) remains unbuilt**, cost and
  timing NOT MEASURED. It is now the only major unbuilt piece of the datapath.
- `zrhsa` at 22,544 LUT / 0 DSP or 884 LUT / 42 DSP — **the DSP choice is his.**
- Renormalising `u` after quantisation (M110's separate failure mode) is not built.
- Native build still 2–9× worse than the fine float baseline on 7 of 8 body-epochs.
- Ephemeris gain **28–264× radial** (M107). GR not carried. `zshadow` inert. Ten
  arrangements and C/P/T unbuilt. Corpus thermodynamics unread.
- **NO PAR, NO BITSTREAM, NO SILICON.**

## REPRODUCE

```bash
# clock via XDC read BEFORE synth_design, else "No open design"
# read_verilog zrhsa.sv zrhsa_reg.sv ; read_xdc <create_clock> ; synth_design -top zrhsa_reg
```
