# ASSESSMENT -- rtl/tb_zrelax9.sv  (NEW, generated)
`120230Z NOV 26` - HAILO, under CO order 092255Z. Testbench for `zrelax9`; see
`.claude/assess/zrelax9.sv.md` and `.claude/assess/gen_zrelax9.py.md` for the module's and
generator's full answers. Emitted by `rtl/gen_zrelax9.py`, never hand-edited.

## WHAT IT GATES, AND WHY IT ALREADY EARNED ITS KEEP
It checks the solve **against the operator** — `res = b - A.x` is recomputed in the RTL and
exported — never against a stored expected vector. **A lookup cannot satisfy a residual check**,
so the gate cannot be passed by memorisation.
⚑ **IT CAUGHT MY OWN BAD CRITERION ON THE FIRST RUN.** I demanded `max|res| <= 1`, which is
**unreachable by construction**: once `|r| < 2^K` the shift `r >>> K` truncates to zero and the
state stops moving, so the residual floor IS the step quantum `2^K`. The sim stalled at **253**
(= 2^8 = the chosen K) with `x[0] = 1240724/2^20 = 1.1832886` against the exact
`14909/12600 = 1.1832540` — **the answer already correct to 3.5e-5.** The design was right and
my criterion was unphysical. The criterion is now the structural bound `2^K`, with the reason
recorded in the emitted RTL.

## NATIVITY: a testbench, and it claims nothing about arithmetic
⚠ **DECLARED: this is a TESTBENCH.** It is not synthesised, carries no datapath, and the
adds-and-shifts question does not apply to it. It uses `longint` for residual magnitudes
because a comparison witness is not a datapath; **nothing it computes enters hardware.**
⚑ What it does assert about nativity is checkable: the module under test converges with
**no divider and no non-power-of-two scale**, and the residual floor it measures is `2^K` — a
**power of two**, which is the structural signature of a shift-only iteration.

## NECESSITY: no other bench exercises an iterative solve
⛔ Re-derivation checks have fired 22 times. Checked: `rtl/tb_zresolv9.sv` gates the **one-shot
inverse** by an exact residual (`(120·M)·x == 12600·s`) and is **retained** — it is the baseline.
Nothing in `rtl/` tests a relaxation, a residual floor, or a divergence bound. This is new.

## LINEAR: it drives one iteration per cycle and counts, nothing more
⚑ A clock, a reset, a source, and a count. **No index, no table, no address.** The iteration
counter is a **budget** (`MAXIT`) and selects nothing. It reads ports; it does not reach inside.

## CONTAMINATION: only the nine source values and the parameters enter
⚑ No SM token, no mass, no charge, no fitted constant, no mass-energy equivalence. The two
sources driven are a **zero vector** and a **unit on class 0** — both structural, neither
tuned. `K`, `IW`, `FW`, `MAXIT` are declared parameters, and `K`'s upper bound is **fixed by
the divergence control**, not chosen for a pretty result.
⚠ The expected answer is **not stored anywhere in the bench** — only the operator is. The exact
rational is quoted in prose for the reader, and is **not** used as a pass condition.

## TAPPABILITY: it exists to make the residual observable
⚑ Its whole job is to read the exported residual, iteration count and flag. CO `092255Z`:
*"no need to prune a signal that can be used later and is cheap."* An unobserved output is a
removable output, and in this repo `-debug off` vs `-debug typical` have returned **opposite
verdicts on identical RTL** when a signal had no reader. **Both modes are run and both must
agree** — on the failing first run they agreed exactly, which is how I knew the stall was real
and not a sim artifact.

## THE THREE CONTROLS, ALL OF WHICH MUST FIRE
1. **DIVERGENCE:** a second instance with `K=1` (step too large) **must blow up**. Measured in
   sim at **3.33e+11** against the good instance's 253. Host predicted 7.7e+111 in exact
   arithmetic. If every `K` converged, convergence would carry no information.
2. **PLANTED FAULT:** `zrelax9_bad` (one coefficient off by one) **must** reach a different
   fixed point. Measured: **9 of 9** components differ.
3. **ZERO SOURCE:** must sit at zero and must not match the unit-source answer — so agreement
   is a property of the solve, not of the wiring. (`golden_mul_cp_CA=0_CB=0` read 0 LUT once;
   multiply-by-zero is not free arithmetic.)
⛔ Structural comparisons use `===`; the residual bound is an inequality **and is declared as a
  convergence threshold**, not a structural claim.

## NOT
⛔ **NO SILICON.** Simulation only. Nothing programmed, `ring216_inj` not restarted.
